import { useState } from 'react';
import axios from 'axios';

const API = import.meta.env.VITE_API_URL || '';

export default function Login({ onLogin }) {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            const res = await axios.post(
                `${API}/api/auth/login`,
                { username: username.trim(), password },
                { timeout: 15000 }
            );

            if (!res.data?.success) {
                throw new Error(res.data?.detail || res.data?.message || 'Login failed');
            }

            const user = res.data.user;
            localStorage.setItem('epaper_user', JSON.stringify(user));
            onLogin(user);
        } catch (err) {
            const msg =
                err.response?.data?.detail ||
                err.response?.data?.message ||
                err.message ||
                'Login failed';
            setError(msg);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-page">
            <div className="login-card">
                <div className="login-header">
                    <img src="/logo.png" alt="Logo" className="login-logo" />
                    <h2>E-Paper Login</h2>
                    <p>Sign in to continue</p>
                </div>

                <form onSubmit={handleSubmit} className="login-form">
                    <label>Username</label>
                    <input
                        type="text"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        placeholder="Enter username"
                        autoComplete="username"
                        required
                    />

                    <label>Password</label>
                    <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        placeholder="Enter password"
                        autoComplete="current-password"
                        required
                    />

                    {error && <div className="login-error">{error}</div>}

                    <button type="submit" className="btn primary login-btn" disabled={loading}>
                        {loading ? 'Signing in…' : 'Login'}
                    </button>
                </form>
            </div>
        </div>
    );
}