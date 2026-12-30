import os, sqlite3, json, re
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, g
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "placement_coach.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
      password_hash TEXT NOT NULL, college TEXT DEFAULT '',
      branch TEXT DEFAULT '', semester TEXT DEFAULT '',
      created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS resumes(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      title TEXT NOT NULL, full_name TEXT NOT NULL, email TEXT NOT NULL,
      phone TEXT DEFAULT '', location TEXT DEFAULT '', role TEXT DEFAULT '',
      summary TEXT DEFAULT '', education TEXT DEFAULT '', skills TEXT DEFAULT '',
      projects TEXT DEFAULT '', experience TEXT DEFAULT '', certifications TEXT DEFAULT '',
      linkedin TEXT DEFAULT '', github TEXT DEFAULT '', template TEXT DEFAULT 'modern',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS activity(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      label TEXT NOT NULL, detail TEXT DEFAULT '', created_at TEXT NOT NULL
    );
    """)
    # Demo account and example resumes are seeded once.
    cur = conn.execute("SELECT id FROM users WHERE email=?", ("demo@placementcoach.ai",))
    row = cur.fetchone()
    if not row:
        cur = conn.execute(
            "INSERT INTO users(name,email,password_hash,college,branch,semester,created_at) VALUES(?,?,?,?,?,?,?)",
            ("Awais Qarni", "demo@placementcoach.ai", generate_password_hash("Demo@123"),
             "Add your college name", "Computer Science and Engineering", "5th", datetime.now().isoformat())
        )
        uid = cur.lastrowid
        now = datetime.now().strftime("%d %b %Y, %I:%M %p")
        examples = [
            ("Software Engineer Resume","Awais Qarni","demo@placementcoach.ai","+91 98765 43210","Add city, State","Software Engineer",
             "Motivated engineering student with a foundation in programming, problem solving and web development. Interested in building reliable software and learning modern technologies.",
             "B.E. Computer Science and Engineering | Add your college | Add graduation year",
             "Java, Python, SQL, HTML, CSS, JavaScript, Git, Linux",
             "MediVault – Patient Record Management System: Built a PHP and MySQL web prototype for managing patient records.\nMarketMate AI – Smart Marketing Assistant: Designed a web app concept for small-business marketing workflows.",
             "Academic projects and hands-on practice","Python Basics; Java Foundations",
             "linkedin.com/in/ayaan-khan","github.com/ayaan-khan","modern"),
            ("DevOps Intern Resume","Awais Qarni","demo@placementcoach.ai","+91 98765 43210","Add city, State","DevOps Intern",
             "Curious ISE student exploring Linux, cloud infrastructure, automation and continuous delivery. Enjoys troubleshooting and learning by building practical projects.",
             "B.E. Computer Science and Engineering | Add your college | Add graduation year",
             "Linux, Git, Java, Python, Networking, Docker fundamentals",
             "Linux Practice Lab: Practised shell commands, permissions and process management.\nMediVault: Collaborated on a multi-page PHP/MySQL application.",
             "Student project contributor","Linux Essentials – self-learning",
             "linkedin.com/in/ayaan-khan","github.com/ayaan-khan","classic"),
            ("Data Analyst Fresher Resume","Awais Qarni","demo@placementcoach.ai","+91 98765 43210","Add city, State","Data Analyst Intern",
             "Detail-oriented engineering student interested in data analysis, SQL and presenting insights clearly. Building practical skills through coursework and projects.",
             "B.E. Computer Science and Engineering | Add your college | Add graduation year",
             "Python, SQL, Excel, Pandas basics, Data Visualization, Communication",
             "Student Performance Analysis: Explored sample student-score data and summarized subject-wise trends.\nMarketMate AI: Planned dashboard metrics for small business users.",
             "Academic and personal projects","Excel Fundamentals",
             "linkedin.com/in/ayaan-khan","github.com/ayaan-khan","modern")
        ]
        for e in examples:
            conn.execute("""INSERT INTO resumes(user_id,title,full_name,email,phone,location,role,summary,education,skills,projects,experience,certifications,linkedin,github,template,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (uid,*e,now,now))
        conn.execute("INSERT INTO activity(user_id,label,detail,created_at) VALUES(?,?,?,?)",
                     (uid,"Welcome to Placement Coach AI","Your demo workspace is ready.",now))
    conn.commit()
    conn.close()

init_db()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access your workspace.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    if session.get("user_id"):
        return db().execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    return None

@app.context_processor
def inject_user():
    return {"current_user": current_user(), "year": datetime.now().year}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name=request.form.get("name","").strip()
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        college=request.form.get("college","").strip()
        branch=request.form.get("branch","").strip()
        semester=request.form.get("semester","").strip()
        if not name or not email or len(password)<8:
            flash("Enter your name, a valid email and a password with at least 8 characters.", "danger")
            return render_template("auth.html", mode="register")
        try:
            cur=db().execute("""INSERT INTO users(name,email,password_hash,college,branch,semester,created_at)
                VALUES(?,?,?,?,?,?,?)""",(name,email,generate_password_hash(password),college,branch,semester,datetime.now().isoformat()))
            db().commit()
            session.clear(); session["user_id"]=cur.lastrowid
            flash("Account created. Your personal workspace is ready!", "success")
            return redirect(url_for("dashboard"))
        except sqlite3.IntegrityError:
            flash("This email is already registered. Please log in.", "warning")
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        user=db().execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        if user and check_password_hash(user["password_hash"],password):
            session.clear(); session["user_id"]=user["id"]
            flash("Welcome back, "+user["name"].split()[0]+"!", "success")
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "danger")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    uid=session["user_id"]
    resumes=db().execute("SELECT * FROM resumes WHERE user_id=? ORDER BY updated_at DESC",(uid,)).fetchall()
    activities=db().execute("SELECT * FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 5",(uid,)).fetchall()
    stats={"resumes":len(resumes),"tests":4,"readiness":86,"streak":7}
    return render_template("dashboard.html", resumes=resumes, activities=activities, stats=stats)

