import { useEffect, useState } from 'react';
import { createProduct, getTagConfig, generateTags } from '../services/api';

export default function AddTokenModal({ open, onClose, onDone }) {
    const [startToken, setStartToken] = useState('');
    const [count, setCount] = useState(5);
    const [loading, setLoading] = useState(false);
    const [preview, setPreview] = useState([]);

    // Tag range assigned to this user by admin, e.g. { prefix: 'AB', count: 100, created: 40 }
    const [tagCfg, setTagCfg] = useState(null);
    const [cfgLoading, setCfgLoading] = useState(false);

    useEffect(() => {
        if (!open) return;
        setCfgLoading(true);
        getTagConfig()
            .then((res) => setTagCfg(res.data))
            .catch(() => setTagCfg({ prefix: null, count: 0, created: 0 }))
            .finally(() => setCfgLoading(false));
    }, [open]);

    if (!open) return null;

    const assigned = !!tagCfg?.prefix;

    // Assigned users: create every missing PREFIX1..PREFIXcount in one go.
    const handleGenerateAssigned = async () => {
        setLoading(true);
        try {
            const res = await generateTags();
            const { created, already_existed } = res.data;
            alert(
                created > 0
                    ? `Created ${created} tokens` +
                      (already_existed ? ` (${already_existed} already existed)` : '')
                    : 'All your tokens already exist'
            );
            onDone();
            onClose();
        } catch (err) {
            console.error(err);
            alert(err?.response?.data?.detail || 'Failed to create tokens');
        } finally {
            setLoading(false);
        }
    };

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

                {cfgLoading && <p className="note">Loading your tag range…</p>}

                {!cfgLoading && assigned && (
                    <>
                        <div className="form-row">
                            <label>Your tokens</label>
                            <strong>
                                {tagCfg.prefix}1 – {tagCfg.prefix}{tagCfg.count}
                            </strong>
                        </div>
                        <p className="note">
                            {tagCfg.created} of {tagCfg.count} already created.
                        </p>
                        <div className="modal-actions" style={{ justifyContent: 'flex-start', gap: 10 }}>
                            <button
                                type="button"
                                className="btn success"
                                onClick={handleGenerateAssigned}
                                disabled={loading || tagCfg.created >= tagCfg.count}
                            >
                                {loading
                                    ? 'Generating...'
                                    : tagCfg.created >= tagCfg.count
                                    ? 'All tokens created'
                                    : `Generate ${tagCfg.prefix}1 – ${tagCfg.prefix}${tagCfg.count}`}
                            </button>
                        </div>
                    </>
                )}

                {!cfgLoading && !assigned && (<>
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
                </>)}
            </div>
        </div>
    );
}
