import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Video, Plus, LogOut } from 'lucide-react';

const Home = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const [roomCode, setRoomCode] = useState('');
    const [error, setError] = useState('');

    const createRoom = async () => {
        try {
            const token = localStorage.getItem('token');
            const response = await fetch('/api/rooms/create', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();
            if (!response.ok) throw new Error(data.message || 'Failed to create room');

            navigate(`/room/${data.room_code}`);
        } catch (err) {
            setError(err.message);
        }
    };

    const joinRoom = (e) => {
        e.preventDefault();
        if (roomCode.trim()) {
            navigate(`/room/${roomCode}`);
        }
    };

    return (
        <div className="min-h-screen bg-gray-900 text-white p-8">
            <header className="flex justify-between items-center mb-12">
                <div className="flex items-center gap-2">
                    <Video className="w-8 h-8 text-blue-500" />
                    <h1 className="text-2xl font-bold">AI VideoConf</h1>
                </div>
                <div className="flex items-center gap-4">
                    <span>Welcome, {user?.name}</span>
                    <button
                        onClick={logout}
                        className="p-2 hover:bg-gray-800 rounded-full transition"
                        title="Logout"
                    >
                        <LogOut className="w-5 h-5" />
                    </button>
                </div>
            </header>

            <main className="max-w-4xl mx-auto grid md:grid-cols-2 gap-8">
                <div className="bg-gray-800 p-8 rounded-xl shadow-lg flex flex-col items-center justify-center text-center hover:bg-gray-750 transition cursor-pointer"
                    onClick={createRoom}>
                    <div className="bg-blue-600 p-4 rounded-full mb-4">
                        <Plus className="w-8 h-8" />
                    </div>
                    <h2 className="text-xl font-bold mb-2">New Meeting</h2>
                    <p className="text-gray-400">Create a new room and invite others</p>
                </div>

                <div className="bg-gray-800 p-8 rounded-xl shadow-lg">
                    <h2 className="text-xl font-bold mb-6">Join Meeting</h2>
                    <form onSubmit={joinRoom}>
                        <div className="mb-4">
                            <input
                                type="text"
                                placeholder="Enter room code"
                                className="w-full p-3 rounded bg-gray-700 border border-gray-600 focus:outline-none focus:border-blue-500"
                                value={roomCode}
                                onChange={(e) => setRoomCode(e.target.value)}
                            />
                        </div>
                        <button
                            type="submit"
                            className="w-full bg-gray-700 hover:bg-gray-600 text-white font-bold py-3 px-4 rounded transition duration-200 disabled:opacity-50"
                            disabled={!roomCode.trim()}
                        >
                            Join
                        </button>
                    </form>
                    {error && <p className="mt-4 text-red-500 text-sm">{error}</p>}
                </div>
            </main>
        </div>
    );
};

export default Home;
