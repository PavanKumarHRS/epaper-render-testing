import { useState } from 'react';
import { createProduct } from '../services/api';

export default function AddTokenModal({ open, onClose, onDone }) {
    const [startToken, setStartToken] = useState('');
    const [count, setCount] = useState(5);
    const [loading, setLoading] = useState(false);
    const [preview, setPreview] = useState([]);

    if (!open) return null;

    // Generate next token IDs (e.g. JE51 → JE52, JE53...)
    const generateIds = (start, total) => {
        const match = start.match(/^([A-Za-z]*)(\d+)$/);
        if (!match) return [];

        const prefix = match[1];
        let num = parseInt(match[2], 10);
        const pad = match[2].length;

        const list = [];
        for (let i = 0; i < total; i++) {
            const id = prefix + String(num + i).padStart(pad, '0');
            list.push(id);
        }
        return list;
    };

    const handlePreview = () => {
        if (!startToken.trim()) {
            alert('Please enter Start Token ID');
            return;
        }
        if (count < 1) {
            alert('Count must be at least 1');
            return;
        }

        const ids = generateIds(startToken.trim().toUpperCase(), Number(count));
        if (ids.length === 0) {
            alert('Invalid token format. Example: JE51');
            return;
        }
        setPreview(ids);
    };

    const handleGenerate = async () => {
        if (!startToken.trim()) {
            alert('Please enter Start Token ID');
            return;
        }
        if (count < 1) {
            alert('Count must be at least 1');
            return;
        }

        const ids = generateIds(startToken.trim().toUpperCase(), Number(count));
        if (ids.length === 0) {
            alert('Invalid token format. Example: JE51');
            return;
        }

        setLoading(true);
        try {
            for (const id of ids) {
                await createProduct({
                    display_id: id,
                    item_name: id,
                    day: '',
                    meal: '',
                    calories: '',
                    contents: '',
                    description: '',
                });
            }
            // alert(`${ids.length} tokens created successfully`);
            setStartToken('');
            setCount(5);
            setPreview([]);
            onDone();
            onClose();
        } catch (err) {
            console.error(err);
            alert('Failed to create tokens');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal" onClick={onClose}>
            <div className="modal-content token-add-modal" onClick={(e) => e.stopPropagation()}>
                <span className="close" onClick={onClose}>&times;</span>
                <h2>Add Token</h2>

                <p className="note">Note: Add tokens before adding product details</p>

                <div className="form-row">
                    <label>Start Token ID</label>
                    <input
                        value={startToken}
                        onChange={(e) => setStartToken(e.target.value.toUpperCase())}
                        placeholder="JE51"
                    />
                </div>

                <div className="form-row">
                    <label>How many IDs?</label>
                    <input
                        type="number"
                        min="1"
                        max="100"
                        value={count}
                        onChange={(e) => setCount(e.target.value)}
                    />
                </div>

                <div className="modal-actions" style={{ justifyContent: 'flex-start', gap: 10 }}>
                    <button type="button" className="btn primary" onClick={handlePreview}>
                        Preview
                    </button>
                    <button
                        type="button"
                        className="btn success"
                        onClick={handleGenerate}
                        disabled={loading}
                    >
                        {loading ? 'Generating...' : 'Generate & Save'}
                    </button>
                </div>

                {preview.length > 0 && (
                    <div className="preview-ids">
                        <strong>Will create:</strong>
                        <div className="id-list">
                            {preview.map((id) => (
                                <span key={id} className="id-chip">{id}</span>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}