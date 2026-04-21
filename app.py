from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super_secret_key"

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect("lawhelp.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ================= ROUTES =================

@app.route("/")
def home():
    return render_template("index.html")

# ================= SIGNUP =================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        try:
            conn = sqlite3.connect("lawhelp.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                           (name, email, password))
            conn.commit()
            conn.close()
            flash("Account created successfully. Please login.")
            return redirect(url_for("login"))
        except:
            flash("Email already exists!")
            return redirect(url_for("signup"))

    return render_template("signup.html")

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("lawhelp.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user"] = user[1]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password")
            return redirect(url_for("login"))

    return render_template("login.html")

# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["user"])

# ================= EMERGENCY ASSISTANT =================
@app.route("/emergency", methods=["GET", "POST"])
def emergency():
    if "user" not in session:
        return redirect(url_for("login"))

    result = None

    if request.method == "POST":
        text = request.form["case_text"].lower()

        case_type = "Unknown"
        ipc_sections = []
        risk = "Low"

        # ===== ANALYSIS LOGIC =====
        if any(word in text for word in ["kill", "murder", "attack", "threat", "weapon"]):
            case_type = "Criminal"
            ipc_sections.append("IPC 302 - Murder")
            ipc_sections.append("IPC 506 - Criminal Intimidation")
            risk = "High"

        elif any(word in text for word in ["fraud", "cheat", "scam", "money"]):
            case_type = "Criminal"
            ipc_sections.append("IPC 420 - Cheating")
            ipc_sections.append("IPC 406 - Criminal Breach of Trust")
            risk = "High"

        elif any(word in text for word in ["divorce", "marriage", "custody", "wife", "husband"]):
            case_type = "Civil"
            ipc_sections.append("Family Law - Divorce/Custody")
            risk = "Medium"

        elif any(word in text for word in ["property", "land", "rent", "tenant"]):
            case_type = "Civil"
            ipc_sections.append("Property Dispute Law")
            risk = "Medium"

        else:
            case_type = "General Legal Issue"
            ipc_sections.append("Consult a lawyer for detailed guidance")
            risk = "Low"

        result = {
            "case_type": case_type,
            "ipc": ipc_sections,
            "risk": risk
        }

    return render_template("emergency.html", result=result)

# ================= LAWYER PAGE =================
@app.route("/lawyer")
def lawyer():
    if "user" not in session:
        return redirect(url_for("login"))
    return "<h2>Find a Lawyer Page (Coming Soon)</h2>"

# ================= AI CHAT =================
@app.route("/ai-chat")
def ai_chat():
    if "user" not in session:
        return redirect(url_for("login"))
    return "<h2>AI Legal Chat Page (Coming Soon)</h2>"

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)