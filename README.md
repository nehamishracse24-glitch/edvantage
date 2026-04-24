# EdVantage Mini MOOC Platform

EdVantage is a complete Mini MOOC platform that integrates Machine Learning to evaluate student progress and provide actionable feedback. It features user roles (Teacher/Student), course and material management, an MCQ quiz engine, dynamic dashboards, and gamification.

## Features

- **User Roles**: Separate dashboards and permissions for Students and Teachers.
- **Course & Material Management**: Teachers can create courses and upload study materials (PDF/Text).
- **Quiz Module**: Create and attempt multiple-choice quizzes with automatic evaluation and a built-in timer.
- **Machine Learning**: Predicts a student's performance category (Good, Average, Poor) and Pass/Fail probability based on quiz scores, time taken, and attempt history.
- **Dashboards**:
  - *Teacher*: Monitor course metrics and track individual student performance across all quizzes.
  - *Student*: View enrolled courses, attempt quizzes, and analyze performance trends via Chart.js graphs.
- **Gamification**: Earn badges like "Quiz Master" and "Consistent Learner". Track daily login streaks to stay motivated.

## Technologies Used

- **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Frontend**: HTML5, Vanilla CSS (with modern Glassmorphism aesthetics), JavaScript, Chart.js
- **Machine Learning**: Scikit-Learn, Pandas, Joblib
- **Database**: SQLite (No external database setup required)

## Setup Instructions

1. **Clone or Extract the Project**
   Ensure all files are in your project directory.

2. **Create a Virtual Environment** (Optional but recommended)
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```
   > **Note for Windows users**: If you get a "running scripts is disabled on this system" error when trying to activate, run this command first: `Set-ExecutionPolicy Unrestricted -Scope Process`

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the Machine Learning Model**
   Before running the application for the first time, you need to train the AI model on the provided dummy dataset (`student_data.csv`).
   ```bash
   python ml_model.py
   ```
   *This will generate a `model.pkl` file in the root directory.*

5. **Run the Application**
   ```bash
   python app.py
   ```

6. **Access the Application**
   Open your web browser and navigate to `http://127.0.0.1:5000`.

## Dummy Data & Testing

You can register two accounts to test both flows:
- **Account 1 (Teacher)**: Register with role 'Teacher'. Create a course, add a PDF material, and create a quiz.
- **Account 2 (Student)**: Register with role 'Student'. Browse the course, view the material, and attempt the quiz. Complete the quiz quickly to see an "Average/Good" prediction, or fail it to see a "Poor" prediction along with recommendations.
