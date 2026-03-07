from app import app, db
from models import Subject

def seed_data():
    with app.app_context():
        db.create_all()
        if Subject.query.first():
            print("Database already seeded!")
            return
        
        subjects = [
            Subject(title="Data Structures", category="Core CSE", rating=4.8, difficulty="Intermediate", professor_verified=True),
            Subject(title="Algorithms", category="Core CSE", rating=4.9, difficulty="Advanced", professor_verified=True),
            Subject(title="Machine Learning", category="AI", rating=4.7, difficulty="Advanced", professor_verified=False),
            Subject(title="Intro to Python", category="Beginner", rating=4.9, difficulty="Beginner", professor_verified=True),
            Subject(title="Web Development", category="Trending", rating=4.8, difficulty="Intermediate", professor_verified=False),
            Subject(title="Operating Systems", category="Core CSE", rating=4.5, difficulty="Advanced", professor_verified=True),
            Subject(title="Database Management", category="Core CSE", rating=4.6, difficulty="Intermediate", professor_verified=True),
            Subject(title="Deep Learning", category="AI", rating=4.7, difficulty="Advanced", professor_verified=True),
            Subject(title="Computer Networks", category="Core CSE", rating=4.5, difficulty="Intermediate", professor_verified=False),
            Subject(title="Cybersecurity Basics", category="Trending", rating=4.7, difficulty="Beginner", professor_verified=True),
        ]
        db.session.bulk_save_objects(subjects)
        db.session.commit()
        print("Database seeded with subjects!")

if __name__ == '__main__':
    seed_data()
