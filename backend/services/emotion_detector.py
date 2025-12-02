import cv2
import numpy as np
import base64

# Try to import DeepFace, fallback to mock if not available
try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    print("Warning: DeepFace not installed. Emotion detection will use mock data.")

def detect_emotion(frame_data):
    try:
        # Decode base64 image
        if ',' in frame_data:
            encoded_data = frame_data.split(',')[1]
        else:
            encoded_data = frame_data
            
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return None

        if not DEEPFACE_AVAILABLE:
            # Return mock emotion data for testing
            import random
            emotions = ['happy', 'sad', 'angry', 'surprise', 'fear', 'neutral']
            dominant = random.choice(emotions)
            return {
                'dominant_emotion': dominant,
                'emotion_scores': {e: random.random() * 100 for e in emotions}
            }

        # Analyze emotion with DeepFace
        result = DeepFace.analyze(img, actions=['emotion'], enforce_detection=False)
        
        if isinstance(result, list):
            result = result[0]
            
        return {
            'dominant_emotion': result['dominant_emotion'],
            'emotion_scores': result['emotion']
        }
    except Exception as e:
        print(f"Error in emotion detection: {e}")
        return None
