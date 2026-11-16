// import { useState } from 'react';
// import axios from 'axios';
//
// const API = import.meta.env.VITE_API_URL || '';
//
// export default function Login({ onLogin }) {
//     const [username, setUsername] = useState('');
//     const [password, setPassword] = useState('');
//     const [loading, setLoading] = useState(false);
//     const [error, setError] = useState('');
//
//     const handleSubmit = async (e) => {
//         e.preventDefault();
//         setError('');
//         setLoading(true);
//
//         try {
//             const res = await axios.post(
//                 `${API}/api/auth/login`,
//                 { username: username.trim(), password },
//                 { timeout: 15000 }
//             );
//
//             if (!res.data?.success) {
//                 throw new Error(res.data?.detail || res.data?.message || 'Login failed');
//             }
//
//             const user = res.data.user;
//             localStorage.setItem('epaper_user', JSON.stringify(user));
//             onLogin(user);
//         } catch (err) {
//             const msg =
//                 err.response?.data?.detail ||
//                 err.response?.data?.message ||
//                 err.message ||
//                 'Login failed';
//             setError(msg);
//         } finally {
//             setLoading(false);
//         }
//     };
//
//     return (
//         <div className="login-page">
//             <div className="login-card">
//                 <div className="login-header">
//                     <img src="/logo.png" alt="Logo" className="login-logo" />
//                     <h2>E-Paper Login</h2>
//                     <p>Sign in to continue</p>
//                 </div>
//
//                 <form onSubmit={handleSubmit} className="login-form">
//                     <label>Username</label>
//                     <input
//                         type="text"
//                         value={username}
//                         onChange={(e) => setUsername(e.target.value)}
//                         placeholder="Enter username"
//                         autoComplete="username"
//                         required
//                     />
//
//                     <label>Password</label>
//                     <input
//                         type="password"
//                         value={password}
//                         onChange={(e) => setPassword(e.target.value)}
//                         placeholder="Enter password"
//                         autoComplete="current-password"
//                         required
//                     />
//
//                     {error && <div className="login-error">{error}</div>}
//
//                     <button type="submit" className="btn primary login-btn" disabled={loading}>
//                         {loading ? 'Signing in…' : 'Login'}
//                     </button>
//                 </form>
//             </div>
//         </div>
//     );
// }


import { useState } from 'react';
import axios from 'axios';

const API = import.meta.env.VITE_API_URL || '';

export default function Login({ onLogin }) {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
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
            setError(typeof msg === 'string' ? msg : 'Login failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-page">
            {/* Background layers */}
            <div className="login-bg">
                <div className="login-bg-gradient" />
                <div className="login-bg-orb login-bg-orb-1" />
                <div className="login-bg-orb login-bg-orb-2" />
                <div className="login-bg-orb login-bg-orb-3" />
                <div className="login-bg-grid" />
            </div>

            <div className="login-shell">
                <div className="login-card">
                    <div className="login-header">
                        <div className="login-logo-wrap">
                            <img src="/logo.png" alt="Logo" className="login-logo" />
                        </div>
                        <h1>The Paper Display</h1>
                        <p>Sign in to manage your e-paper tags</p>
                    </div>

                    <form onSubmit={handleSubmit} className="login-form" noValidate>
                        <div className="form-group">
                            <label htmlFor="username">Username</label>
                            <div className="input-wrap">
                <span className="input-icon" aria-hidden="true">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                    <path
                        d="M12 12a5 5 0 1 0-5-5 5 5 0 0 0 5 5Zm0 2c-4.42 0-8 2.24-8 5v1h16v-1c0-2.76-3.58-5-8-5Z"
                        fill="currentColor"
                    />
                  </svg>
                </span>
                                <input
                                    id="username"
                                    type="text"
                                    value={username}
                                    onChange={(e) => setUsername(e.target.value)}
                                    placeholder="Enter your username"
                                    autoComplete="username"
                                    autoFocus
                                    required
                                    disabled={loading}
                                />
                            </div>
                        </div>

                        <div className="form-group">
                            <label htmlFor="password">Password</label>
                            <div className="input-wrap">
                <span className="input-icon" aria-hidden="true">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
                    <path
                        d="M17 9h-1V7a4 4 0 0 0-8 0v2H7a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-8a2 2 0 0 0-2-2Zm-6 0V7a2 2 0 1 1 4 0v2h-4Z"
                        fill="currentColor"
                    />
                  </svg>
                </span>
                                <input
                                    id="password"
                                    type={showPassword ? 'text' : 'password'}
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    placeholder="Enter your password"
                                    autoComplete="current-password"
                                    required
                                    disabled={loading}
                                />
                                <button
                                    type="button"
                                    className="toggle-pass"
                                    onClick={() => setShowPassword((v) => !v)}
                                    tabIndex={-1}
                                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                                >
                                    {showPassword ? 'Hide' : 'Show'}
                                </button>
                            </div>
                        </div>

                        {error && (
                            <div className="login-error" role="alert">
                                <span className="login-error-dot" />
                                {error}
                            </div>
                        )}

                        <button type="submit" className="login-btn" disabled={loading}>
                            {loading ? (
                                <span className="login-btn-loading">
                  <span className="login-spinner" />
                  Signing in…
                </span>
                            ) : (
                                'Sign In'
                            )}
                        </button>
                    </form>

                    <div className="login-footer">
                        <div className="login-footer-line" />
                        <span>Secure access · E-Paper Manager</span>
                    </div>
                </div>

                <p className="login-caption">Manage tags · Send content · Track status</p>
            </div>
        </div>
    );
}