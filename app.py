from flask import Flask, render_template, request, redirect, session, url_for, flash, abort, send_from_directory
import sqlite3
import os
import random
import string
import datetime
import secrets
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
from init_db import initialize_database

app = Flask(__name__)
# Security: Strong secret keybbb
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))

# Use absolute path for database to avoid issues with current working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize database using the external script logic
if not os.path.exists(DB_PATH):
    initialize_database()
else:
    # Optional: Run initialization anyway to ensure new tables are added if missing
    initialize_database()

# Security: CSRF Protection
def generate_csrf_token():
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_hex(16)
    return session['_csrf_token']

app.jinja_env.globals['csrf_token'] = generate_csrf_token

@app.before_request
def csrf_protect():
    if request.method == "POST":
        token = session.get('_csrf_token')
        if not token or token != request.form.get('csrf_token'):
            abort(403)

@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return "<h1>403 Forbidden - CSRF Token Missing or Invalid</h1>", 403

# Helper function to generate unique ID
def generate_membership_id():
    # Example: LDR-2023-X8A2
    year = datetime.datetime.now().year
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"LDR-{year}-{suffix}"

# Context processor for current year
@app.context_processor
def inject_now():
    return {'current_year': datetime.datetime.now().year}

# الصفحة الرئيسية
@app.route("/", methods=["GET", "POST"])
def home():
    status = ""
    errors = {}
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        if len(name) < 2:
            errors["name"] = "الاسم خاصو يكون على الأقل حرفين"
        if "@" not in email:
            errors["email"] = "الإيميل غير صالح"
        if len(message) < 10:
            errors["message"] = "الرسالة قصيرة بزاف"

        if not errors:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("INSERT INTO messages (name,email,message) VALUES (?,?,?)",
                        (name, email, message))
            conn.commit()
            conn.close()
            status = "تم إرسال الرسالة بنجاح ✅"
        else:
            status = "كاين أخطاء ❌"

    return render_template("index.html", status=status, errors=errors)

# Join Page
@app.route("/join", methods=["GET", "POST"])
def join():
    errors = {}
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        birth_date = request.form.get("birth_date", "").strip()
        specialization = request.form.get("specialization", "").strip()
        message = request.form.get("message", "").strip()
        
        # File upload handling
        image_path = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Make filename unique to avoid overwrite
                unique_filename = f"{datetime.datetime.now().timestamp()}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                image_path = f"uploads/{unique_filename}"

        if len(full_name) < 3:
            errors["full_name"] = "الاسم يجب أن يكون ثلاثياً على الأقل"
        
        if not errors:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            
            # Check if email exists
            cur.execute("SELECT id FROM members WHERE email = ?", (email,))
            if cur.fetchone():
                errors["email"] = "هذا البريد الإلكتروني مسجل مسبقاً"
                conn.close()
            else:
                membership_id = generate_membership_id()
                join_date = datetime.date.today().strftime("%Y-%m-%d")
                status = "pending"
                
                try:
                    cur.execute("""
                        INSERT INTO members (membership_id, full_name, email, birth_date, specialization, join_date, image_path, message, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (membership_id, full_name, email, birth_date, specialization, join_date, image_path, message, status))
                    conn.commit()
                    conn.close()
                    return redirect(url_for('member_profile', membership_id=membership_id))
                except Exception as e:
                    conn.close()
                    print(e)
                    errors["general"] = "حدث خطأ أثناء التسجيل. حاول مرة أخرى."

    return render_template("join.html", errors=errors)

# Activities Page
@app.route("/activities")
def activities():
    return render_template("activities.html")

# Member Profile
@app.route("/member/<membership_id>")
def member_profile(membership_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM members WHERE membership_id = ?", (membership_id,))
    member = cur.fetchone()
    conn.close()
    
    if not member:
        abort(404)
        
    # Convert tuple to dictionary
    member_data = {
        "id": member[0],
        "membership_id": member[1],
        "full_name": member[2],
        "email": member[3],
        "birth_date": member[4],
        "specialization": member[5],
        "join_date": member[6],
        "image_path": member[7] if len(member) > 7 else None,
        "message": member[8] if len(member) > 8 else None,
        "status": member[9] if len(member) > 9 else "pending"
    }
    
    return render_template("member.html", member=member_data)

# صفحة Login Admin
@app.route("/login", methods=["GET","POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        # Fetch admin by username only first
        cur.execute("SELECT * FROM admin WHERE username=?", (username,))
        admin_data = cur.fetchone()
        conn.close()

        # Check password hash
        if admin_data and check_password_hash(admin_data[2], password):
            session["admin"] = True
            return redirect("/admin")
        else:
            error = "معلومات الدخول خاطئة"

    return render_template("login.html", error=error)

# صفحة Admin لرؤية الرسائل والأعضاء
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Get messages
    cur.execute("SELECT * FROM messages ORDER BY id DESC")
    messages = cur.fetchall()
    
    # Get members
    cur.execute("SELECT * FROM members ORDER BY id DESC")
    members_raw = cur.fetchall()
    
    # Process members for template
    members = []
    for m in members_raw:
        members.append({
            "id": m[0],
            "membership_id": m[1],
            "full_name": m[2],
            "email": m[3],
            "birth_date": m[4],
            "specialization": m[5],
            "join_date": m[6],
            "image_path": m[7] if len(m) > 7 else None,
            "message": m[8] if len(m) > 8 else None,
            "status": m[9] if len(m) > 9 else "pending"
        })
    
    conn.close()
    return render_template("admin.html", messages=messages, members=members)

# Approve Member Route
@app.route("/approve_member/<membership_id>")
def approve_member(membership_id):
    if not session.get("admin"):
        return redirect("/login")
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE members SET status = 'approved' WHERE membership_id = ?", (membership_id,))
    conn.commit()
    conn.close()
    
    return redirect("/admin")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# SEO Routes
@app.route("/robots.txt")
def robots():
    return send_from_directory(os.path.join(BASE_DIR, 'static'), 'robots.txt')

@app.route("/sitemap.xml")
def sitemap():
    return send_from_directory(os.path.join(BASE_DIR, 'static'), 'sitemap.xml')

if __name__ == "__main__":
    # Cloud Run sets the PORT environment variable automatically
    port = int(os.environ.get("PORT", 8080))
    # Disable debug mode in production - HTTPS handled by Cloud Run
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
