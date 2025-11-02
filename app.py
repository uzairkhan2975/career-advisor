from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, UserSkill, Assessment, UserCareerPath, Career, JobMarketData
from recommender import recommender
import json
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai-career-advisor-india-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///career_recommender.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    recent_assessments = Assessment.query.filter_by(user_id=current_user.id).order_by(Assessment.timestamp.desc()).limit(5).all()
    active_paths = UserCareerPath.query.filter_by(user_id=current_user.id, is_active=True).all()
    
    return render_template('dashboard.html', recent_assessments=recent_assessments, active_paths=active_paths)

@app.route('/assessment')
@login_required
def assessment():
    return render_template('assessment.html')

@app.route('/recommend', methods=['POST'])
@login_required
def get_recommendations():
    try:
        user_data = request.json
        user_skills = user_data.get('skills', '')
        user_interests = user_data.get('interests', '')
        
        print(f"🎯 Received request from {current_user.username} - Skills: {user_skills}")
        
        recommendations = recommender.recommend_careers(user_skills, user_interests)
        
        if recommendations:
            top_career_gaps = recommendations[0]['skill_gaps']
            learning_recs = recommender.get_learning_recommendations(top_career_gaps)
            recommendations[0]['learning_recommendations'] = learning_recs
        
        assessment_record = Assessment(
            user_id=current_user.id,
            selected_skills=json.dumps(user_skills.split(',')),
            interests=json.dumps(user_interests.split(',')),
            results=json.dumps(recommendations)
        )
        db.session.add(assessment_record)
        db.session.commit()
        
        print(f"✅ Generated {len(recommendations)} recommendations for {current_user.username}")
        
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/save-career-path', methods=['POST'])
@login_required
def save_career_path():
    try:
        data = request.json
        career_path = UserCareerPath(
            user_id=current_user.id,
            career_title=data['career_title'],
            target_role=data.get('target_role', data['career_title']),
            current_match_score=data['current_match_score'],
            target_match_score=data.get('target_match_score', 90),
            target_salary_inr=data.get('target_salary_inr', 0),
            timeline_months=data.get('timeline_months', 12)
        )
        db.session.add(career_path)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Career path saved!'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.education = request.form.get('education')
        current_user.experience_years = request.form.get('experience_years')
        current_user.current_role = request.form.get('current_role')
        current_user.location = request.form.get('location')
        current_user.current_salary_inr = request.form.get('current_salary_inr')
        
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('profile'))
    
    return render_template('profile.html')

def init_db():
    with app.app_context():
        db.create_all()
        print("✅ Database initialized!")

if __name__ == '__main__':
    init_db()
    print("🌐 Starting Flask server...")
    print("🇮🇳 AI Career Advisor - INR Version")
    print("📧 Visit: http://localhost:5000")
    app.run(debug=True, port=5000)