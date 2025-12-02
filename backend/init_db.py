from app import app
from extensions import db
from models import User, Room, Participant, EmotionLog, MeetingAnalytics

with app.app_context():
    print("Creating database tables...")
    db.create_all()
    print("Tables created successfully!")
