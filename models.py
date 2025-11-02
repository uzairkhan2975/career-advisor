from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    full_name = db.Column(db.String(100))
    education = db.Column(db.String(200))
    experience_years = db.Column(db.Integer)
    current_role = db.Column(db.String(100))
    location = db.Column(db.String(100))
    current_salary_inr = db.Column(db.Float)

    skills = db.relationship('UserSkill', backref='user', lazy=True)
    assessments = db.relationship('Assessment', backref='user', lazy=True)
    career_paths = db.relationship('UserCareerPath', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class UserSkill(db.Model):
    __tablename__ = 'user_skills'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    proficiency_level = db.Column(db.String(50))
    years_experience = db.Column(db.Float)
    last_used = db.Column(db.String(50))

class Assessment(db.Model):
    __tablename__ = 'assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    selected_skills = db.Column(db.Text)
    interests = db.Column(db.Text)
    results = db.Column(db.Text)

class UserCareerPath(db.Model):
    __tablename__ = 'user_career_paths'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    career_title = db.Column(db.String(200), nullable=False)
    target_role = db.Column(db.String(200))
    current_match_score = db.Column(db.Float)
    target_match_score = db.Column(db.Float)
    target_salary_inr = db.Column(db.Float)
    timeline_months = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class Career(db.Model):
    __tablename__ = 'careers'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    recommended_courses = db.Column(db.Text)
    average_salary_inr = db.Column(db.Float)
    salary_range_min_inr = db.Column(db.Float)
    salary_range_max_inr = db.Column(db.Float)
    growth_rate = db.Column(db.Float)
    demand_level = db.Column(db.String(50))
    entry_barrier = db.Column(db.String(50))
    remote_friendly = db.Column(db.Boolean, default=True)
    indian_market_demand = db.Column(db.String(50))

class JobMarketData(db.Model):
    __tablename__ = 'job_market_data'
    
    id = db.Column(db.Integer, primary_key=True)
    career_title = db.Column(db.String(200))
    location = db.Column(db.String(100))
    salary_inr = db.Column(db.Float)
    job_postings = db.Column(db.Integer)
    trend = db.Column(db.String(50))
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)