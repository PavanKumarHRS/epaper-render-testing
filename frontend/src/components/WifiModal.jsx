import { useEffect, useState } from 'react';
import './WifiModal.css';

export default function WifiModal({
  open,
  onClose,
  onSubmit,
  sending = false,
}) {
  const [ssid, setSsid] = useState('');
  const [password, setPassword] = useState('');
  const [showPass, setShowPass] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (open) {
      setSsid('');
      setPassword('');
      setShowPass(false);
      setError('');
    }
  }, [open]);

  useEffect(() => {
    if (!open) return;

    const handleKeyDown = (event) => {
      if (event.key === 'Escape' && !sending) {
        onClose();
      }
    };

    document.addEventListener('keydown', handleKeyDown);

    return () => {
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [open, sending, onClose]);

  if (!open) return null;

  const handleSubmit = () => {
    const cleanSsid = ssid.trim();

    if (!cleanSsid) {
      setError('WiFi network name is required.');
      return;
    }

    setError('');

    onSubmit({
      ssid: cleanSsid,
      password,
    });
  };

  const handleOverlayClick = (event) => {
    if (event.target === event.currentTarget && !sending) {
      onClose();
    }
  };

  return (
    <div
      className="wifi-modal-overlay"
      onMouseDown={handleOverlayClick}
    >
      <div
        className="wifi-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="wifi-modal-title"
      >
        {/* Header */}
        <div className="wifi-modal-header">
          <div className="wifi-title-section">
            <div className="wifi-icon">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M5 12.55a11 11 0 0 1 14.08 0" />
                <path d="M8.53 16.11a6 6 0 0 1 6.95 0" />
                <path d="M12 20h.01" />
                <path d="M1.42 9a16 16 0 0 1 21.16 0" />
              </svg>
            </div>

            <div>
              <h2 id="wifi-modal-title">Add WiFi</h2>
              <p>Connect your device to a wireless network</p>
            </div>
          </div>

          <button
            type="button"
            className="wifi-close"
            onClick={onClose}
            disabled={sending}
            aria-label="Close"
          >
            ×
          </button>
        </div>

        {/* Body */}
        <div className="wifi-modal-body">

          {/* SSID */}
          <div className="wifi-field">
            <label htmlFor="wifi-ssid">
              WiFi network
              <span className="required">*</span>
            </label>

            <div className="wifi-input-container">
              <span className="wifi-input-icon">
                <svg
                  width="19"
                  height="19"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M5 12.55a11 11 0 0 1 14.08 0" />
                  <path d="M8.53 16.11a6 6 0 0 1 6.95 0" />
                  <path d="M12 20h.01" />
                  <path d="M1.42 9a16 16 0 0 1 21.16 0" />
                </svg>
              </span>

              <input
                id="wifi-ssid"
                type="text"
                value={ssid}
                onChange={(event) => {
                  setSsid(event.target.value);

                  if (error) {
                    setError('');
                  }
                }}
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    handleSubmit();
                  }
                }}
                placeholder="Enter WiFi name"
                autoFocus
                autoComplete="off"
                disabled={sending}
              />
            </div>
          </div>

          {/* Password */}
          <div className="wifi-field">
            <label htmlFor="wifi-password">
              Password
            </label>

            <div className="wifi-input-container">
              <span className="wifi-input-icon">
                <svg
                  width="19"
                  height="19"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <rect
                    x="3"
                    y="11"
                    width="18"
                    height="10"
                    rx="2"
                  />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
              </span>

              <input
                id="wifi-password"
                type={showPass ? 'text' : 'password'}
                value={password}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    handleSubmit();
                  }
                }}
                placeholder="Enter WiFi password"
                autoComplete="off"
                disabled={sending}
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() =>
                  setShowPass((value) => !value)
                }
                disabled={sending}
                aria-label={
                  showPass
                    ? 'Hide password'
                    : 'Show password'
                }
              >
                {showPass ? 'Hide' : 'Show'}
              </button>
            </div>

            <span className="wifi-help">
              Enter the password for this WiFi network.
            </span>
          </div>

          {/* Error */}
          {error && (
            <div className="wifi-error">
              <span>!</span>
              {error}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="wifi-modal-footer">
          <button
            type="button"
            className="wifi-btn wifi-cancel"
            onClick={onClose}
            disabled={sending}
          >
            Cancel
          </button>

          <button
            type="button"
            className="wifi-btn wifi-send"
            onClick={handleSubmit}
            disabled={sending || !ssid.trim()}
          >
            {sending ? (
              <>
                <span className="wifi-spinner" />
                Sending...
              </>
            ) : (
              <>
                <span>➤</span>
                Send WiFi
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

