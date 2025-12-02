import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import io from 'socket.io-client';
import { Mic, MicOff, Video, VideoOff, PhoneOff, MessageSquare, Activity } from 'lucide-react';

const VideoRoom = () => {
    const { roomId } = useParams();
    const { user } = useAuth();
    const navigate = useNavigate();
    const [socket, setSocket] = useState(null);
    const [stream, setStream] = useState(null);
    const [peers, setPeers] = useState([]); // Array of { userId, stream }
    const [emotions, setEmotions] = useState({}); // { userId: emotion }

    const userVideo = useRef();
    const peersRef = useRef({}); // { userId: { peerConnection, stream } }
    const streamRef = useRef();

    const createPeerConnection = (userId, socket, stream) => {
        const peerConnection = new RTCPeerConnection({
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' }
            ]
        });

        peerConnection.onicecandidate = event => {
            if (event.candidate) {
                socket.emit('ice-candidate', {
                    candidate: event.candidate,
                    to: userId,
                    roomId
                });
            }
        };

        peerConnection.ontrack = event => {
            const remoteStream = event.streams[0];
            setPeers(prev => {
                if (prev.find(p => p.userId === userId)) return prev;
                return [...prev, { userId, stream: remoteStream }];
            });
        };

        stream.getTracks().forEach(track => peerConnection.addTrack(track, stream));

        return peerConnection;
    };

    useEffect(() => {
        const newSocket = io('/', {
            path: '/socket.io',
        });
        setSocket(newSocket);

        navigator.mediaDevices.getUserMedia({ video: true, audio: true })
            .then(currentStream => {
                setStream(currentStream);
                streamRef.current = currentStream;
                if (userVideo.current) {
                    userVideo.current.srcObject = currentStream;
                }

                newSocket.emit('join-room', { roomId, userId: user.id });

                newSocket.on('user-connected', async ({ userId }) => {
                    console.log('User connected:', userId);
                    const pc = createPeerConnection(userId, newSocket, currentStream);
                    peersRef.current[userId] = { peerConnection: pc };

                    const offer = await pc.createOffer();
                    await pc.setLocalDescription(offer);
                    newSocket.emit('offer', { offer, to: userId, roomId });
                });

                newSocket.on('offer', async (data) => {
                    const { offer, senderId } = data;
                    if (senderId === user.id) return;

                    console.log('Received offer from:', senderId);

                    const pc = createPeerConnection(senderId, newSocket, currentStream);
                    peersRef.current[senderId] = { peerConnection: pc };

                    await pc.setRemoteDescription(new RTCSessionDescription(offer));
                    const answer = await pc.createAnswer();
                    await pc.setLocalDescription(answer);

                    newSocket.emit('answer', {
                        answer,
                        to: senderId,
                        roomId,
                        userId: user.id
                    });
                });

                newSocket.on('answer', async (data) => {
                    const { answer, senderId } = data;
                    console.log('Received answer from:', senderId);

                    const peer = peersRef.current[senderId];
                    if (peer) {
                        await peer.peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
                    }
                });

                newSocket.on('ice-candidate', async (data) => {
                    const { candidate, senderId } = data;
                    const peer = peersRef.current[senderId];
                    if (peer) {
                        await peer.peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
                    }
                });

                newSocket.on('emotion-update', ({ userId, emotion }) => {
                    setEmotions(prev => ({ ...prev, [userId]: emotion }));
                });
            });

        // Emotion Detection Loop
        const interval = setInterval(() => {
            if (userVideo.current && newSocket) {
                const canvas = document.createElement('canvas');
                canvas.width = userVideo.current.videoWidth;
                canvas.height = userVideo.current.videoHeight;
                canvas.getContext('2d').drawImage(userVideo.current, 0, 0);
                const frame = canvas.toDataURL('image/jpeg', 0.5);
                newSocket.emit('emotion-frame', { roomId, userId: user.id, frame });
            }
        }, 3000); // Every 3 seconds

        return () => {
            clearInterval(interval);
            newSocket.disconnect();
            if (streamRef.current) {
                streamRef.current.getTracks().forEach(track => track.stop());
            }
        };
    }, [roomId, user.id]);

    return (
        <div className="min-h-screen bg-gray-900 text-white flex flex-col">
            <div className="flex-1 p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {/* Local Video */}
                <div className="relative bg-gray-800 rounded-lg overflow-hidden aspect-video">
                    <video ref={userVideo} muted autoPlay playsInline className="w-full h-full object-cover" />
                    <div className="absolute bottom-2 left-2 bg-black/50 px-2 py-1 rounded text-sm">
                        You ({user?.name})
                    </div>
                    {emotions[user.id] && (
                        <div className="absolute top-2 right-2 bg-blue-600/80 px-2 py-1 rounded text-sm font-bold">
                            {emotions[user.id]}
                        </div>
                    )}
                </div>

                {peers.map(peer => (
                    <RemoteVideo key={peer.userId} peer={peer} emotion={emotions[peer.userId]} />
                ))}

            </div>

            {/* Controls */}
            <div className="h-20 bg-gray-800 flex items-center justify-center gap-4 px-4">
                <button className="p-3 rounded-full bg-gray-700 hover:bg-gray-600">
                    <Mic className="w-6 h-6" />
                </button>
                <button className="p-3 rounded-full bg-gray-700 hover:bg-gray-600">
                    <Video className="w-6 h-6" />
                </button>
                <button
                    className="p-3 rounded-full bg-red-600 hover:bg-red-700"
                    onClick={() => navigate('/')}
                >
                    <PhoneOff className="w-6 h-6" />
                </button>
                <button className="p-3 rounded-full bg-gray-700 hover:bg-gray-600">
                    <MessageSquare className="w-6 h-6" />
                </button>
                <button className="p-3 rounded-full bg-gray-700 hover:bg-gray-600">
                    <Activity className="w-6 h-6" />
                </button>
            </div>
        </div>
    );
};

const RemoteVideo = ({ peer, emotion }) => {
    const videoRef = useRef();
    useEffect(() => {
        if (videoRef.current) videoRef.current.srcObject = peer.stream;
    }, [peer.stream]);
    return (
        <div className="relative bg-gray-800 rounded-lg overflow-hidden aspect-video">
            <video ref={videoRef} autoPlay playsInline className="w-full h-full object-cover" />
            <div className="absolute bottom-2 left-2 bg-black/50 px-2 py-1 rounded text-sm">
                User {peer.userId}
            </div>
            {emotion && (
                <div className="absolute top-2 right-2 bg-blue-600/80 px-2 py-1 rounded text-sm font-bold">
                    {emotion}
                </div>
            )}
        </div>
    );
};

export default VideoRoom;
