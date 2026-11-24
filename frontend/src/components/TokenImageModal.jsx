// import { useEffect, useState } from 'react';
// import { generateImageAndHex } from '../utils/imageHex';
// import { listAllergenOptions } from '../utils/allergenAssets';
// import './TokenImageModal.css';
// import {loadFormat} from "../formatConfig.js";
//
// const MEALS = ['', 'Breakfast', 'Lunch', 'Dinner', 'Snack'];
// const DAYS = ['', 'Any Day', ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`)];
//
// function parseContents(str) {
//     if (!str) return [];
//     return str
//         .split(/[,;|]/)
//         .map((s) => s.trim().toUpperCase())
//         .filter(Boolean);
// }
//
// export default function TokenImageModal({
//                                             open,
//                                             onClose,
//                                             product = null,
//                                             onSave,
//                                             displaySize = '3.52',
//                                             bleStatus = null,
//                                         }) {
//     const { allergens: allergenOpts, proallergens: proOpts } = listAllergenOptions();
//
//     const [form, setForm] = useState({
//         buffet_id: '',
//         name: '',
//         description: '',
//         calories: '',
//         calories_unit: 'kcal',
//         day: '',
//         meal: '',
//     });
//     const [selected, setSelected] = useState([]);
//     const [previewUrl, setPreviewUrl] = useState('');
//     const [hexLen, setHexLen] = useState(0);
//     const [busy, setBusy] = useState(false);
//     const [error, setError] = useState('');
//     const [warnings, setWarnings] = useState([]);
//
//     useEffect(() => {
//         if (!open) return;
//
//         const newWarnings = [];
//
//         // -----------------------------
//         // TEXT LIMITS
//         // -----------------------------
//
//         if (form.name.trim().length > 52) {
//             newWarnings.push('⚠ Product name is too long');
//         }
//
//         if (form.description.trim().length > 100) {
//             newWarnings.push('⚠ Description is too long');
//         }
//
//         // -----------------------------
//         // ALLERGEN LIMIT
//         // -----------------------------
//
//         const hasCrustacean = selected.some(
//             (a) => String(a).toUpperCase().includes('CRUSTACEAN')
//         );
//
//         const hasAllergenFree = selected.some((a) => {
//             const n = String(a).toUpperCase();
//
//             return (
//                 n === 'ALLERGENFREE' ||
//                 n === 'ALLERGEN FREE'
//             );
//         });
//
//         // CRUSTACEAN / ALLERGENFREE → max 4
//         const allergenLimit =
//             hasCrustacean || hasAllergenFree ? 4 : 6;
//
//         if (selected.length > allergenLimit) {
//             newWarnings.push(
//                 `⚠ Maximum ${allergenLimit} allergens allowed`
//             );
//         }
//
//         setWarnings(newWarnings);
//     }, [
//         open,
//         form.name,
//         form.description,
//         selected
//     ]);
//
//     useEffect(() => {
//         if (!open) return;
//         setError('');
//         setBusy(false);
//
//         if (product) {
//             setForm({
//                 buffet_id: product.displayId || product.display_id || product.buffet_id || '',
//                 name: product.itemName || product.item_name || product.name || '',
//                 description: product.description || '',
//                 calories:
//                     product.calories != null && product.calories !== ''
//                         ? String(product.calories)
//                         : '',
//                 // calories_unit: product.calories_unit || 'kcal',
//                 calories_unit: product.calories_unit || 'gm',
//                 day: product.day || '',
//                 meal: product.meal || '',
//             });
//             setSelected(parseContents(product.contents));
//         } else {
//             setForm({
//                 buffet_id: '',
//                 name: '',
//                 description: '',
//                 calories: '',
//                 calories_unit: 'kcal',
//                 day: '',
//                 meal: '',
//             });
//             setSelected([]);
//         }
//     }, [open, product]);
//
//     useEffect(() => {
//         if (!open) return;
//         let cancelled = false;
//
//         (async () => {
//             try {
//                 const fmt = loadFormat(); // ★ saved fonts from Make Format
//
//                 const { dataUrl, length } = await generateImageAndHex(
//                     {
//                         name: form.name,
//                         itemName: form.name,
//                         description: form.description,
//                         calories: form.calories,
//                         calories_unit: form.calories_unit || fmt.calories_unit || 'gm',
//                         allergens: selected,
//                         contents: selected.join(', '),
//                     },
//                     {
//                         displaySize,
//                         name_font: fmt.name_font || 'Arial',
//                         desc_font: fmt.desc_font || 'Arial',
//                         calories_font: fmt.calories_font || 'Arial',
//                         calories_unit: fmt.calories_unit,
//                     }
//                 );
//
//                 if (!cancelled) {
//                     setPreviewUrl(dataUrl);
//                     setHexLen(length);
//                 }
//             } catch (e) {
//                 console.error(e);
//             }
//         })();
//
//         return () => {
//             cancelled = true;
//         };
//     }, [open, form, displaySize, selected]);
//
//     const onChange = (key) => (e) => {
//         setForm((prev) => ({ ...prev, [key]: e.target.value }));
//     };
//
//     const addFromSelect = (e) => {
//         const v = e.target.value;
//         if (!v) return;
//         setSelected((prev) => (prev.includes(v) ? prev : [...prev, v]));
//         e.target.value = '';
//     };
//
//     const removeTag = (v) => {
//         setSelected((prev) => prev.filter((x) => x !== v));
//     };
//
//     const payloadForm = () => ({
//         ...form,
//         contents: selected.join(', '),
//         allergens: selected,
//     });
//
//     const handleSaveOnly = async () => {
//         setBusy(true);
//         setError('');
//         try {
//             await onSave(payloadForm(), false);
//         } catch (e) {
//             setError(e.message || 'Save failed');
//         } finally {
//             setBusy(false);
//         }
//     };
//
//     const handleSaveAndSend = async () => {
//         if (!form.buffet_id?.trim()) {
//             setError('Token ID required (e.g. TS1)');
//             return;
//         }
//         setBusy(true);
//         setError('');
//         try {
//             await onSave(payloadForm(), true);
//         } catch (e) {
//             setError(e.message || 'Send failed');
//         } finally {
//             setBusy(false);
//         }
//     };
//
//     if (!open) return null;
//
//     const sending = busy || bleStatus?.state === 'sending';
//
//     return (
//         <div className="token-modal-overlay" onClick={onClose}>
//             <div className="token-modal" onClick={(e) => e.stopPropagation()}>
//                 <div className="token-modal-header">
//                     <h2>Edit product — {displaySize}&quot;</h2>
//
//                     {/* REAL-TIME WARNINGS */}
//                     {/*{warnings.length > 0 && (*/}
//                     {/*    <div*/}
//                     {/*        style={{*/}
//                     {/*            color: '#d32f2f',*/}
//                     {/*            fontSize: '12px',*/}
//                     {/*            fontWeight: '600',*/}
//                     {/*            marginTop: '8px',*/}
//                     {/*        }}*/}
//                     {/*    >*/}
//                     {/*        {warnings.map((warning, index) => (*/}
//                     {/*            <div key={index}>*/}
//                     {/*                {warning}*/}
//                     {/*            </div>*/}
//                     {/*        ))}*/}
//                     {/*    </div>*/}
//                     {/*)}*/}
//
//                     <button
//                         type="button"
//                         className="token-close"
//                         onClick={onClose}
//                         aria-label="Close"
//                     >
//                         ×
//                     </button>
//                 </div>
//
//                 <div className="token-modal-body">
//                     <div className="token-form">
//                         <label>
//                             Token ID
//                             <input
//                                 value={form.buffet_id}
//                                 onChange={onChange('buffet_id')}
//                                 placeholder="TS1"
//                                 autoComplete="off"
//                             />
//                         </label>
//
//                         <label>
//                             Name
//                             <input value={form.name} onChange={onChange('name')} />
//                         </label>
//                         <label>
//                             Description
//                             <textarea
//                                 rows={2}
//                                 value={form.description}
//                                 onChange={onChange('description')}
//                             />
//                         </label>
//
//                         {/* Calories | Unit */}
//                         <div className="field-row">
//                             <label className="flex-1">
//                                 Calories
//                                 <input
//                                     type="number"
//                                     min="0"
//                                     value={form.calories}
//                                     onChange={onChange('calories')}
//                                     placeholder="250"
//                                 />
//                             </label>
//                             <label>
//                                 Unit
//                                 <select
//                                     value={form.calories_unit || 'gm'}
//                                     onChange={(e) => setForm({ ...form, calories_unit: e.target.value })}
//                                 >
//                                     <option value="gm">gm</option>
//                                     <option value="ml">ml</option>
//                                 </select>
//                             </label>
//
//                         </div>
//
//                         {/* Day | Meal */}
//                         <div className="field-row">
//                             <label className="flex-1">
//                                 Day
//                                 <select value={form.day} onChange={onChange('day')}>
//                                     {DAYS.map((d) => (
//                                         <option key={d || 'x'} value={d}>
//                                             {d || 'Select'}
//                                         </option>
//                                     ))}
//                                 </select>
//                             </label>
//                             <label className="flex-1">
//                                 Meal
//                                 <select value={form.meal} onChange={onChange('meal')}>
//                                     {MEALS.map((m) => (
//                                         <option key={m || 'x'} value={m}>
//                                             {m || 'Select'}
//                                         </option>
//                                     ))}
//                                 </select>
//                             </label>
//                         </div>
//
//                         {/* Allergen | Pro-allergen */}
//                         <div className="field-row">
//                             <label className="flex-1">
//                                 Allergen
//                                 <select defaultValue="" onChange={addFromSelect}>
//                                     <option value="">Select…</option>
//                                     {allergenOpts.map((a) => (
//                                         <option
//                                             key={a.value}
//                                             value={a.value}
//                                             disabled={selected.includes(a.value)}
//                                         >
//                                             {a.label}
//                                         </option>
//                                     ))}
//                                 </select>
//                             </label>
//                             <label className="flex-1">
//                                 Pro-allergen
//                                 <select defaultValue="" onChange={addFromSelect}>
//                                     <option value="">Select…</option>
//                                     {proOpts.map((a) => (
//                                         <option
//                                             key={a.value}
//                                             value={a.value}
//                                             disabled={selected.includes(a.value)}
//                                         >
//                                             {a.label}
//                                         </option>
//                                     ))}
//                                 </select>
//                             </label>
//                         </div>
//
//                         {selected.length > 0 && (
//                             <div className="tag-row">
//                                 {selected.map((v) => (
//                                     <span key={v} className="tag">{v}
//                                         <button type="button" onClick={() => removeTag(v)}>×</button>
//                                     </span>
//                                 ))}
//                             </div>
//                         )}
//                     </div>
//
//                     <div className="token-preview desktop-preview">
//                         {previewUrl ? (
//                             <img src={previewUrl} alt="e-paper preview" />
//                         ) : (
//                             <div className="preview-placeholder">Preview</div>
//                         )}
//                         <div className="hex-meta">
//                             {displaySize}&quot; · Hex {hexLen}
//                             {displaySize === '3.52' ? ' (43212)' : ''}
//                         </div>
//                     </div>
//                 </div>
//
//                 {bleStatus && (
//                     <div className={`ble-progress ble-${bleStatus.state}`}>
//                         {bleStatus.state === 'sending' && '⏳ Sending…'}
//                         {bleStatus.state === 'success' && '✓ Success'}
//                         {bleStatus.state === 'failed' &&
//                             `✗ Failed${bleStatus.message ? `: ${bleStatus.message}` : ''}`}
//                     </div>
//                 )}
//                 {error && <div className="token-error">{error}</div>}
//
//                 <div className="token-modal-actions">
//                     <button type="button" className="btn-cancel" onClick={onClose} disabled={sending}>
//                         Cancel
//                     </button>
//                     <button type="button" className="btn-save" onClick={handleSaveOnly} disabled={sending}>
//                         Save
//                     </button>
//                     <button
//                         type="button"
//                         className="btn-send primary"
//                         onClick={handleSaveAndSend}
//                         disabled={sending}
//                     >
//                         {sending ? 'Sending…' : 'Save and Send'}
//                     </button>
//                 </div>
//
//             </div>
//         </div>
//     );
// }

