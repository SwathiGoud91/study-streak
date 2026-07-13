import os
import json
import random
from datetime import datetime, date, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'studystreak-secret-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///studystreak.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ===================== MODELS =====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    streak = db.Column(db.Integer, default=0)
    badge = db.Column(db.String(50), default='Beginner')
    daily_goal = db.Column(db.Integer, default=60)
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    last_study_date = db.Column(db.Date, nullable=True)
    today_quote_index = db.Column(db.Integer, default=0)
    today_quote_day = db.Column(db.Date, nullable=True)
    today_quiz_index = db.Column(db.Integer, default=0)
    today_quiz_day = db.Column(db.Date, nullable=True)
    last_quiz_day = db.Column(db.Date, nullable=True)
    sessions = db.relationship('StudySession', backref='user', lazy=True)
    used_quotes = db.relationship('UsedQuote', backref='user', lazy=True)
    used_quizzes = db.relationship('UsedQuiz', backref='user', lazy=True)
    notes = db.relationship('Note', backref='user', lazy=True)
    achievements = db.relationship('Achievement', backref='user', lazy=True)

class StudySession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, default=date.today)

class UsedQuote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quote_index = db.Column(db.Integer, nullable=False)

class UsedQuiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_index = db.Column(db.Integer, nullable=False)

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)

# ===================== DATA =====================

QUOTES = [
    {"text": "The secret of getting ahead is getting started.", "author": "Mark Twain"},
    {"text": "It does not matter how slowly you go as long as you do not stop.", "author": "Confucius"},
    {"text": "Success is the sum of small efforts, repeated day in and day out.", "author": "Robert Collier"},
    {"text": "Believe you can and you're halfway there.", "author": "Theodore Roosevelt"},
    {"text": "Education is the most powerful weapon which you can use to change the world.", "author": "Nelson Mandela"},
    {"text": "The more that you read, the more things you will know.", "author": "Dr. Seuss"},
    {"text": "An investment in knowledge pays the best interest.", "author": "Benjamin Franklin"},
    {"text": "Live as if you were to die tomorrow. Learn as if you were to live forever.", "author": "Mahatma Gandhi"},
    {"text": "The beautiful thing about learning is that no one can take it away from you.", "author": "B.B. King"},
    {"text": "Develop a passion for learning. If you do, you will never cease to grow.", "author": "Anthony J. D'Angelo"},
    {"text": "The capacity to learn is a gift; the ability is a skill; the willingness is a choice.", "author": "Brian Herbert"},
    {"text": "You don't have to be great to start, but you have to start to be great.", "author": "Zig Ziglar"},
    {"text": "The expert in anything was once a beginner.", "author": "Helen Hayes"},
    {"text": "Push yourself, because no one else is going to do it for you.", "author": "Unknown"},
    {"text": "Great things never came from comfort zones.", "author": "Unknown"},
    {"text": "Dream it. Wish it. Do it.", "author": "Unknown"},
    {"text": "Success doesn't just find you. You have to go out and get it.", "author": "Unknown"},
    {"text": "The harder you work for something, the greater you'll feel when you achieve it.", "author": "Unknown"},
    {"text": "Don't stop when you're tired. Stop when you're done.", "author": "Unknown"},
    {"text": "Study while others are sleeping; work while others are loafing.", "author": "William A. Ward"},
]

QUIZZES = [
    {"question": "What is 7 × 8?", "options": ["54", "56", "58", "64"], "answer": "56"},
    {"question": "Which planet is closest to the Sun?", "options": ["Venus", "Earth", "Mercury", "Mars"], "answer": "Mercury"},
    {"question": "What is the capital of France?", "options": ["London", "Berlin", "Paris", "Madrid"], "answer": "Paris"},
    {"question": "Who wrote 'Romeo and Juliet'?", "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"], "answer": "William Shakespeare"},
    {"question": "What is H2O commonly known as?", "options": ["Salt", "Sugar", "Water", "Oxygen"], "answer": "Water"},
    {"question": "What is the largest continent?", "options": ["Africa", "Europe", "North America", "Asia"], "answer": "Asia"},
    {"question": "How many sides does a hexagon have?", "options": ["5", "6", "7", "8"], "answer": "6"},
    {"question": "What gas do plants absorb during photosynthesis?", "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"], "answer": "Carbon Dioxide"},
    {"question": "What is the square root of 144?", "options": ["11", "12", "13", "14"], "answer": "12"},
    {"question": "Which element has the chemical symbol 'Au'?", "options": ["Silver", "Copper", "Gold", "Aluminum"], "answer": "Gold"},
    {"question": "Approximately what is the speed of light?", "options": ["299,792 km/s", "199,792 km/s", "399,792 km/s", "500,000 km/s"], "answer": "299,792 km/s"},
    {"question": "Who painted the Mona Lisa?", "options": ["Van Gogh", "Picasso", "Leonardo da Vinci", "Michelangelo"], "answer": "Leonardo da Vinci"},
    {"question": "What is the chemical symbol for sodium?", "options": ["So", "Sd", "Na", "S"], "answer": "Na"},
    {"question": "What is the largest ocean on Earth?", "options": ["Atlantic", "Indian", "Arctic", "Pacific"], "answer": "Pacific"},
    {"question": "How many bones are in the adult human body?", "options": ["196", "206", "216", "226"], "answer": "206"},
]

