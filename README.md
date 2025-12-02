# AI-Powered Video Conferencing Platform

A secure video conferencing application with real-time AI emotion detection, built with Flask, React, WebRTC, and Neon PostgreSQL.

## Features

- **Video Conferencing**: WebRTC-based peer-to-peer video calls
- **Authentication**: JWT-based user authentication
- **Room Management**: Create and join rooms with unique codes
- **Real-time Chat**: Socket.IO powered messaging
- **AI Emotion Detection**: Real-time facial emotion detection using DeepFace
- **Emotion Analytics**: Live emotion tracking for all participants

## Tech Stack

### Backend
- Flask
- Flask-SocketIO
- SQLAlchemy
- Neon PostgreSQL
- OpenCV & DeepFace (Emotion Detection)
- JWT Authentication

### Frontend
- React + Vite
- TailwindCSS
- Socket.IO Client
- WebRTC
- Lucide React Icons

## Setup Instructions

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Environment variables are already configured in `.env`

4. Initialize database:
```bash
python init_db.py
```

5. Run the backend server:
```bash
python app.py
```

Backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

Frontend will run on `http://localhost:5173`

## Usage

1. Open `http://localhost:5173` in your browser
2. Register a new account
3. Login with your credentials
4. Create a new meeting or join an existing one with a room code
5. Allow camera and microphone permissions
6. Start video conferencing with real-time emotion detection!

## Project Structure

```
videoconf/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration
│   ├── models/                # Database models
│   ├── routes/                # API routes
│   ├── services/              # Business logic (WebSocket, Emotion Detection)
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/             # React pages
│   │   ├── context/           # React context providers
│   │   └── App.jsx            # Main app component
│   └── package.json           # Node dependencies
└── database/
    └── schema (managed by SQLAlchemy)
```

## Notes

- Emotion detection requires `opencv-python-headless` and `deepface` which may take time to install
- For production, configure proper STUN/TURN servers for WebRTC
- Database connection string is configured for Neon PostgreSQL
- The application uses mesh network topology for WebRTC (suitable for small meetings)

## Future Enhancements

- SFU architecture for multi-participant support
- Screen sharing
- Meeting recordings
- Advanced emotion analytics dashboard
- Mobile responsiveness improvements
