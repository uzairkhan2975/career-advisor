import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import json

class CareerRecommender:
    def __init__(self):
        self.careers_df = None
        self.skills_df = None
        self.vectorizer = TfidfVectorizer()
        self.career_vectors = None
        
    def load_data(self):
        """Load career and skills data"""
        try:
            self.careers_df = pd.read_csv('data/careers.csv')
            self.skills_df = pd.read_csv('data/skills.csv')
            print("✅ Data loaded successfully!")
            print(f"📊 Loaded {len(self.careers_df)} careers and {len(self.skills_df)} skills")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
    
    def prepare_career_vectors(self):
        """Convert career skills to vectors for similarity calculation"""
        career_skills = self.careers_df['required_skills'].tolist()
        self.career_vectors = self.vectorizer.fit_transform(career_skills)
        print("✅ Career vectors prepared!")
    
    def calculate_match_score(self, user_skills, career_skills):
        """Calculate match score between user skills and career requirements"""
        user_skills_list = user_skills.split(',')
        career_skills_list = career_skills.split(',')
        
        common_skills = set(user_skills_list) & set(career_skills_list)
        
        if len(career_skills_list) > 0:
            match_percentage = len(common_skills) / len(career_skills_list) * 100
        else:
            match_percentage = 0
            
        return min(match_percentage, 100), list(common_skills)
    
    def get_skill_gaps(self, user_skills, career_skills):
        """Identify skills user needs to learn"""
        user_skills_list = user_skills.split(',')
        career_skills_list = career_skills.split(',')
        
        missing_skills = set(career_skills_list) - set(user_skills_list)
        return list(missing_skills)
    
    def format_salary_inr(self, salary):
        """Format salary in Indian numbering system"""
        if salary >= 10000000:
            return f'₹{salary/10000000:.1f} Cr'
        elif salary >= 100000:
            return f'₹{salary/100000:.1f} L'
        else:
            return f'₹{salary:,.0f}'
    
    def recommend_careers(self, user_skills, user_interests="", top_n=5):
        """Generate career recommendations based on user skills"""
        recommendations = []
        
        for _, career in self.careers_df.iterrows():
            match_score, common_skills = self.calculate_match_score(user_skills, career['required_skills'])
            skill_gaps = self.get_skill_gaps(user_skills, career['required_skills'])
            
            interest_boost = 0
            if user_interests and any(interest in career['description'].lower() for interest in user_interests.split(',')):
                interest_boost = 10
            
            final_score = min(match_score + interest_boost, 100)
            
            salary_formatted = self.format_salary_inr(career['average_salary_inr'])
            
            recommendations.append({
                'career_id': career['career_id'],
                'title': career['career_title'],
                'match_score': round(final_score, 1),
                'description': career['description'],
                'common_skills': common_skills,
                'skill_gaps': skill_gaps,
                'growth_rate': career['growth_rate'],
                'average_salary': career['average_salary_inr'],
                'salary_formatted': salary_formatted,
                'indian_market_demand': career['indian_market_demand']
            })
        
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)
        return recommendations[:top_n]
    
    def get_learning_recommendations(self, skill_gaps):
        """Generate learning recommendations for missing skills"""
        learning_map = {
            'python': ['Python for Everybody (Coursera)', 'Learn Python 3 (Codecademy)'],
            'machine_learning': ['Machine Learning Specialization (Coursera)', 'Fast.ai Practical Deep Learning'],
            'javascript': ['JavaScript Algorithms and Data Structures (freeCodeCamp)'],
            'react': ['React Official Tutorial', 'Full Stack Open'],
            'sql': ['SQL Bolt', 'Mode Analytics SQL Tutorial'],
            'deep_learning': ['Deep Learning Specialization (Coursera)'],
            'aws': ['AWS Cloud Practitioner', 'AWS Solutions Architect'],
            'docker': ['Docker Getting Started', 'Docker & Kubernetes: The Practical Guide'],
            'tensorflow': ['TensorFlow Developer Certificate', 'TensorFlow: Data and Deployment'],
            'html': ['HTML & CSS (freeCodeCamp)', 'Web Development Bootcamp'],
            'css': ['Advanced CSS and Sass', 'CSS Complete Guide'],
            'java': ['Java Programming (Coursera)', 'Java Masterclass'],
            'kotlin': ['Kotlin for Java Developers', 'Android Kotlin Development'],
            'swift': ['iOS Development with Swift', 'SwiftUI Masterclass'],
            'react_native': ['React Native - The Practical Guide'],
            'azure': ['Microsoft Azure Fundamentals', 'Azure Administrator'],
            'product_management': ['Product Management Certification', 'Digital Product Management'],
            'agile': ['Agile Methodology Certification', 'Scrum Master Training'],
            'leadership': ['Leadership and Management', 'Strategic Leadership']
        }
        
        recommendations = []
        for skill in skill_gaps:
            if skill in learning_map:
                recommendations.extend(learning_map[skill])
        
        return list(set(recommendations))[:5]

recommender = CareerRecommender()
recommender.load_data()
recommender.prepare_career_vectors()
print("🚀 Career Recommender AI is ready!")