from flask import Flask, request, redirect, session, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "digital_suggestion_box_local_governance_2026"
DATABASE = "local_governance.db"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

CATEGORIES = ["Water Supply","Roads and Transport","Street Lights","Drainage System",
"Garbage and Sanitation","Electricity","Public Health","Education","Public Safety","Other Civic Issue"]

def get_db():
    con = sqlite3.connect(DATABASE)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS citizens(
        id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
        mobile TEXT UNIQUE NOT NULL, ward TEXT NOT NULL, address TEXT NOT NULL,
        password TEXT NOT NULL, created_at TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS suggestions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, citizen_id INTEGER NOT NULL,
        title TEXT NOT NULL, category TEXT NOT NULL, ward TEXT NOT NULL,
        location TEXT NOT NULL, description TEXT NOT NULL,
        status TEXT DEFAULT 'Pending', admin_reply TEXT DEFAULT '',
        created_at TEXT NOT NULL, updated_at TEXT DEFAULT '')""")
    db.commit(); db.close()

init_db()

STYLE = """
<style>
*{box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}
body{margin:0;background:linear-gradient(180deg,#ecfdf5,#f8fafc);color:#1f2937;min-height:100vh}
header{background:linear-gradient(135deg,#052e16,#14532d 55%,#16a34a);color:white;text-align:center;padding:42px 16px 34px}
.logo{font-size:44px}
header h1{margin:6px 0;font-size:36px;letter-spacing:.3px}
header p{margin:0;opacity:.92;font-size:16px}
nav{background:#052e16;text-align:center;padding:13px;position:sticky;top:0;z-index:5}
nav a{color:white;text-decoration:none;font-weight:600;margin:0 13px;font-size:14px}
nav a:hover{color:#86efac}
.container{max-width:1020px;margin:30px auto;padding:0 16px}
.card{background:white;padding:30px;border-radius:20px;box-shadow:0 12px 35px rgba(20,83,45,.14);margin-bottom:24px}
.card h2{margin-top:0;color:#14532d}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:18px;margin:22px 0}
.stat{background:linear-gradient(135deg,#f0fdf4,#dcfce7);border:1px solid #86efac;text-align:center;padding:24px;border-radius:18px}
.stat h2{margin:0;color:#15803d;font-size:38px}
.stat p{margin:6px 0 0;font-weight:600;color:#374151}
.feature{background:#f9fafb;border:1px solid #e5e7eb;padding:20px;border-radius:16px}
.feature h3{margin:8px 0;color:#14532d}
label{font-weight:600;display:block;margin-top:16px}
input,select,textarea{width:100%;padding:13px;margin-top:7px;border:1.5px solid #cbd5e1;border-radius:11px;font-size:15px;background:#fff}
input:focus,select:focus,textarea:focus{outline:none;border-color:#16a34a;box-shadow:0 0 0 3px #dcfce7}
button{width:100%;background:linear-gradient(135deg,#16a34a,#15803d);color:white;border:0;padding:14px;border-radius:11px;font-size:16px;font-weight:700;cursor:pointer;margin-top:20px}
button:hover{opacity:.92}
.suggestion{border:1px solid #e5e7eb;border-left:7px solid #f59e0b;background:#fff;padding:20px;border-radius:14px;margin:16px 0;box-shadow:0 4px 14px rgba(0,0,0,.05)}
.badge{display:inline-block;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;background:#fef9c3;color:#854d0e}
.badge.Reviewed{background:#dbeafe;color:#1d4ed8}
.badge.Resolved{background:#dcfce7;color:#166534}
.meta{color:#6b7280;font-size:13px;line-height:1.6}
.reply{background:#ecfdf5;border:1px solid #6ee7b7;padding:14px;border-radius:11px;margin-top:13px}
.error{background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;padding:13px;border-radius:11px;margin-bottom:14px}
.success{background:#f0fdf4;color:#166534;border:1px solid #86efac;padding:13px;border-radius:11px;margin-bottom:14px}
.link{text-align:center;margin-top:16px}
.link a{color:#15803d;font-weight:700;text-decoration:none}
footer{text-align:center;color:#6b7280;padding:26px;font-size:13px}
</style>
"""

def render_page(title, content):
    return render_template_string(STYLE + f"""
    <header><div class="logo">🏛️</div>
    <h1>Digital Suggestion Box</h1>
    <p>For Local Governance | Gram Panchayat and Municipality</p></header>
    <nav><a href="/">Home</a><a href="/register">Citizen Registration</a>
    <a href="/login">Citizen Login</a><a href="/admin/login">Admin Login</a>
    <a href="/logout">Logout</a></nav>
    <div class="container"><div class="card"><h2>{title}</h2>{content}</div></div>
    <footer>Digital Suggestion Box for Local Governance © 2026 | Your Voice, Our Responsibility</footer>
    """)

def now():
    return datetime.now().strftime("%d-%m-%Y, %I:%M %p")

def ward_options():
    return "".join([f"<option>Ward {i}</option>" for i in range(1,31)])

@app.route("/")
def home():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM suggestions").fetchone()[0]
    pending = db.execute("SELECT COUNT(*) FROM suggestions WHERE status='Pending'").fetchone()[0]
    reviewed = db.execute("SELECT COUNT(*) FROM suggestions WHERE status='Reviewed'").fetchone()[0]
    resolved = db.execute("SELECT COUNT(*) FROM suggestions WHERE status='Resolved'").fetchone()[0]
    db.close()
    return render_page("Welcome, Citizens", f"""
    <p style="font-size:16px;line-height:1.7">A transparent digital platform where citizens can
    submit suggestions, feedback and complaints regarding civic services directly to their
    local governing body and track the official response.</p>
    <div class="grid">
      <div class="stat"><h2>{total}</h2><p>📩 Total Suggestions</p></div>
      <div class="stat"><h2>{pending}</h2><p>⏳ Pending</p></div>
      <div class="stat"><h2>{reviewed}</h2><p>👀 Reviewed</p></div>
      <div class="stat"><h2>{resolved}</h2><p>✅ Resolved</p></div>
    </div>
    <div class="grid">
      <div class="feature">💧<h3>Water & Drainage</h3><p>Report water supply and drainage problems in your ward.</p></div>
      <div class="feature">🛣️<h3>Roads & Street Lights</h3><p>Report damaged roads and non-working street lights.</p></div>
      <div class="feature">♻️<h3>Cleanliness</h3><p>Report garbage, sanitation and public health issues.</p></div>
      <div class="feature">📋<h3>Track Your Complaint</h3><p>Check status and receive an official reply from the authority.</p></div>
    </div>
    <a href="/register"><button>Register as a Citizen</button></a>
    <div class="link">Already registered? <a href="/login">Login here</a></div>
    """)

@app.route("/register", methods=["GET","POST"])
def register():
    error = ""
    if request.method == "POST":
        name = request.form["full_name"].strip()
        mobile = request.form["mobile"].strip()
        ward = request.form["ward"]
        address = request.form["address"].strip()
        password = request.form["password"]
        confirm = request.form["confirm_password"]

        if len(mobile) != 10 or not mobile.isdigit():
            error = "Please enter a valid 10-digit mobile number."
        elif len(password) < 6:
            error = "Password must be at least 6 characters long."
        elif password != confirm:
            error = "Password and Confirm Password do not match. Please try again."
        else:
            db = get_db()
            try:
                db.execute("""INSERT INTO citizens(full_name,mobile,ward,address,password,created_at)
                VALUES(?,?,?,?,?,?)""",
                (name,mobile,ward,address,generate_password_hash(password),now()))
                db.commit(); db.close()
                return redirect("/login?registered=1")
            except sqlite3.IntegrityError:
                db.close()
                error = "This mobile number is already registered. Please login."

    msg = f"<div class='error'>{error}</div>" if error else ""
    return render_page("Citizen Registration", msg + f"""
    <form method="post">
      <label>Full Name</label><input name="full_name" placeholder="Enter your full name" required>
      <label>Mobile Number</label><input name="mobile" maxlength="10" placeholder="Enter 10-digit mobile number" required>
      <label>Ward Number</label><select name="ward" required>
      <option value="">Select your ward</option>{ward_options()}</select>
      <label>Residential Address</label>
      <textarea name="address" rows="3" placeholder="Enter your complete address" required></textarea>
      <label>Create Password</label>
      <input type="password" name="password" placeholder="Minimum 6 characters" required>
      <label>Confirm Password</label>
      <input type="password" name="confirm_password" placeholder="Enter the same password again" required>
      <button>Create Account</button>
    </form>
    <div class="link">Already have an account? <a href="/login">Login here</a></div>
    """)

@app.route("/login", methods=["GET","POST"])
def login():
    error = ""
    if request.method == "POST":
        db = get_db()
        citizen = db.execute("SELECT * FROM citizens WHERE mobile=?",
                             (request.form["mobile"].strip(),)).fetchone()
        db.close()
        if citizen and check_password_hash(citizen["password"], request.form["password"]):
            session["citizen_id"] = citizen["id"]
            return redirect("/dashboard")
        error = "Invalid mobile number or password."

    msg = f"<div class='error'>{error}</div>" if error else ""
    if request.args.get("registered"):
        msg += "<div class='success'>Registration successful. Please login to continue.</div>"
    if request.args.get("reset"):
        msg += "<div class='success'>Password changed successfully. Login with your new password.</div>"

    return render_page("Citizen Login", msg + """
    <form method="post">
      <label>Mobile Number</label><input name="mobile" maxlength="10" placeholder="Enter registered mobile number" required>
      <label>Password</label><input type="password" name="password" placeholder="Enter your password" required>
      <button>Login to Dashboard</button>
    </form>
    <div class="link"><a href="/forgot-password">Forgot Password?</a></div>
    <div class="link">New citizen? <a href="/register">Create an account</a></div>
    """)

@app.route("/forgot-password", methods=["GET","POST"])
def forgot_password():
    error = ""
    if request.method == "POST":
        mobile = request.form["mobile"].strip()
        ward = request.form["ward"]
        new_password = request.form["new_password"]
        confirm = request.form["confirm_password"]

        if len(new_password) < 6:
            error = "New password must be at least 6 characters long."
        elif new_password != confirm:
            error = "New Password and Confirm Password do not match."
        else:
            db = get_db()
            citizen = db.execute("SELECT * FROM citizens WHERE mobile=? AND ward=?",
                                 (mobile, ward)).fetchone()
            if not citizen:
                db.close()
                error = "No account found with this mobile number and ward. Please check your details."
            else:
                db.execute("UPDATE citizens SET password=? WHERE id=?",
                           (generate_password_hash(new_password), citizen["id"]))
                db.commit(); db.close()
                return redirect("/login?reset=1")

    msg = f"<div class='error'>{error}</div>" if error else ""
    return render_page("Forgot Password", msg + f"""
    <p>Verify your registered mobile number and ward to create a new password.</p>
    <form method="post">
      <label>Registered Mobile Number</label>
      <input name="mobile" maxlength="10" placeholder="Enter your registered mobile number" required>
      <label>Your Ward Number</label>
      <select name="ward" required><option value="">Select your ward</option>{ward_options()}</select>
      <label>Create New Password</label>
      <input type="password" name="new_password" placeholder="Minimum 6 characters" required>
      <label>Confirm New Password</label>
      <input type="password" name="confirm_password" placeholder="Enter the same password again" required>
      <button>Reset Password</button>
    </form>
    <div class="link">Remember your password? <a href="/login">Login here</a></div>
    """)

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "citizen_id" not in session:
        return redirect("/login")
    db = get_db()
    citizen = db.execute("SELECT * FROM citizens WHERE id=?", (session["citizen_id"],)).fetchone()
    if request.method == "POST":
        db.execute("""INSERT INTO suggestions(citizen_id,title,category,ward,location,description,created_at)
        VALUES(?,?,?,?,?,?,?)""",
        (citizen["id"],request.form["title"].strip(),request.form["category"],citizen["ward"],
         request.form["location"].strip(),request.form["description"].strip(),now()))
        db.commit(); db.close()
        return redirect("/dashboard")

    suggestions = db.execute("SELECT * FROM suggestions WHERE citizen_id=? ORDER BY id DESC",
                             (citizen["id"],)).fetchall()
    db.close()
    options = "".join([f"<option>{c}</option>" for c in CATEGORIES])
    content = f"""
    <p>Welcome, <b>{citizen['full_name']}</b> | {citizen['ward']} | {citizen['mobile']}</p>
    <h3>Submit a New Suggestion</h3>
    <form method="post">
      <label>Suggestion Title</label>
      <input name="title" placeholder="Example: Street light is not working" required>
      <label>Category</label><select name="category" required>{options}</select>
      <label>Exact Location</label>
      <input name="location" placeholder="Street, area or nearest landmark" required>
      <label>Detailed Description</label>
      <textarea name="description" rows="4" placeholder="Describe the problem clearly" required></textarea>
      <button>Submit Suggestion</button>
    </form>
    <h3>My Submitted Suggestions ({len(suggestions)})</h3>
    """
    if not suggestions:
        content += "<p>No suggestions submitted yet.</p>"
    for item in suggestions:
        content += f"""
        <div class="suggestion"><b>#{item['id']} - {item['title']}</b>
        <span class="badge {item['status']}">{item['status']}</span>
        <p class="meta">{item['category']} | {item['ward']} | {item['location']}<br>
        Submitted on {item['created_at']}</p><p>{item['description']}</p>"""
        if item["admin_reply"]:
            content += f"""<div class="reply"><b>Official Reply from Local Authority:</b><br>
            {item['admin_reply']}<p class="meta">Updated on {item['updated_at']}</p></div>"""
        content += "</div>"
    return render_page("Citizen Dashboard", content)

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    error = ""
    if request.method == "POST":
        if request.form["username"] == ADMIN_USERNAME and request.form["password"] == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/admin/dashboard")
        error = "Invalid admin username or password."
    msg = f"<div class='error'>{error}</div>" if error else ""
    return render_page("Admin Login", msg + """
    <p>Authorized access for Gram Panchayat / Municipality officials only.</p>
    <form method="post">
      <label>Admin Username</label><input name="username" required>
      <label>Admin Password</label><input type="password" name="password" required>
      <button>Login as Admin</button>
    </form>""")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/admin/login")
    status = request.args.get("status","All")
    db = get_db()
    query = """SELECT s.*,c.full_name,c.mobile FROM suggestions s
               JOIN citizens c ON c.id=s.citizen_id"""
    if status == "All":
        suggestions = db.execute(query+" ORDER BY s.id DESC").fetchall()
    else:
        suggestions = db.execute(query+" WHERE s.status=? ORDER BY s.id DESC",(status,)).fetchall()
    db.close()

    content = f"""
    <p>Total suggestions shown: <b>{len(suggestions)}</b></p>
    <form method="get"><label>Filter by Status</label>
    <select name="status"><option>All</option><option>Pending</option>
    <option>Reviewed</option><option>Resolved</option></select>
    <button>Apply Filter</button></form>"""

    for item in suggestions:
        content += f"""
        <div class="suggestion"><b>#{item['id']} - {item['title']}</b>
        <span class="badge {item['status']}">{item['status']}</span>
        <p class="meta">Citizen: {item['full_name']} | Mobile: {item['mobile']}<br>
        {item['category']} | {item['ward']} | {item['location']}<br>
        Submitted on {item['created_at']}</p><p>{item['description']}</p>
        <form method="post" action="/admin/reply/{item['id']}">
          <label>Update Status</label><select name="status">
          <option {'selected' if item['status']=='Pending' else ''}>Pending</option>
          <option {'selected' if item['status']=='Reviewed' else ''}>Reviewed</option>
          <option {'selected' if item['status']=='Resolved' else ''}>Resolved</option></select>
          <label>Official Reply</label>
          <textarea name="admin_reply" rows="3"
          placeholder="Explain the action taken to resolve this issue">{item['admin_reply']}</textarea>
          <button>Save Reply and Update Status</button>
        </form></div>"""
    return render_page("Admin Dashboard", content)

@app.route("/admin/reply/<int:suggestion_id>", methods=["POST"])
def admin_reply(suggestion_id):
    if not session.get("admin"):
        return redirect("/admin/login")
    db = get_db()
    db.execute("UPDATE suggestions SET status=?,admin_reply=?,updated_at=? WHERE id=?",
               (request.form["status"],request.form["admin_reply"].strip(),now(),suggestion_id))
    db.commit(); db.close()
    return redirect("/admin/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)), debug=True)