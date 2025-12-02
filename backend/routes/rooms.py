from flask import Blueprint, request, jsonify
from extensions import db
from models import Room, User
import uuid
from datetime import datetime, timedelta
import jwt
from config import Config
from functools import wraps

bp = Blueprint('rooms', __name__, url_prefix='/api/rooms')

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]
            
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
            
        try:
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
            current_user = User.query.get(data['user_id'])
        except:
            return jsonify({'message': 'Token is invalid'}), 401
            
        return f(current_user, *args, **kwargs)
    return decorated

@bp.route('/create', methods=['POST'])
@token_required
def create_room(current_user):
    room_code = str(uuid.uuid4())[:8]
    room = Room(
        room_code=room_code,
        host_id=current_user.id,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
    
    db.session.add(room)
    db.session.commit()
    
    return jsonify(room.to_dict()), 201

@bp.route('/join', methods=['POST'])
def join_room():
    data = request.get_json()
    room_code = data.get('room_code')
    
    room = Room.query.filter_by(room_code=room_code, is_active=True).first()
    
    if not room:
        return jsonify({'error': 'Room not found or inactive'}), 404
        
    return jsonify(room.to_dict())