//claud code for bg and logo

import { useEffect, useState } from 'react';
import { generateImageAndHex, generatePreviewDataUrl, PAYLOAD_368_BYTES } from '../utils/imageHex';
import { listAllergenOptions } from '../utils/allergenAssets';
import './TokenImageModal.css';
import {loadFormat} from "../formatConfig.js";

const MEALS = ['', 'Breakfast', 'Lunch', 'Dinner', 'Snack'];
const DAYS = ['', 'Any Day', ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`)];

function parseContents(str) {
    if (!str) return [];
    return str
        .split(/[,;|]/)
        .map((s) => s.trim().toUpperCase())
        .filter(Boolean);
}

export default function TokenImageModal({
                                            open,
                                            onClose,
                                            product = null,
                                            onSave,
                                            displaySize = '3.52',
                                            bleStatus = null,
                                        }) {
    const { allergens: allergenOpts, proallergens: proOpts } = listAllergenOptions();

    const [form, setForm] = useState({
        buffet_id: '',
        name: '',
        description: '',
        calories: '',
        calories_unit: 'kcal',
        day: '',
        meal: '',
        food_type: '',
    });
    const [selected, setSelected] = useState([]);
    const [previewUrl, setPreviewUrl] = useState('');
    const [hexLen, setHexLen] = useState(0);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');
    const [warnings, setWarnings] = useState([]);

    useEffect(() => {
        if (!open) return;

        const newWarnings = [];

        // -----------------------------
        // TEXT LIMITS
        // -----------------------------

        if (form.name.trim().length > 52) {
            newWarnings.push('⚠ Product name is too long');
        }

        if (form.description.trim().length > 100) {
            newWarnings.push('⚠ Description is too long');
        }

        // -----------------------------
        // ALLERGEN LIMIT
        // -----------------------------

        const hasCrustacean = selected.some(
            (a) => String(a).toUpperCase().includes('CRUSTACEAN')
        );

        const hasAllergenFree = selected.some((a) => {
            const n = String(a).toUpperCase();

            return (
                n === 'ALLERGENFREE' ||
                n === 'ALLERGEN FREE'
            );
        });

        // CRUSTACEAN / ALLERGENFREE → max 4
        const allergenLimit =
            hasCrustacean || hasAllergenFree ? 4 : 6;

        if (selected.length > allergenLimit) {
            newWarnings.push(
                `⚠ Maximum ${allergenLimit} allergens allowed`
            );
        }

        setWarnings(newWarnings);
    }, [
        open,
        form.name,
        form.description,
        selected
    ]);

    useEffect(() => {
        if (!open) return;
        setError('');
        setBusy(false);

        if (product) {
            setForm({
                buffet_id: product.displayId || product.display_id || product.buffet_id || '',
                name: product.itemName || product.item_name || product.name || '',
                description: product.description || '',
                calories:
                    product.calories != null && product.calories !== ''
                        ? String(product.calories)
                        : '',
                // calories_unit: product.calories_unit || 'kcal',
                calories_unit: product.calories_unit || 'gm',
                day: product.day || '',
                meal: product.meal || '',
                food_type: product.food_type || '',
            });
            setSelected(parseContents(product.contents));
        } else {
            setForm({
                buffet_id: '',
                name: '',
                description: '',
                calories: '',
                calories_unit: 'kcal',
                day: '',
                meal: '',
                food_type: '',
            });
            setSelected([]);
        }
    }, [open, product]);

    useEffect(() => {
        if (!open) return;
        let cancelled = false;

        (async () => {
            try {
                const fmt = loadFormat(); // ★ saved fonts from Make Format

                const previewProduct = {
                    name: form.name,
                    itemName: form.name,
                    description: form.description,
                    calories: form.calories,
                    calories_unit: form.calories_unit || fmt.calories_unit || 'gm',
                    allergens: selected,
                    contents: selected.join(', '),
                    food_type: form.food_type || '',
                };
                const previewOptions = {
                    displaySize,
                    name_font: fmt.name_font || 'Arial',
                    desc_font: fmt.desc_font || 'Arial',
                    calories_font: fmt.calories_font || 'Arial',
                    calories_unit: fmt.calories_unit,
                    logo_image: fmt.logo_image,
                    bg_image: fmt.bg_image,
                };

                const dataUrl = await generatePreviewDataUrl(previewProduct, previewOptions);
                let length = PAYLOAD_368_BYTES;
                if (displaySize !== '3.68') {
                    const res = await generateImageAndHex(previewProduct, previewOptions);
                    length = res.length;
                }

                if (!cancelled) {
                    setPreviewUrl(dataUrl);
                    setHexLen(length);
                }
            } catch (e) {
                console.error(e);
            }
        })();

        return () => {
            cancelled = true;
        };
    }, [open, form, displaySize, selected]);

    const onChange = (key) => (e) => {
        setForm((prev) => ({ ...prev, [key]: e.target.value }));
    };

    const addFromSelect = (e) => {
        const v = e.target.value;
        if (!v) return;
        setSelected((prev) => (prev.includes(v) ? prev : [...prev, v]));
        e.target.value = '';
    };

    const removeTag = (v) => {
        setSelected((prev) => prev.filter((x) => x !== v));
    };

    const payloadForm = () => ({
        ...form,
        contents: selected.join(', '),
        allergens: selected,
    });

    const handleSaveOnly = async () => {
        setBusy(true);
        setError('');
        try {
            await onSave(payloadForm(), false);
        } catch (e) {
            setError(e.message || 'Save failed');
        } finally {
            setBusy(false);
        }
    };

    const handleSaveAndSend = async () => {
        if (!form.buffet_id?.trim()) {
            setError('Token ID required (e.g. TS1)');
            return;
        }
        setBusy(true);
        setError('');
        try {
            await onSave(payloadForm(), true);
        } catch (e) {
            setError(e.message || 'Send failed');
        } finally {
            setBusy(false);
        }
    };

    if (!open) return null;

    const sending = busy || bleStatus?.state === 'sending';

    return (
        <div className="token-modal-overlay" onClick={onClose}>
            <div className="token-modal" onClick={(e) => e.stopPropagation()}>
                <div className="token-modal-header">
                    <h2>Edit product — {displaySize}&quot;</h2>

                    {/* REAL-TIME WARNINGS */}
                    {/*{warnings.length > 0 && (*/}
                    {/*    <div*/}
                    {/*        style={{*/}
                    {/*            color: '#d32f2f',*/}
                    {/*            fontSize: '12px',*/}
                    {/*            fontWeight: '600',*/}
                    {/*            marginTop: '8px',*/}
                    {/*        }}*/}
                    {/*    >*/}
                    {/*        {warnings.map((warning, index) => (*/}
                    {/*            <div key={index}>*/}
                    {/*                {warning}*/}
                    {/*            </div>*/}
                    {/*        ))}*/}
                    {/*    </div>*/}
                    {/*)}*/}

                    <button
                        type="button"
                        className="token-close"
                        onClick={onClose}
                        aria-label="Close"
                    >
                        ×
                    </button>
                </div>

                <div className="token-modal-body">
                    <div className="token-form">
                        <label>
                            Token ID
                            <input
                                value={form.buffet_id}
                                onChange={onChange('buffet_id')}
                                placeholder="TS1"
                                autoComplete="off"
                            />
                        </label>

                        <label>
                            Name
                            <input value={form.name} onChange={onChange('name')} />
                        </label>
                        <label>
                            Description
                            <textarea
                                rows={2}
                                value={form.description}
                                onChange={onChange('description')}
                            />
                        </label>

                        {/* Calories | Unit */}
                        <div className="field-row">
                            <label className="flex-1">
                                Calories
                                <input
                                    type="number"
                                    min="0"
                                    value={form.calories}
                                    onChange={onChange('calories')}
                                    placeholder="250"
                                />
                            </label>
                            <label>
                                Unit
                                <select
                                    value={form.calories_unit || 'gm'}
                                    onChange={(e) => setForm({ ...form, calories_unit: e.target.value })}
                                >
                                    <option value="gm">gm</option>
                                    <option value="ml">ml</option>
                                </select>
                            </label>

                        </div>

                        {/* Day | Meal */}
                        <div className="field-row">
                            <label className="flex-1">
                                Day
                                <select value={form.day} onChange={onChange('day')}>
                                    {DAYS.map((d) => (
                                        <option key={d || 'x'} value={d}>
                                            {d || 'Select'}
                                        </option>
                                    ))}
                                </select>
                            </label>
                            <label className="flex-1">
                                Meal
                                <select value={form.meal} onChange={onChange('meal')}>
                                    {MEALS.map((m) => (
                                        <option key={m || 'x'} value={m}>
                                            {m || 'Select'}
                                        </option>
                                    ))}
                                </select>
                            </label>
                        </div>

                        <div className="field-row">
                            <label className="flex-1">
                                Food type
                                <select value={form.food_type || ''} onChange={onChange('food_type')}>
                                    <option value="">None</option>
                                    <option value="veg">Veg</option>
                                    <option value="nonveg">Non-veg</option>
                                </select>
                            </label>
                        </div>

                        {/* Allergen | Pro-allergen */}
                        <div className="field-row">
                            <label className="flex-1">
                                Allergen
                                <select defaultValue="" onChange={addFromSelect}>
                                    <option value="">Select…</option>
                                    {allergenOpts.map((a) => (
                                        <option
                                            key={a.value}
                                            value={a.value}
                                            disabled={selected.includes(a.value)}
                                        >
                                            {a.label}
                                        </option>
                                    ))}
                                </select>
                            </label>
                            <label className="flex-1">
                                Pro-allergen
                                <select defaultValue="" onChange={addFromSelect}>
                                    <option value="">Select…</option>
                                    {proOpts.map((a) => (
                                        <option
                                            key={a.value}
                                            value={a.value}
                                            disabled={selected.includes(a.value)}
                                        >
                                            {a.label}
                                        </option>
                                    ))}
                                </select>
                            </label>
                        </div>

                        {selected.length > 0 && (
                            <div className="tag-row">
                                {selected.map((v) => (
                                    <span key={v} className="tag">{v}
                                        <button type="button" onClick={() => removeTag(v)}>×</button>
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>

                    <div className="token-preview desktop-preview">
                        {previewUrl ? (
                            <img src={previewUrl} alt="e-paper preview" />
                        ) : (
                            <div className="preview-placeholder">Preview</div>
                        )}
                        <div className="hex-meta">
                            {displaySize}&quot; · Hex {hexLen}
                            {displaySize === '3.52' ? ' (43212)' : ''}
                        </div>
                    </div>
                </div>

                {bleStatus && (
                    <div className={`ble-progress ble-${bleStatus.state}`}>
                        {bleStatus.state === 'sending' && '⏳ Sending…'}
                        {bleStatus.state === 'success' && '✓ Success'}
                        {bleStatus.state === 'failed' &&
                            `✗ Failed${bleStatus.message ? `: ${bleStatus.message}` : ''}`}
                    </div>
                )}
                {error && <div className="token-error">{error}</div>}

                <div className="token-modal-actions">
                    <button type="button" className="btn-cancel" onClick={onClose} disabled={sending}>
                        Cancel
                    </button>
                    <button type="button" className="btn-save" onClick={handleSaveOnly} disabled={sending}>
                        Save
                    </button>
                    <button
                        type="button"
                        className="btn-send primary"
                        onClick={handleSaveAndSend}
                        disabled={sending}
                    >
                        {sending ? 'Sending…' : 'Save and Send'}
                    </button>
                </div>

            </div>
        </div>
    );
}