# ===================== HELPERS =====================

def get_current_user():
    if 'user_id' not in session:
        return None
    return User.query.get(session['user_id'])

def update_streak(user):
    today = date.today()
    if user.last_study_date is None:
        user.streak = 1
        user.last_study_date = today
    elif user.last_study_date == today:
        pass
    elif user.last_study_date == today - timedelta(days=1):
        user.streak += 1
        user.last_study_date = today
    else:
        user.streak = 1
        user.last_study_date = today

def update_badge(user):
    if user.streak >= 100:
        user.badge = 'Master Learner'
    elif user.streak >= 30:
        user.badge = 'Pro Learner'
    elif user.streak >= 7:
        user.badge = 'Consistent Learner'
    else:
        user.badge = 'Beginner'

def update_level(user):
    user.level = (user.xp // 100) + 1

def get_daily_quote(user):
    today = date.today()
    if user.today_quote_day == today:
        return QUOTES[user.today_quote_index % len(QUOTES)]

    used_indices = [uq.quote_index for uq in user.used_quotes]

    if len(used_indices) >= len(QUOTES):
        UsedQuote.query.filter_by(user_id=user.id).delete()
        used_indices = []

    available = [i for i in range(len(QUOTES)) if i not in used_indices]
    random.seed(user.id + today.toordinal())
    idx = random.choice(available)

    used_quote = UsedQuote(user_id=user.id, quote_index=idx)
    db.session.add(used_quote)

    user.today_quote_index = idx
    user.today_quote_day = today
    db.session.commit()

    return QUOTES[idx]

def get_daily_quiz(user):
    today = date.today()
    if user.today_quiz_day == today:
        return QUIZZES[user.today_quiz_index % len(QUIZZES)], user.today_quiz_index

    used_indices = [uq.quiz_index for uq in user.used_quizzes]

    if len(used_indices) >= len(QUIZZES):
        UsedQuiz.query.filter_by(user_id=user.id).delete()
        used_indices = []

    available = [i for i in range(len(QUIZZES)) if i not in used_indices]
    random.seed(user.id * 31 + today.toordinal())
    idx = random.choice(available)

    used_quiz = UsedQuiz(user_id=user.id, quiz_index=idx)
    db.session.add(used_quiz)

    user.today_quiz_index = idx
    user.today_quiz_day = today
    db.session.commit()

    return QUIZZES[idx], idx

def check_achievements(user):
    existing = {a.name for a in user.achievements}
    new_achievements = []

    sessions_count = StudySession.query.filter_by(user_id=user.id).count()

    if 'First Study Session' not in existing and sessions_count >= 1:
        db.session.add(Achievement(user_id=user.id, name='First Study Session',
            description='Completed your very first study session!'))
        new_achievements.append('First Study Session')

    if '7 Day Streak' not in existing and user.streak >= 7:
        db.session.add(Achievement(user_id=user.id, name='7 Day Streak',
            description='Maintained a 7-day study streak!'))
        new_achievements.append('7 Day Streak')

    if '100 XP' not in existing and user.xp >= 100:
        db.session.add(Achievement(user_id=user.id, name='100 XP',
            description='Earned 100 total XP!'))
        new_achievements.append('100 XP')

    if 'Study Warrior' not in existing and sessions_count >= 10:
        db.session.add(Achievement(user_id=user.id, name='Study Warrior',
            description='Completed 10 study sessions!'))
        new_achievements.append('Study Warrior')

    if new_achievements:
        db.session.commit()

    return new_achievements

def badge_icon(badge):
    icons = {
        'Beginner': '🌱',
        'Consistent Learner': '📚',
        'Pro Learner': '⭐',
        'Master Learner': '🏆',
    }
    return icons.get(badge, '🌱')

app.jinja_env.globals['badge_icon'] = badge_icon

# ===================== ROUTES =====================

@app.route('/')
def home():
    user = get_current_user()
    return render_template('home.html', user=user)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if get_current_user():
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register.html')
        user = User(name=name, email=email, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash(f'Welcome, {name}! Your journey begins now.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if get_current_user():
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password):
            flash('Invalid email or password.', 'error')
            return render_template('login.html')
        session['user_id'] = user.id
        flash(f'Welcome back, {user.name}!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))

    quote = get_daily_quote(user)
    sessions = StudySession.query.filter_by(user_id=user.id).order_by(StudySession.date.desc()).limit(10).all()

    today_sessions = StudySession.query.filter_by(user_id=user.id, date=date.today()).all()
    today_minutes = sum(s.duration for s in today_sessions)

    all_sessions = StudySession.query.filter_by(user_id=user.id).all()
    total_minutes = sum(s.duration for s in all_sessions)

    subject_data = {}
    for s in all_sessions:
        subject_data[s.subject] = subject_data.get(s.subject, 0) + s.duration

    achievements = Achievement.query.filter_by(user_id=user.id).all()
    goal_progress = min(100, int((today_minutes / user.daily_goal * 100)) if user.daily_goal > 0 else 0)
    xp_in_level = user.xp % 100
    total_sessions = len(all_sessions)

    return render_template('dashboard.html',
        user=user, quote=quote, sessions=sessions,
        today_minutes=today_minutes, total_minutes=total_minutes,
        subject_labels=json.dumps(list(subject_data.keys())),
        subject_values=json.dumps(list(subject_data.values())),
        achievements=achievements, goal_progress=goal_progress,
        xp_in_level=xp_in_level, total_sessions=total_sessions,
    )

@app.route('/study', methods=['GET', 'POST'])
def study():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    if request.method == 'POST':
        subject = request.form.get('subject', '').strip()
        duration = request.form.get('duration', '').strip()
        if not subject or not duration:
            flash('Please fill in all fields.', 'error')
            return render_template('study.html', user=user)
        try:
            duration = int(duration)
            if duration <= 0:
                raise ValueError()
        except ValueError:
            flash('Please enter a valid duration in minutes.', 'error')
            return render_template('study.html', user=user)
        study_session = StudySession(user_id=user.id, subject=subject, duration=duration)
        db.session.add(study_session)
        update_streak(user)
        user.xp += 10
        update_level(user)
        update_badge(user)
        db.session.commit()
        new_achievements = check_achievements(user)
        if new_achievements:
            flash(f'Achievement unlocked: {", ".join(new_achievements)}!', 'success')
        flash(f'Session logged! +10 XP. Streak: {user.streak} day{"s" if user.streak != 1 else ""} on fire!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('study.html', user=user)

@app.route('/leaderboard')
def leaderboard():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    users = User.query.order_by(User.xp.desc()).all()
    leaderboard_data = []
    for rank, u in enumerate(users, 1):
        total_sessions = StudySession.query.filter_by(user_id=u.id).count()
        leaderboard_data.append({
            'rank': rank, 'name': u.name, 'xp': u.xp,
            'level': u.level, 'streak': u.streak, 'badge': u.badge,
            'sessions': total_sessions, 'is_current': u.id == user.id
        })
    return render_template('leaderboard.html', user=user, leaderboard=leaderboard_data)

@app.route('/daily-quiz', methods=['GET', 'POST'])
def daily_quiz():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    today = date.today()
    already_taken = user.last_quiz_day == today
    quiz, quiz_idx = get_daily_quiz(user)
    result = None
    if request.method == 'POST' and not already_taken:
        answer = request.form.get('answer', '')
        correct = answer == quiz['answer']
        if correct:
            user.xp += 20
            update_level(user)
            update_badge(user)
            existing = {a.name for a in user.achievements}
            if 'Quiz Master' not in existing:
                db.session.add(Achievement(user_id=user.id, name='Quiz Master',
                    description='Answered a daily quiz correctly!'))
        user.last_quiz_day = today
        db.session.commit()
        check_achievements(user)
        result = {'correct': correct, 'selected': answer, 'correct_answer': quiz['answer']}
        already_taken = True
    return render_template('daily_quiz.html', user=user, quiz=quiz,
        already_taken=already_taken, result=result)

@app.route('/set-goal', methods=['GET', 'POST'])
def set_goal():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    if request.method == 'POST':
        goal = request.form.get('goal', '').strip()
        try:
            goal = int(goal)
            if goal <= 0:
                raise ValueError()
        except ValueError:
            flash('Please enter a valid goal (positive number).', 'error')
            return render_template('set_goal.html', user=user)
        user.daily_goal = goal
        db.session.commit()
        flash(f'Daily goal set to {goal} minutes!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('set_goal.html', user=user)

@app.route('/timer')
def timer():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    return render_template('timer.html', user=user)

@app.route('/profile')
def profile():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    all_sessions = StudySession.query.filter_by(user_id=user.id).all()
    total_minutes = sum(s.duration for s in all_sessions)
    achievements = Achievement.query.filter_by(user_id=user.id).all()
    return render_template('profile.html', user=user,
        total_minutes=total_minutes, total_sessions=len(all_sessions),
        achievements=achievements)

@app.route('/notes', methods=['GET', 'POST'])
def notes():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            title = request.form.get('title', '').strip()
            content = request.form.get('content', '').strip()
            if not title or not content:
                flash('Please fill in title and content.', 'error')
            else:
                db.session.add(Note(user_id=user.id, title=title, content=content))
                db.session.commit()
                flash('Note saved!', 'success')
        elif action == 'delete':
            note_id = request.form.get('note_id')
            note = Note.query.filter_by(id=note_id, user_id=user.id).first()
            if note:
                db.session.delete(note)
                db.session.commit()
                flash('Note deleted.', 'info')
        return redirect(url_for('notes'))
    user_notes = Note.query.filter_by(user_id=user.id).order_by(Note.created_at.desc()).all()
    return render_template('notes.html', user=user, notes=user_notes)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
