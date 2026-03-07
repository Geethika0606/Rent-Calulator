from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from flask_bcrypt import Bcrypt
from models import db, User, Subject, Note
import os
import base64
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'my_super_secret_key_notesflix')

# Fallback to sqlite if DATABASE_URL is not set
database_url = os.getenv('DATABASE_URL')
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
    
app.config['SQLALCHEMY_DATABASE_URI'] = database_url or 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Auth Routes ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        student_id = request.form.get('student_id')
        password = request.form.get('password')
        
        if User.query.filter_by(email=email).first() or User.query.filter_by(student_id=student_id).first():
            flash('Email or Student ID already exists.', 'danger')
            return redirect(url_for('signup'))
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(name=name, email=email, student_id=student_id, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            # flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Main Routes ---
@app.route('/')
@login_required
def home():
    subjects = Subject.query.all()
    
    trending = [s for s in subjects if s.category == 'Trending']
    core_cse = [s for s in subjects if s.category == 'Core CSE']
    ai_tech = [s for s in subjects if s.category == 'AI']
    beginner = [s for s in subjects if s.category == 'Beginner']
    
    return render_template('home.html', trending=trending, core_cse=core_cse, ai_tech=ai_tech, beginner=beginner)

# --- Subjects & Notes Routes ---
@app.route('/subjects')
@login_required
def subjects():
    query = request.args.get('q', '')
    if query:
        subjects_list = Subject.query.filter(Subject.title.ilike(f'%{query}%')).all()
    else:
        subjects_list = Subject.query.all()
    return render_template('subjects.html', subjects=subjects_list, query=query)

@app.route('/my-list')
@login_required
def my_list():
    return render_template('my_list.html', subjects=current_user.saved_subjects)

@app.route('/api/add-to-list/<int:subject_id>', methods=['POST'])
@login_required
def add_to_list(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject not in current_user.saved_subjects:
        current_user.saved_subjects.append(subject)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Added to My List'})
    return jsonify({'status': 'info', 'message': 'Already in My List'})

@app.route('/subject/<int:subject_id>')
@login_required
def subject_detail(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    notes = Note.query.filter_by(user_id=current_user.id, subject_id=subject.id).order_by(Note.created_at.desc()).all()
    return render_template('notes.html', subject=subject, notes=notes)

@app.route('/subject/<int:subject_id>/add-note', methods=['POST'])
@login_required
def add_note(subject_id):
    content = request.form.get('content')
    image = request.files.get('image')
    image_data = None
    
    if image and image.filename != '':
        encoded = base64.b64encode(image.read()).decode('utf-8')
        mime_type = image.content_type
        image_data = f"data:{mime_type};base64,{encoded}"
        
    if content or image_data:
        note = Note(user_id=current_user.id, subject_id=subject_id, content=content or '', image_data=image_data)
        db.session.add(note)
        db.session.commit()
        flash('Note added successfully.', 'success')
    return redirect(url_for('subject_detail', subject_id=subject_id))

@app.route('/note/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id == current_user.id:
        subject_id = note.subject_id
        db.session.delete(note)
        db.session.commit()
        flash('Note deleted.', 'success')
        return redirect(url_for('subject_detail', subject_id=subject_id))
    return redirect(url_for('home'))

@app.route('/note/<int:note_id>/edit', methods=['POST'])
@login_required
def edit_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id == current_user.id:
        content = request.form.get('content')
        image = request.files.get('image')
        
        if content is not None:
            note.content = content
            
        if image and image.filename != '':
            encoded = base64.b64encode(image.read()).decode('utf-8')
            mime_type = image.content_type
            note.image_data = f"data:{mime_type};base64,{encoded}"
            
        db.session.commit()
        flash('Note updated successfully.', 'success')
        return redirect(url_for('subject_detail', subject_id=note.subject_id))
    return redirect(url_for('home'))

@app.route('/api/summary', methods=['POST'])
@login_required
def ai_summary():
    data = request.get_json()
    notes_content = data.get('notes', '')
    content_mode = data.get('mode', 'deep') # relax | deep | exam
    
    if not notes_content:
        return jsonify({'summary': 'No notes provided to summarize.'})
        
    sentences = [s.strip() for s in notes_content.split('.') if len(s.strip()) > 5]
    if not sentences:
        return jsonify({'summary': 'Notes are too short to summarize.'})
    
    # Mock AI Generation based on modes
    if content_mode == 'relax':
        summary = "<strong>Relax Mode (Key Concepts Only):</strong><br><br>"
        for s in sentences[:2]:
            summary += f"💡 {s}<br>"
            
    elif content_mode == 'exam':
        summary = "<strong>Exam Mode (High Yield Facts):</strong><br><ul>"
        for i, s in enumerate(sentences[:5]):
            summary += f"<li>⚠️ {s}</li>"
        summary += "</ul>"
        
    else: # deep learning
        summary = "<strong>Deep Learning (Detailed Explanation):</strong><br><br>"
        summary += f"{notes_content}<br><br>"
        summary += "<em>📚 Additional Context:</em> This topic is fundamental to understanding the broader scope of Computer Science. The concepts mentioned (such as " + sentences[0][:20] + "...) play a critical role in system architecture."

    return jsonify({'summary': summary})

if __name__ == '__main__':
    app.run(debug=True)
