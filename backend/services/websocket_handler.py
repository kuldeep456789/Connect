from flask_socketio import emit, join_room, leave_room
from extensions import socketio, db
from models import Room, Participant, User, EmotionLog
from flask import request
import datetime

@socketio.on('connect')
def on_connect():
    print('Client connected:', request.sid)

@socketio.on('disconnect')
def on_disconnect():
    print('Client disconnected:', request.sid)
    # Handle participant leaving logic here if needed

@socketio.on('join-room')
def on_join_room(data):
    room_code = data.get('roomId') # Frontend sends room code as roomId
    user_id = data.get('userId')
    
    room = Room.query.filter_by(room_code=room_code).first()
    if not room:
        emit('error', {'message': 'Room not found'})
        return

    join_room(room_code)
    print(f"User {user_id} joined room {room_code}")
    
    # Notify others
    emit('user-connected', {'userId': user_id, 'sid': request.sid}, room=room_code, include_self=False)

@socketio.on('offer')
def on_offer(data):
    # data should contain 'to' (target userId)
    # But for now we broadcast to room, filtering on client side?
    # Better: emit to specific room (which is user's socket id if we track it)
    # For MVP mesh, we broadcast to room, but include senderId so clients know who it is.
    emit('offer', {
        'offer': data.get('offer'),
        'senderId': data.get('userId'), # User ID of sender
        'senderSid': request.sid
    }, room=data['roomId'], include_self=False)

@socketio.on('answer')
def on_answer(data):
    emit('answer', {
        'answer': data.get('answer'),
        'senderId': data.get('userId'),
        'senderSid': request.sid
    }, room=data['roomId'], include_self=False)

@socketio.on('ice-candidate')
def on_ice_candidate(data):
    emit('ice-candidate', {
        'candidate': data.get('candidate'),
        'senderId': data.get('userId'),
        'senderSid': request.sid
    }, room=data['roomId'], include_self=False)

@socketio.on('send-message')
def on_send_message(data):
    room_code = data.get('roomId')
    message = data.get('message')
    user_name = data.get('userName')
    
    emit('receive-message', {
        'message': message,
        'userName': user_name,
        'timestamp': datetime.datetime.utcnow().isoformat()
    }, room=room_code)

@socketio.on('emotion-update')
def on_emotion_update(data):
    room_code = data.get('roomId')
    emotion = data.get('emotion')
    
    # Broadcast emotion update to room (for dashboard)
    emit('emotion-update', {
        'userId': data.get('userId'),
        'emotion': emotion
    }, room=room_code)

from services.emotion_detector import detect_emotion

@socketio.on('emotion-frame')
def on_emotion_frame(data):
    frame = data.get('frame')
    result = detect_emotion(frame)
    
    if result:
        emit('emotion-update', {
            'userId': data.get('userId'),
            'emotion': result['dominant_emotion'],
            'scores': result['emotion_scores']
        }, room=data['roomId'])
