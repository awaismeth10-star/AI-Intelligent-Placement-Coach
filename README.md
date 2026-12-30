# Placement Coach AI — Local Demo

A Flask + SQLite student placement preparation demo for GNDEC Bidar CSE. Includes persistent student registration/login, a college-branded dashboard, project team and guide details, practice quiz, profile editing, a multi-resume builder, and an offline website-help chatbot.

## Demo login
- Email: `demo@placementcoach.ai`
- Password: `Demo@123`

## Run on Windows
1. Install Python 3.10+ from https://www.python.org/downloads/ (enable **Add Python to PATH**).
2. Extract this ZIP.
3. Open the extracted `placement_coach_ai` folder in VS Code.
4. Open Terminal and run:

```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

5. Open `http://127.0.0.1:5000` in Chrome.

## Data persistence
- SQLite database file `placement_coach.db` is created automatically on first run.
- New student accounts, profiles, resume records and activity are saved in this database.
- Each student sees only their own resumes.
- Back up `placement_coach.db` to preserve data. Do not delete it if you want to keep registrations and resumes.

## GNDEC project dashboard
- Dashboard banner: Guru Nanak Dev Engineering College, Bidar — Department of Computer Science & Engineering.
- Team: Radhika (3GN24CS10), Nikita (3GN24CS090), Mohammed Awais (3GN24CS071), Mohammed Izaan Chanda (3GN24CS075).
- Project guide: Dr. Dhanajay M.
- The dashboard includes a cropped emblem from the project title-slide image supplied for this update.

## Website assistant
- Use the floating “Ask Placement Coach” button on any page.
- It answers built-in FAQ topics about registration, login, resumes, practice, project details and hosting.
- It is an offline FAQ helper, not a live generative-AI service.

## Resume builder
- Experience / internships now appears before Education, Skills and Projects in the form and resume preview.
- Create multiple resumes for different job roles.
- Edit, preview, print, or save each resume.
- Use the browser print dialog and choose **Save as PDF** to export.
- The “AI assist” button provides local demo-generated summary suggestions. It does not call a paid external AI API.

## Important
This is a ready-to-run educational prototype, not a production deployment. Before public hosting, set a strong `SECRET_KEY`, enable HTTPS, add email verification/password reset, rate limiting, backups, and privacy/security review. Demo students and sample performance figures are illustrative only.

## Start the updated project on Windows
Open the `placement_coach_ai` folder in VS Code. In the terminal, run:

```powershell
py -m venv venv
.\\venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\venv\\Scripts\\python.exe app.py
```

If `venv` already exists, do not recreate it; run the pip install and app commands only. Keep the terminal open while using the site. Visit `http://127.0.0.1:5000`.
