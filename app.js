function fillDemo(){
 const email=document.querySelector('input[name="email"]');
 const pass=document.querySelector('input[name="password"]');
 if(email && pass){email.value='demo@placementcoach.ai';pass.value='Demo@123';}
}
function suggestSummary(){
 const role=document.querySelector('input[name="role"]')?.value.trim() || 'your target role';
 const skills=document.querySelector('textarea[name="skills"]')?.value.trim();
 const projects=document.querySelector('textarea[name="projects"]')?.value.trim();
 const summary=document.getElementById('summary');
 if(!summary) return;
 const skillText=skills ? ' with practical knowledge of '+skills.split(',').slice(0,4).join(', ') : ' with a strong willingness to learn and build practical skills';
 const projectText=projects ? ' Through academic projects, I have explored problem-solving and hands-on development.' : ' I am eager to apply classroom learning to practical challenges.';
 summary.value=`Motivated student seeking an opportunity in ${role}${skillText}.${projectText} I enjoy learning, collaborating and continuously improving my technical and communication skills.`;
 summary.focus();
}


// Built-in Placement Coach website help assistant (offline FAQ demo).
document.addEventListener("DOMContentLoaded", () => {
  const launch = document.getElementById("chatLaunch");
  const panel = document.getElementById("chatPanel");
  const close = document.getElementById("chatClose");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const messages = document.getElementById("chatMessages");
  if (!launch || !panel || !form || !input || !messages) return;
  launch.addEventListener("click", () => { panel.hidden = false; launch.hidden = true; input.focus(); });
  close?.addEventListener("click", () => { panel.hidden = true; launch.hidden = false; });
  const reply = (q) => {
    const t = q.toLowerCase();
    if (/register|sign.?up|create account/.test(t)) return "Select Create account, enter your name, email and a password of at least 8 characters, then submit. Your student workspace is created after registration.";
    if (/login|log in|password/.test(t)) return "Choose Login and use your registered email and password. Each student account has its own saved resumes and activity.";
    if (/resume|cv|pdf/.test(t)) return "Open AI Resume Maker from your workspace. Fill in your details, add experience before education and projects, then choose Save & preview. Use Print / Save PDF to export a PDF.";
    if (/experience|internship|sequence|order/.test(t)) return "The resume builder is arranged with Professional Summary, then Experience / Internships, Education & Skills, Projects & Certifications, and Professional Links. The preview follows the same experience-first order.";
    if (/practice|aptitude|test|quiz/.test(t)) return "Open Practice Test from the student workspace to attempt the sample aptitude, reasoning, technical and communication questions. Your score is shown at the end.";
    if (/profile|college|branch|semester/.test(t)) return "Open My Profile to update your name, college, branch and semester. The project identity shown on the dashboard is GNDEC Bidar, Department of Computer Science & Engineering.";
    if (/feature|what can|purpose|about/.test(t)) return "Placement Coach is a student career-preparation demo with account registration, a personal dashboard, resume creation and editing, saved resume versions, practice questions, profile settings and guidance pages.";
    if (/guide|team|usn|awais|radhika|nikita|izaan/.test(t)) return "The project team shown is Radhika (3GN24CS10), Nikita (3GN24CS090), Mohammed Awais (3GN24CS071), and Mohammed Izaan Chanda (3GN24CS075). Project guide: Dr. Dhanajay M.";
    if (/host|online|internet|live/.test(t)) return "This version runs locally on your computer. To publish it online, deploy the Flask app to a Python hosting provider, configure a persistent database, set a strong SECRET_KEY and enable HTTPS. The built-in assistant is an offline FAQ demo.";
    if (/hello|hi|hey/.test(t)) return "Hello! Ask me how to register, create a resume, use practice tests or understand the website features.";
    return "I can help with account registration, login, resume creation and PDF export, experience-first resume order, practice tests, profile settings, project team details and hosting. Try asking about one of these topics.";
  };
  const add = (text, who) => {
    const el = document.createElement("div");
    el.className = "chat-bubble " + who;
    el.textContent = text;
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
  };
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const q = input.value.trim();
    if (!q) return;
    add(q, "user");
    add(reply(q), "bot");
    input.value = "";
    input.focus();
  });
});
