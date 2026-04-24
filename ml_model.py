import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
import joblib
import os

MODEL_FILE = 'model.pkl'

def train_model():
    df = pd.read_csv('student_data.csv')
    
    X = df[['score', 'time_taken', 'attempt_number']]
    # We want to predict both performance_category and pass_fail.
    # We can train two separate models or one model that predicts category,
    # and infer pass/fail. Or just predict category. Let's predict category,
    # and derive pass/fail (Poor -> Fail, Average/Good -> Pass).
    # But user asked to predict a) Pass/Fail b) Performance category.
    # Let's train two models for simplicity.
    
    y_cat = df['performance_category']
    y_pass = df['pass_fail']
    
    # Model 1: Category
    clf_cat = DecisionTreeClassifier(max_depth=5, random_state=42)
    clf_cat.fit(X, y_cat)
    
    # Model 2: Pass/Fail
    clf_pass = DecisionTreeClassifier(max_depth=5, random_state=42)
    clf_pass.fit(X, y_pass)
    
    joblib.dump({'category_model': clf_cat, 'pass_model': clf_pass}, MODEL_FILE)
    print("Models trained and saved successfully.")

def predict_student_performance(score, time_taken, attempt_number):
    if not os.path.exists(MODEL_FILE):
        train_model()
        
    models = joblib.load(MODEL_FILE)
    clf_cat = models['category_model']
    clf_pass = models['pass_model']
    
    input_data = pd.DataFrame([[score, time_taken, attempt_number]], columns=['score', 'time_taken', 'attempt_number'])
    
    cat_pred = clf_cat.predict(input_data)[0]
    pass_pred = clf_pass.predict(input_data)[0]
    
    # Probabilities
    cat_prob = clf_cat.predict_proba(input_data)[0].max()
    pass_prob = clf_pass.predict_proba(input_data)[0].max()
    
    return {
        'category': cat_pred,
        'pass_fail': 'Pass' if pass_pred == 1 else 'Fail',
        'confidence': round(pass_prob * 100, 2)
    }

if __name__ == '__main__':
    train_model()