@app.route("/resume/new", methods=["GET","POST"])
@login_required
def resume_new():
    if request.method=="POST":
        fields={k:request.form.get(k,"").strip() for k in [
            "title","full_name","email","phone","location","role","summary","education",
            "skills","projects","experience","certifications","linkedin","github","template"]}
        if not fields["title"] or not fields["full_name"] or not fields["email"]:
            flash("Resume title, full name and email are required.", "danger")
            return render_template("resume_form.html", data=fields, editing=False)
        now=datetime.now().strftime("%d %b %Y, %I:%M %p")
        cur=db().execute("""INSERT INTO resumes(user_id,title,full_name,email,phone,location,role,summary,education,skills,projects,experience,certifications,linkedin,github,template,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(session["user_id"],fields["title"],fields["full_name"],fields["email"],fields["phone"],fields["location"],fields["role"],fields["summary"],fields["education"],fields["skills"],fields["projects"],fields["experience"],fields["certifications"],fields["linkedin"],fields["github"],fields["template"],now,now))
        db().execute("INSERT INTO activity(user_id,label,detail,created_at) VALUES(?,?,?,?)",(session["user_id"],"Resume created",fields["title"],now))
        db().commit()
        flash("Resume saved successfully. You can create as many versions as you need.", "success")
        return redirect(url_for("resume_view", resume_id=cur.lastrowid))
    user=current_user()
    data={"title":"My Professional Resume","full_name":user["name"],"email":user["email"],"phone":"","location":"Add city, State","role":"Software Engineer","summary":"","education":"","skills":"","projects":"","experience":"","certifications":"","linkedin":"","github":"","template":"modern"}
    return render_template("resume_form.html", data=data, editing=False)

@app.route("/resume/<int:resume_id>/edit", methods=["GET","POST"])
@login_required
def resume_edit(resume_id):
    resume=db().execute("SELECT * FROM resumes WHERE id=? AND user_id=?",(resume_id,session["user_id"])).fetchone()
    if not resume: abort(404)
    if request.method=="POST":
        keys=["title","full_name","email","phone","location","role","summary","education","skills","projects","experience","certifications","linkedin","github","template"]
        vals=[request.form.get(k,"").strip() for k in keys]
        now=datetime.now().strftime("%d %b %Y, %I:%M %p")
        db().execute("UPDATE resumes SET "+",".join(k+"=?" for k in keys)+",updated_at=? WHERE id=? AND user_id=?",(*vals,now,resume_id,session["user_id"]))
        db().commit()
        flash("Resume updated.", "success")
        return redirect(url_for("resume_view",resume_id=resume_id))
    return render_template("resume_form.html",data=resume,editing=True)

@app.route("/resume/<int:resume_id>")
@login_required
def resume_view(resume_id):
    resume=db().execute("SELECT * FROM resumes WHERE id=? AND user_id=?",(resume_id,session["user_id"])).fetchone()
    if not resume: abort(404)
    return render_template("resume_view.html",resume=resume)

@app.route("/resume/<int:resume_id>/delete",methods=["POST"])
@login_required
def resume_delete(resume_id):
    db().execute("DELETE FROM resumes WHERE id=? AND user_id=?",(resume_id,session["user_id"]))
    db().commit()
    flash("Resume deleted.", "info")
    return redirect(url_for("resumes"))

@app.route("/resumes")
@login_required
def resumes():
    items=db().execute("SELECT * FROM resumes WHERE user_id=? ORDER BY updated_at DESC",(session["user_id"],)).fetchall()
    return render_template("resumes.html",resumes=items)

@app.route("/features")
def features():
    return render_template("features.html")

@app.route("/how-to-use")
def how_to_use():
    return render_template("howto.html")

@app.route("/benefits")
def benefits():
    return render_template("benefits.html")

@app.route("/practice")
@login_required
def practice():
    questions=[
      ("Aptitude","A train travels 120 km in 2 hours. What is its average speed?","60 km/h",["40 km/h","50 km/h","60 km/h","80 km/h"]),
      ("Logical reasoning","Find the next number: 2, 6, 12, 20, 30, ?","42",["36","40","42","44"]),
      ("Technical","Which SQL clause filters grouped records?","HAVING",["WHERE","ORDER BY","HAVING","SELECT"]),
      ("Technical","Which Java keyword is used to inherit a class?","extends",["implements","extends","inherits","super"]),
      ("Communication","Which is the clearest professional introduction?","A concise introduction with education, skills and goal.",["A very long personal story","A concise introduction with education, skills and goal.","Only saying your name","Reading every resume line"])
    ]
    return render_template("practice.html",questions=questions)

@app.route("/practice/submit",methods=["POST"])
@login_required
def practice_submit():
    questions=[("Aptitude","60 km/h"),("Logical reasoning","42"),("Technical","HAVING"),("Technical","extends"),("Communication","A concise introduction with education, skills and goal.")]
    score=sum(1 for i,(_,answer) in enumerate(questions) if request.form.get("q"+str(i))==answer)
    now=datetime.now().strftime("%d %b %Y, %I:%M %p")
    db().execute("INSERT INTO activity(user_id,label,detail,created_at) VALUES(?,?,?,?)",(session["user_id"],"Practice assessment completed",f"Score: {score}/5",now))
    db().commit()
    return render_template("result.html",score=score,total=5)

@app.route("/profile",methods=["GET","POST"])
@login_required
def profile():
    user=current_user()
    if request.method=="POST":
        db().execute("UPDATE users SET name=?,college=?,branch=?,semester=? WHERE id=?",
          (request.form.get("name","").strip(),request.form.get("college","").strip(),request.form.get("branch","").strip(),request.form.get("semester","").strip(),session["user_id"]))
        db().commit()
        flash("Profile saved.", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html",user=user)

@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"),404

if __name__=="__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
