from flask import Flask, render_template, request, redirect, url_for, session,jsonify
from flask import request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from config import Config
from datetime import datetime
import difflib
import json

import os



app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin / student




class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    questions = db.relationship('Question', backref='exam', lazy=True)






class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'), nullable=False)

    question = db.Column(db.String(255), nullable=False)
    question_type = db.Column(db.String(50), nullable=False)   # mcq / descriptive

    choices = db.Column(db.Text)           # JSON string (MCQ only)
    correct_answer = db.Column(db.String(255))



class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'))
    marks = db.Column(db.Integer)
 


class ProctorLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    exam_id = db.Column(db.Integer)
    reason = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime)


class Recording(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'))
    filename = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship('User')
    exam = db.relationship('Exam')


# ---------------- HELPERS ---------------- #


def login_required(role=None):
    def wrapper(func):
        @wraps(func)
        def decorated(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if role and session.get('role') != role:
                return redirect(url_for('login'))
            return func(*args, **kwargs)
        return decorated
    return wrapper



# ---------------- LOGIN ---------------- #
@app.route('/about')
def about():
    return render_template('about.html')

# home page

@app.route('/')
def home():
    return render_template('home.html')



#login


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role

            return redirect(
                url_for('admin_dashboard') if user.role == 'admin'
                else url_for('student_dashboard')
            )

        return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')








#logout

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------- ADMIN ---------------- #

@app.route('/admin/dashboard')
@login_required('admin')
def admin_dashboard():
    exams = Exam.query.all()
    # return render_template('admin/dashboard.html', exams=exams, os=os)
    # In admin_dashboard route
    recordings = Recording.query.all()
    return render_template('admin/dashboard.html', exams=exams, recordings=recordings )



@app.route('/admin/create_exam', methods=['GET', 'POST'])
@login_required('admin')
def create_exam():
    if request.method == 'POST':
        name = request.form.get('name')
        duration = request.form.get('duration')
        
        if not name or not duration:
            return "Missing data", 400
        
        exam = Exam(
            name=name,
            duration=int(duration),
            
        )

        db.session.add(exam)
        db.session.commit()

        return redirect(url_for('admin_dashboard'))

    return render_template('admin/create_exam.html')




import json


@app.route('/admin/add_question/<int:exam_id>', methods=['GET', 'POST'])
@login_required('admin')
def add_question(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    questions = Question.query.filter_by(exam_id=exam_id).all()

    if request.method == 'POST':
        question_text = request.form['question']
        qtype = request.form['question_type']

        if qtype == 'mcq':
            raw_options = [
                request.form.get('option1'),
                request.form.get('option2'),
                request.form.get('option3'),
                request.form.get('option4')
            ]

            # Remove empty options but remember original indexes
            options = [opt.strip() for opt in raw_options if opt and opt.strip()]
            if len(options) < 2:
                return "Please enter at least 2 options", 400

            correct_value = request.form.get('correct_answer')
            if not correct_value:
                return "Please select correct answer", 400

            correct_index = int(correct_value) - 1  # 0-based

            # Map correct_index to filtered options
            filled_options = []
            filtered_correct_index = None
            for i, opt in enumerate(raw_options):
                if opt and opt.strip():
                    filled_options.append(opt.strip())
                    if i == correct_index:
                        filtered_correct_index = len(filled_options) - 1

            if filtered_correct_index is None:
                return "Correct answer does not match filled options", 400

            question = Question(
                exam_id=exam_id,
                question=question_text,
                question_type='mcq',
                choices=json.dumps(filled_options),
                correct_answer=str(filtered_correct_index)
            )

        elif qtype == 'descriptive':
            correct_answer = request.form.get('desc_correct_answer')
            if not correct_answer:
                return "Please provide correct answer for descriptive question", 400
            question = Question(
                exam_id=exam_id,
                question=question_text,
                question_type='descriptive',
                correct_answer=correct_answer.strip()
            )

        else:
            return "Invalid question type", 400

        db.session.add(question)
        db.session.commit()
        return redirect(url_for('add_question', exam_id=exam_id))

    return render_template(
        'admin/add_question.html',
        exam=exam,
        questions=questions
    )





@app.route('/admin/result')
@login_required('admin')
def admin_results():
    results = db.session.query(Result, User, Exam)\
        .join(User, Result.student_id == User.id)\
        .join(Exam, Result.exam_id == Exam.id)\
        .all()

    return render_template('admin/result.html', results=results)


@app.route('/admin/delete_exam/<int:exam_id>', methods=['POST'])
@login_required('admin')
def delete_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)

    # delete related questions & results first
    Question.query.filter_by(exam_id=exam_id).delete()
    Result.query.filter_by(exam_id=exam_id).delete()

    db.session.delete(exam)
    db.session.commit()

    return redirect(url_for('admin_dashboard'))




@app.route('/admin/delete_recording/<int:recording_id>', methods=['POST'])
@login_required('admin')
def delete_recording(recording_id):

    recording = Recording.query.get_or_404(recording_id)

    # Delete video file from folder
    file_path = os.path.join('static', 'recordings', recording.filename)

    if os.path.exists(file_path):
        os.remove(file_path)

    # Delete database entry
    db.session.delete(recording)
    db.session.commit()

    return redirect(url_for('admin_dashboard'))



# ---------------- STUDENT ---------------- #

@app.route('/student/dashboard')
@login_required('student')
def student_dashboard():
    exams = Exam.query.all()
    return render_template('student/dashboard.html', exams=exams)

# @property
# def choices_list(self):
#     return json.loads(self.choices) if self.choices else []



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if User.query.filter_by(username=username).first():
            return render_template(
                'register.html',
                error="Username already exists"
            )

        user = User(
            username=username,
            password=generate_password_hash(password),
            role='student'
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please login.")
        return redirect(url_for('login'))

    return render_template('register.html')




@app.route('/student/exam/<int:exam_id>', methods=['GET', 'POST'])
@login_required('student')
def student_exam(exam_id):

    exam = Exam.query.get_or_404(exam_id)

    existing_result = Result.query.filter_by(
        student_id=session['user_id'],
        exam_id=exam_id
    ).first()

    if existing_result:
        return redirect(url_for('student_result', exam_id=exam_id))

    questions = Question.query.filter_by(exam_id=exam_id).all()

    # Convert choices JSON
    for q in questions:
        if q.question_type == "mcq" and q.choices:
            q.choice_list = json.loads(q.choices)
        else:
            q.choice_list = []

    #  POST BLOCK STARTS HERE
    if request.method == 'POST':

        score = 0   #  MUST BE INSIDE POST

        for q in questions:
            user_answer = request.form.get(f"answer_{q.id}")

            if not user_answer:
                continue

            if q.question_type == 'mcq':
                if user_answer == q.correct_answer:
                    score += 1

            elif q.question_type == 'descriptive':
                if q.correct_answer:

                    correct = q.correct_answer.strip().lower()
                    answer = user_answer.strip().lower()

                    similarity = difflib.SequenceMatcher(None, correct, answer).ratio()

                    print("Correct:", correct)
                    print("User:", answer)
                    print("Similarity:", similarity)

                    if similarity >= 0.7:   # 70% matching
                        score += 1

        # Save result INSIDE POST
        result = Result(
            student_id=session['user_id'],
            exam_id=exam_id,
            marks=score
        )

        db.session.add(result)
        db.session.commit()

        return redirect(url_for('student_result', exam_id=exam_id))

    # GET request only renders exam
    return render_template(
        'student/exam.html',
        exam=exam,
        questions=questions
    )     








@app.route('/student/result/<int:exam_id>')
@login_required('student')
def student_result(exam_id):
    # 1. Fetch the student's result
    result = Result.query.filter_by(
        student_id=session['user_id'],
        exam_id=exam_id
    ).first()

    # 2. Fetch the exam details
    exam = Exam.query.get_or_404(exam_id)

    # 3. FIX: Query the Question model directly to get the count
    # Replace 'Question' with whatever your question model is actually named
    total_q = Question.query.filter_by(exam_id=exam_id).count()

    print(f"Fetched Result: {result}, Total Questions: {total_q}")

    return render_template(
        'student/result.html',
        result=result,
        exam=exam,
        total_questions=total_q
    )


# delete
@app.route('/admin/delete_result/<int:result_id>', methods=['POST'])
@login_required('admin')
def delete_result(result_id):
    result = Result.query.get_or_404(result_id)
    db.session.delete(result)
    db.session.commit()
    return redirect(url_for('admin_results'))









@app.route("/log_warning", methods=["POST"])
@login_required('student')
def log_warning():
    data = request.get_json()
    reason = data.get("reason")

    log = ProctorLog(
        student_id=session['user_id'],
        exam_id=request.referrer.split("/")[-1] if request.referrer else 0,
        reason=reason,
        timestamp=datetime.now()
    )

    db.session.add(log)
    db.session.commit()

    return jsonify({"status": "logged"})






@app.route('/upload_video', methods=['POST'])
@login_required('student')
def upload_video():

    if 'video' not in request.files:
        return "No video file", 400

    video = request.files['video']
    exam_id = request.form.get("exam_id")

    upload_folder = os.path.join('static', 'recordings')
    os.makedirs(upload_folder, exist_ok=True)

    filename = f"student_{session['user_id']}_exam_{exam_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.webm"
    filepath = os.path.join(upload_folder, filename)

    video.save(filepath)

    # 🔥 Save in database
    recording = Recording(
        student_id=session['user_id'],
        exam_id=exam_id,
        filename=filename
    )

    db.session.add(recording)
    db.session.commit()

    return "Video saved successfully"



# ---------------- INIT ---------------- #

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username='admin').first():
            db.session.add(User(
                username='admin',
                password=generate_password_hash('admin123'),
                role='admin'
            ))

      

        db.session.commit()

    app.run(debug=True)











