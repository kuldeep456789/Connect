from extensions import db
from datetime import datetime

class Room(db.Model):
    __tablename__ = 'rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    room_code = db.Column(db.String(20), unique=True, nullable=False)
    host_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    participants = db.relationship('Participant', backref='room', lazy=True)
    analytics = db.relationship('MeetingAnalytics', backref='room', uselist=False, lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'room_code': self.room_code,
            'host_id': self.host_id,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }

class Participant(db.Model):
    __tablename__ = 'participants'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # Nullable for guest users if allowed
    guest_name = db.Column(db.String(100), nullable=True) # For guest users
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    left_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    emotion_logs = db.relationship('EmotionLog', backref='participant', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'room_id': self.room_id,
            'user_id': self.user_id,
            'guest_name': self.guest_name,
            'joined_at': self.joined_at.isoformat(),
            'left_at': self.left_at.isoformat() if self.left_at else None
        }
