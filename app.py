import os
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
from models import db, User, Course, Material, Quiz, Question, QuizAttempt

try:
    from ml_model import predict_student_performance
except ImportError:
    # Fallback if scikit-learn is not installed
    def predict_student_performance(score, time_taken, attempt_number):
        if score >= 80:
            return {'category': 'Good', 'pass_fail': 'Pass', 'confidence': 95.0}
        elif score >= 40:
            return {'category': 'Average', 'pass_fail': 'Pass', 'confidence': 85.0}
        else:
            return {'category': 'Poor', 'pass_fail': 'Fail', 'confidence': 90.0}


app = Flask(__name__)
app.config['SECRET_KEY'] = 'my_super_secret_key_12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mooc.db'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize Database
with app.app_context():
    db.create_all()

# --- ROUTES ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, password=hashed_password, role=role)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            
            # Streak logic
            today = date.today()
            if user.last_login:
                delta = (today - user.last_login).days
                if delta == 1:
                    user.streak += 1
                elif delta > 1:
                    user.streak = 1
            else:
                user.streak = 1
            user.last_login = today
            db.session.commit()
            
            if user.role == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- TEACHER ROUTES ---

@app.route('/teacher_dashboard')
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    courses = Course.query.filter_by(teacher_id=current_user.id).all()
    
    # Get all students and their attempts for analytics
    students = User.query.filter_by(role='student').all()
    all_attempts = QuizAttempt.query.all()
    
    return render_template('teacher_dashboard.html', courses=courses, students=students, attempts=all_attempts)

@app.route('/create_course', methods=['GET', 'POST'])
@login_required
def create_course():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        course = Course(title=title, description=description, teacher_id=current_user.id)
        db.session.add(course)
        db.session.commit()
        flash('Course created successfully!', 'success')
        return redirect(url_for('teacher_dashboard'))
    return render_template('create_course.html')

@app.route('/course/<int:course_id>/upload', methods=['GET', 'POST'])
@login_required
def upload_material(course_id):
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    course = Course.query.get_or_404(course_id)
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        file = request.files.get('file')
        
        file_path = None
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
        material = Material(course_id=course.id, title=title, content=content, file_path=file_path)
        db.session.add(material)
        db.session.commit()
        flash('Material added successfully!', 'success')
        return redirect(url_for('teacher_dashboard'))
    return render_template('upload_material.html', course=course)

@app.route('/course/<int:course_id>/create_quiz', methods=['GET', 'POST'])
@login_required
def create_quiz(course_id):
    if current_user.role != 'teacher':
        return redirect(url_for('index'))
    course = Course.query.get_or_404(course_id)
    if request.method == 'POST':
        title = request.form.get('title')
        quiz = Quiz(course_id=course.id, title=title)
        db.session.add(quiz)
        db.session.commit()
        
        # We expect dynamically added questions from the frontend
        q_texts = request.form.getlist('q_text[]')
        opt_as = request.form.getlist('opt_a[]')
        opt_bs = request.form.getlist('opt_b[]')
        opt_cs = request.form.getlist('opt_c[]')
        opt_ds = request.form.getlist('opt_d[]')
        corrects = request.form.getlist('correct_opt[]')
        
        for i in range(len(q_texts)):
            question = Question(
                quiz_id=quiz.id, text=q_texts[i],
                opt_a=opt_as[i], opt_b=opt_bs[i],
                opt_c=opt_cs[i], opt_d=opt_ds[i],
                correct_opt=corrects[i]
            )
            db.session.add(question)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
        return redirect(url_for('teacher_dashboard'))
    return render_template('create_quiz.html', course=course)

# --- STUDENT ROUTES ---

@app.route('/student_dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('index'))
    courses = Course.query.all()
    attempts = QuizAttempt.query.filter_by(student_id=current_user.id).order_by(QuizAttempt.timestamp.desc()).all()
    return render_template('student_dashboard.html', courses=courses, attempts=attempts)

@app.route('/course/<int:course_id>')
@login_required
def view_course(course_id):
    course = Course.query.get_or_404(course_id)
    return render_template('view_course.html', course=course)

@app.route('/quiz/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def take_quiz(quiz_id):
    if current_user.role != 'student':
        return redirect(url_for('index'))
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if request.method == 'POST':
        # Evaluate Quiz
        score = 0
        total = len(quiz.questions)
        time_taken = int(request.form.get('time_taken', 10)) # In minutes, mapped from hidden field
        
        for q in quiz.questions:
            answer = request.form.get(f'q_{q.id}')
            if answer == q.correct_opt:
                score += 1
                
        percentage_score = (score / total) * 100 if total > 0 else 0
        
        # Get attempt number
        previous_attempts = QuizAttempt.query.filter_by(student_id=current_user.id, quiz_id=quiz.id).count()
        attempt_number = previous_attempts + 1
        
        # ML Prediction
        prediction = predict_student_performance(percentage_score, time_taken, attempt_number)
        
        attempt = QuizAttempt(
            student_id=current_user.id,
            quiz_id=quiz.id,
            score=int(percentage_score),
            time_taken=time_taken,
            attempt_number=attempt_number,
            performance_category=prediction['category'],
            pass_fail=prediction['pass_fail'],
            confidence=prediction['confidence']
        )
        db.session.add(attempt)
        
        # Update Badges (Gamification)
        badges = current_user.badges.split(',') if current_user.badges else []
        if percentage_score == 100 and "Quiz Master" not in badges:
            badges.append("Quiz Master")
        if current_user.streak >= 5 and "Consistent Learner" not in badges:
            badges.append("Consistent Learner")
            
        current_user.badges = ','.join([b for b in badges if b])
        db.session.commit()
        
        flash(f'Quiz submitted! Score: {percentage_score}%. Performance predicted as {prediction["category"]}.', 'success')
        return redirect(url_for('student_dashboard'))
        
    return render_template('take_quiz.html', quiz=quiz)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
