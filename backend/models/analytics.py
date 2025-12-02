from extensions import db
from datetime import datetime

class EmotionLog(db.Model):
    __tablename__ = 'emotion_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey('participants.id'), nullable=False)
    emotion = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'participant_id': self.participant_id,
            'emotion': self.emotion,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat()
        }

class MeetingAnalytics(db.Model):
    __tablename__ = 'meeting_analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    avg_sentiment = db.Column(db.Float, nullable=True)
    engagement_score = db.Column(db.Float, nullable=True)
    total_participants = db.Column(db.Integer, default=0)
    duration_minutes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'room_id': self.room_id,
            'avg_sentiment': self.avg_sentiment,
            'engagement_score': self.engagement_score,
            'total_participants': self.total_participants,
            'duration_minutes': self.duration_minutes
        }
