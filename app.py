from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Mail, Message
import random
import time

from agents import run_assessment
from agents import generate_roadmap

from crewai import Crew
import json
import re
from agents import evaluate_assessment
from agents import recommend_career
import pdfplumber

from agents import analyze_resume
from dotenv import load_dotenv
import os

load_dotenv()
# -----------------------------------
# FLASK SETUP
# -----------------------------------

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")

# -----------------------------------
# DATABASE
# -----------------------------------

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)

# -----------------------------------
# EMAIL CONFIGURATION
# -----------------------------------

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True

app.config['MAIL_USERNAME'] = os.getenv("MAIL_USERNAME")
app.config['MAIL_PASSWORD'] = os.getenv("MAIL_PASSWORD")
mail = Mail(app)

# -----------------------------------
# DATABASE MODEL
# -----------------------------------

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(200),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(200),
        nullable=False
    )
class Profile(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    fullname = db.Column(db.String(100))

    age = db.Column(db.String(20))

    branch = db.Column(db.String(100))

    year = db.Column(db.String(50))

    cgpa = db.Column(db.String(20))

    skills = db.Column(db.String(500))

    interests = db.Column(db.String(500))

    goal = db.Column(db.String(500))    

# -----------------------------------
# CREATE DATABASE
# -----------------------------------
class AssessmentQuestion(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    question = db.Column(db.Text)

    option_a = db.Column(db.String(200))
    option_b = db.Column(db.String(200))
    option_c = db.Column(db.String(200))
    option_d = db.Column(db.String(200))

    


class AssessmentAnswer(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    question_id = db.Column(db.Integer)

    selected_answer = db.Column(db.String(200))

with app.app_context():
    db.create_all()

# -----------------------------------
# HOME PAGE
# -----------------------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

# -----------------------------------
# REGISTER PAGE
# -----------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            return render_template(
                "error.html",
                message="Email already registered",
                back_url="/register"
            )

        otp = str(random.randint(100000, 999999))

        session['register_otp'] = otp
        session['otp_time'] = time.time()

        session['temp_username'] = username
        session['temp_email'] = email
        session['temp_password'] = password

        message = Message(
            subject='AI Career Guidance OTP',
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )

        message.body = f"""
Hello {username}

Your OTP is:

{otp}

AI Career Guidance Team
"""

        mail.send(message)

        return redirect('/verify_otp')

    return render_template('register.html')
    


@app.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp():

    if request.method == 'POST':

        try:

            entered_otp = request.form['otp']
            if time.time() - session.get('otp_time', 0) > 120:
                return "OTP Expired. Please click Resend OTP."

            if entered_otp == session.get('register_otp'):

                existing_user = User.query.filter(
                    (User.email == session['temp_email']) |
                    (User.username == session['temp_username'])
                ).first()

                if existing_user:
                    return render_template(
                        "error.html",
                        message="Account already exists",
                        back_url="/register"
                    )

                if existing_user:
                    return "Email already registered. Please login."

                hashed_password = generate_password_hash(
                    session['temp_password']
                )

    

                new_user = User(
                    username=session['temp_username'],
                    email=session['temp_email'],
                    password=hashed_password
                )

                db.session.add(new_user)
                db.session.commit()

                return redirect('/success')

            return render_template("error.html", message="Invalid OTP. Please check your email and try again.",back_url="/verify_otp")

        except Exception as e:

            return f"ERROR: {e}"

    return render_template('otp.html')
@app.route('/resend_otp', methods=['POST'])
def resend_otp():

    otp = str(random.randint(100000,999999))

    session['register_otp'] = otp

    email = session['temp_email']

    message = Message(
        subject='AI Career Guidance OTP',
        sender=app.config['MAIL_USERNAME'],
        recipients=[email]
    )

    message.body = f"""

Your New OTP is:

{otp}

AI Career Guidance Team

"""

    mail.send(message)

    return redirect('/verify_otp')

        # -----------------------------------
        # CREATE ACCOUNT
        # -----------------------------------


# -----------------------------------
# LOGIN PAGE
# -----------------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            session['username'] = username

            return redirect(url_for('dashboard'))

        else:
            return render_template("error.html",message="Invalid Username or Password",back_url="/login")


    return render_template('login.html')

# -----------------------------------
# DASHBOARD
# -----------------------------------

@app.route('/dashboard')
def dashboard():

    username = session.get('username')

    return render_template(
        'dashboard.html',
        username=username
    )

@app.route('/main_dashboard')
def main_dashboard():

    return render_template(
        'main_dashboard.html',
        username=session.get('username')
    )
# -----------------------------------
# DATABASE MODEL
# -----------------------------------



# -----------------------------------
# LOGOUT
# -----------------------------------
@app.route('/profile', methods=['GET', 'POST'])
def profile():

    if request.method == 'POST':

        profile = Profile(

            username=session.get('username'),

            fullname=request.form['fullname'],

            age=request.form['age'],

            branch=request.form['branch'],

            year=request.form['year'],

            cgpa=request.form['cgpa'],

            skills=request.form['skills'],

            interests=request.form['interests'],

            goal=request.form['goal']
        )

        db.session.add(profile)
        db.session.commit()

        return redirect('/main_dashboard')

    return render_template('profile.html')
@app.route('/assessment')
def assessment():

    username = session.get('username')

    profile = Profile.query.filter_by(
        username=username
    ).first()

    return render_template(
        'assessment.html',
        profile=profile
    )
@app.route('/generate_assessment')
def generate_assessment():

    profile = Profile.query.filter_by(
        username=session.get('username')
    ).first()

    result = run_assessment(profile)

    return str(result)
@app.route('/career_recommendation')
def career_recommendation():

    if not session.get("assessment_completed"):

       return render_template(
    "assessment_required.html"
    )
    career_report = session.get("career_report")
    

    return render_template(
        "career_recommendation.html",
        career_report=career_report
    )
@app.route('/roadmap')
def roadmap():

    if not session.get("assessment_completed"):

        return render_template(
            "assessment_required.html"
        )

    roadmap_report = session.get(
        "roadmap_report"
    )

    return render_template(
        "roadmap.html",
        roadmap_report=roadmap_report
    )
@app.route('/skill_tracker')
def skill_tracker():
    return render_template('skill_tracker.html')



@app.route('/resume_analyzer')
def resume_analyzer():

    if not session.get("assessment_completed"):

        return render_template(
            "assessment_required.html"
        )

    return render_template(
        'resume_analyzer.html'
    )

@app.route('/course_recommendation')
def course_recommendation():

    if not session.get("assessment_completed"):

        return render_template(
            "assessment_required.html"
        )

    return render_template(
        'course_recommendation.html'
    )

@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('login'))
@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/assessment_exam')
def assessment_exam():

    questions = [

        {
            "id":1,
            "question":"What is Python?",
            "option_a":"Programming Language",
            "option_b":"Database",
            "option_c":"Browser",
            "option_d":"Operating System"
        },

        {
            "id":2,
            "question":"What is Flask?",
            "option_a":"Framework",
            "option_b":"Database",
            "option_c":"Browser",
            "option_d":"IDE"
        }

    ]

    return render_template(
        "assessment_exam.html",
        questions=questions
    )
@app.route('/submit_assessment', methods=['POST'])
def submit_assessment():

    questions = session.get("questions")

    score = 0
    session["assessment_completed"] = True
    correct = 0
    wrong = 0

    correct_answers = []
    wrong_answers = []

    for index, q in enumerate(questions, start=1):

        selected = request.form.get(f"q{index}")

        if selected == q["answer"]:

            score += 1
            correct += 1

            correct_answers.append(
                q["question"]
            )

        else:

            wrong += 1

            wrong_answers.append({

                "question": q["question"],

                "your_answer": selected,

                "correct_answer": q["answer"]
            })

    profile = Profile.query.filter_by(
        username=session.get("username")
    ).first()

    try:

        report = evaluate_assessment(
        profile,
        score
    )

    except Exception as e:

        return f"Evaluation Agent Error: {e}"
    try:

        career_report = recommend_career(
        profile,
        score,
        report
    )

    except Exception as e:

        return f"Career Agent Error: {e}"
    session["career_report"] = str(career_report)
    try:

        roadmap_report = generate_roadmap(
        profile,
        career_report
    )

    except Exception as e:

        return f"Roadmap Agent Error: {e}"
    session["roadmap_report"] = str(
        roadmap_report
    )
    if score >= 8:
        level = "Advanced"

    elif score >= 5:
        level = "Intermediate"
    else:
        level = "Beginner"
    return render_template(

        "assessment_report.html",

        score=score,

        correct=correct,

        wrong=wrong,

        report=report,

        level=level,

        wrong_answers=wrong_answers
    )
@app.route('/start_assessment')
def start_assessment():

    profile = Profile.query.filter_by(
        username=session.get('username')
    ).first()

    result = run_assessment(profile)

    result = re.sub(r"```json|```", "", str(result)).strip()

    questions = json.loads(result)

    # SAVE QUESTIONS IN SESSION
    session["questions"] = questions

    return render_template(
        "assessment_exam.html",
        questions=questions
    )
@app.route('/assessment_result')
def assessment_result():

    score = request.args.get('score')

    profile = Profile.query.filter_by(
        username=session.get('username')
    ).first()

    report = evaluate_assessment(
        profile,
        score
    )

    return render_template(

        "assessment_report.html",

        score=score,

        report=report
    )
@app.route(
    '/analyze_resume',
    methods=['POST']
)
def analyze_resume_route():

    resume_file = request.files['resume']

    resume_text = ""

    with pdfplumber.open(
        resume_file
    ) as pdf:

        for page in pdf.pages:

            resume_text += (
                page.extract_text() or ""
            )

    profile = Profile.query.filter_by(
        username=session.get("username")
    ).first()

    career_report = session.get(
        "career_report"
    )

    roadmap_report = session.get(
        "roadmap_report"
    )

    report = analyze_resume(

        profile,

        career_report,

        roadmap_report,

        resume_text
    )

    return render_template(

        "resume_report.html",

        report=report
    )
# -----------------------------------
# RUN APPLICATION
# -----------------------------------


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)