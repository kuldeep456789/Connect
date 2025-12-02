from flask import Flask
from flask_cors import CORS
from config import Config
from extensions import db, socketio

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app, resources={r"/*": {"origins": "*"}})
db.init_app(app)
socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')

# Import models first (after db is created)
with app.app_context():
    from models import User, Room, Participant, EmotionLog, MeetingAnalytics

# Import routes
from routes import auth, rooms
app.register_blueprint(auth.bp)
app.register_blueprint(rooms.bp)

# Import services (WebSocket handlers) last
import services.websocket_handler

@app.route('/')
def index():
    return "Video Conferencing AI Backend Running"

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
