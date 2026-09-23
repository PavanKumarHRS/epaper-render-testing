// import { useEffect, useState } from 'react';
// import {
//   getProducts,
//   createProduct,
//   updateProduct,
//   deleteProduct,
// } from './services/api';
// import { generateImageAndHex } from './utils/imageHex';
// import TokenImageModal from './components/TokenImageModal';
// import MakeFormatModal from './components/MakeFormatModal';
// import AddTokenModal from './components/AddTokenModal';
// import axios from 'axios';
// import './App.css';
//
// const API = import.meta.env.VITE_API_URL || '';
//
// function parseContents(str) {
//   if (!str) return [];
//   if (Array.isArray(str)) {
//     return str.map((s) => String(s).trim().toUpperCase()).filter(Boolean);
//   }
//   return String(str)
//       .split(/[,;|]/)
//       .map((s) => s.trim().toUpperCase())
//       .filter(Boolean);
// }
//
// function App() {
//   const [products, setProducts] = useState([]);
//   const [loading, setLoading] = useState(true);
//   const [menuOpen, setMenuOpen] = useState(false);
//   const [selectedIds, setSelectedIds] = useState([]);
//   const [filterDay, setFilterDay] = useState('');
//   const [filterMeal, setFilterMeal] = useState('');
//   const [displaySize, setDisplaySize] = useState('3.52');
//   const [autoUpdate, setAutoUpdate] = useState(false);
//   const [sending, setSending] = useState(false);
//   const [modalOpen, setModalOpen] = useState(false);
//   const [editingProduct, setEditingProduct] = useState(null);
//   const [formatOpen, setFormatOpen] = useState(false);
//   const [tokenOpen, setTokenOpen] = useState(false);
//
//   // only: null | { state: 'sending'|'success'|'failed', message?: string }
//   const [bleStatus, setBleStatus] = useState(null);
//
//   const loadProducts = async () => {
//     try {
//       setLoading(true);
//       const res = await getProducts();
//       setProducts(res.data.data || []);
//     } catch (err) {
//       console.error(err);
//     } finally {
//       setLoading(false);
//     }
//   };
//
//   useEffect(() => {
//     loadProducts();
//   }, []);
//
//   useEffect(() => {
//     const close = () => setMenuOpen(false);
//     document.addEventListener('click', close);
//     return () => document.removeEventListener('click', close);
//   }, []);
//
//   const filtered = products.filter((p) => {
//     if (filterDay && (p.day || '') !== filterDay) return false;
//     if (filterMeal && (p.meal || '') !== filterMeal) return false;
//     return true;
//   });
//
//   const toggleSelectAll = (e) => {
//     if (e.target.checked) setSelectedIds(filtered.map((p) => p.Id));
//     else setSelectedIds([]);
//   };
//
//   const toggleSelect = (id) => {
//     setSelectedIds((prev) =>
//         prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
//     );
//   };
//
//   const handleDeleteSelected = async () => {
//     if (!selectedIds.length) return alert('Please select items to delete');
//     if (!window.confirm('Delete all selected items?')) return;
//     for (const id of selectedIds) {
//       await deleteProduct(id);
//     }
//     setSelectedIds([]);
//     loadProducts();
//   };
//
//   const openEdit = (product) => {
//     setEditingProduct(product);
//     setModalOpen(true);
//     setBleStatus(null);
//   };
//
//   const sendBleHex = async (form) => {
//     const tokenId = (form.buffet_id || form.displayId || '').trim();
//     if (!tokenId) {
//       throw new Error('Token / buffet id required (e.g. TS1)');
//     }
//
//     const allergens = form.allergens?.length
//         ? form.allergens.map((a) => String(a).trim().toUpperCase())
//         : parseContents(form.contents);
//
//     const { hex, length } = await generateImageAndHex(
//         {
//           name: form.name || form.itemName || '',
//           itemName: form.name || form.itemName || '',
//           description: form.description || '',
//           calories: form.calories || '',
//           calories_unit: form.calories_unit || 'kcal',
//           contents: form.contents || allergens.join(', '),
//           allergens,
//         },
//         { displaySize: displaySize || '3.52' }
//     );
//
//     if (
//         !hex?.startsWith('start#') ||
//         !hex?.endsWith('#end') ||
//         !hex.includes('2A')
//     ) {
//       throw new Error(`BAD HEX length=${hex?.length}`);
//     }
//     if (displaySize === '3.52' && length !== 43212) {
//       throw new Error(`BAD LENGTH ${length} (expected 43212)`);
//     }
//
//     setBleStatus({ state: 'sending', message: 'Sending…' });
//
//     const res = await axios.post(`${API}/api/ble/send-hex`, {
//       token_id: tokenId,
//       hex_data: hex,
//       product_id: form.Id || editingProduct?.Id || null,
//     });
//
//     if (!res.data?.success || !res.data?.job_id) {
//       setBleStatus({
//         state: 'failed',
//         message: res.data?.error || 'BLE start failed',
//       });
//       throw new Error(res.data?.error || 'BLE start failed');
//     }
//
//     const jobId = res.data.job_id;
//     const started = Date.now();
//
//     return new Promise((resolve, reject) => {
//       const timer = setInterval(async () => {
//         try {
//           if (Date.now() - started > 120000) {
//             clearInterval(timer);
//             setBleStatus({ state: 'failed', message: 'Timeout' });
//             reject(new Error('BLE status timeout'));
//             return;
//           }
//
//           const st = await axios.get(`${API}/api/ble/status/${jobId}`);
//           const d = st.data?.data;
//           if (!d) return;
//
//           // ignore scanning / connecting / percent — only final
//           if (d.stage === 'done' && d.success !== false) {
//             clearInterval(timer);
//             setBleStatus({ state: 'success', message: 'Success' });
//             resolve(d);
//           } else if (d.stage === 'failed' || d.success === false) {
//             clearInterval(timer);
//             setBleStatus({
//               state: 'failed',
//               message: d.message || 'Failed',
//             });
//             reject(new Error(d.message || 'BLE send failed'));
//           }
//         } catch (err) {
//           clearInterval(timer);
//           setBleStatus({
//             state: 'failed',
//             message: err.message || 'Failed',
//           });
//           reject(err);
//         }
//       }, 700);
//     });
//   };
//
//   const handleSave = async (form, sendAlso = false) => {
//     try {
//       const payload = {
//         display_id: form.buffet_id,
//         item_name: form.name,
//         day: form.day,
//         meal: form.meal,
//         calories: form.calories,
//         contents: form.contents,
//         description: form.description,
//       };
//
//       if (editingProduct) {
//         await updateProduct(editingProduct.Id, payload);
//       } else {
//         await createProduct(payload);
//       }
//
//       if (!sendAlso) {
//         setModalOpen(false);
//         loadProducts();
//         return;
//       }
//
//       setBleStatus({ state: 'sending', message: 'Sending…' });
//
//       await sendBleHex({
//         ...form,
//         Id: editingProduct?.Id,
//       });
//
//       setTimeout(() => {
//         setModalOpen(false);
//         setBleStatus(null);
//         loadProducts();
//       }, 800);
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.message || 'Failed',
//       });
//     }
//   };
//
//   const handleFormatSave = (payload) => {
//     console.log('Format settings:', payload);
//     alert('Format saved! (API next)');
//     setFormatOpen(false);
//   };
//
//   const getStatus = (status) => {
//     if (status === 'success') {
//       return <span className="status success">✓ Success</span>;
//     }
//     if (status === 'failed') {
//       return <span className="status failed">✗ Failed</span>;
//     }
//     return <span className="status pending">⏳ Pending</span>;
//   };
//
//   const days = [
//     'Any Day',
//     ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`),
//   ];
//
//   return (
//       <div className="app">
//         {loading && (
//             <div className="loader-overlay">
//               <div className="spinner"></div>
//             </div>
//         )}
//
//         <div className="top-bar">
//           <div
//               className={`menu-wrap ${menuOpen ? 'open' : ''}`}
//               onClick={(e) => e.stopPropagation()}
//           >
//             <button
//                 type="button"
//                 className="menu-btn"
//                 onClick={() => setMenuOpen(!menuOpen)}
//             >
//               ⋮
//             </button>
//             <div className="menu-dropdown">
//               <button type="button">Add WiFi</button>
//               <button type="button">Upload File</button>
//               <button type="button">Upload for Master DB</button>
//               <button type="button">Change Mode ▸</button>
//             </div>
//           </div>
//         </div>
//
//         <div className="filters">
//           <label>
//             Day:
//             <select
//                 value={filterDay}
//                 onChange={(e) => setFilterDay(e.target.value)}
//             >
//               <option value="">All</option>
//               {days.map((d) => (
//                   <option key={d} value={d}>
//                     {d}
//                   </option>
//               ))}
//             </select>
//           </label>
//
//           <label>
//             Meal:
//             <select
//                 value={filterMeal}
//                 onChange={(e) => setFilterMeal(e.target.value)}
//             >
//               <option value="">All</option>
//               <option value="Breakfast">Breakfast</option>
//               <option value="Lunch">Lunch</option>
//               <option value="Dinner">Dinner</option>
//               <option value="Snack">Snack</option>
//             </select>
//           </label>
//
//           <label>
//             Display Size:
//             <select
//                 value={displaySize}
//                 onChange={(e) => setDisplaySize(e.target.value)}
//             >
//               <option value="3.52">3.52 Inch</option>
//               <option value="2.9">2.9 Inch</option>
//             </select>
//           </label>
//
//           <label className="auto-update">
//             Auto-Update:
//             <input
//                 type="checkbox"
//                 checked={autoUpdate}
//                 onChange={(e) => setAutoUpdate(e.target.checked)}
//             />
//             <span>({autoUpdate ? 'ON' : 'OFF'})</span>
//           </label>
//
//           <button type="button" className="btn primary">
//             Master Database
//           </button>
//           <button
//               type="button"
//               className="btn primary"
//               onClick={handleDeleteSelected}
//           >
//             Delete
//           </button>
//
//           {!sending ? (
//               <button
//                   type="button"
//                   className="btn danger"
//                   onClick={() => setSending(true)}
//               >
//                 Send All
//               </button>
//           ) : (
//               <button
//                   type="button"
//                   className="btn warning"
//                   onClick={() => setSending(false)}
//               >
//                 ⏹ Stop Sending
//               </button>
//           )}
//
//           <button
//               type="button"
//               className="btn success"
//               onClick={() => setFormatOpen(true)}
//           >
//             Make Format
//           </button>
//
//           <button
//               type="button"
//               className="btn primary full-width"
//               onClick={() => setTokenOpen(true)}
//           >
//             Add Token
//           </button>
//         </div>
//
//         {bleStatus && (
//             <div className={`ble-status-bar ble-${bleStatus.state}`}>
//               {bleStatus.state === 'sending' && '⏳ Sending…'}
//               {bleStatus.state === 'success' && '✓ Success'}
//               {bleStatus.state === 'failed' &&
//                   `✗ Failed${bleStatus.message ? `: ${bleStatus.message}` : ''}`}
//             </div>
//         )}
//
//         <div className="table-wrap desktop-only">
//           {filtered.length === 0 ? (
//               <div className="empty">
//                 <p>No products found</p>
//                 <button type="button" className="btn primary" onClick={loadProducts}>
//                   Refresh
//                 </button>
//               </div>
//           ) : (
//               <table>
//                 <thead>
//                 <tr>
//                   <th>
//                     <input
//                         type="checkbox"
//                         checked={
//                             selectedIds.length === filtered.length &&
//                             filtered.length > 0
//                         }
//                         onChange={toggleSelectAll}
//                     />
//                   </th>
//                   <th>STATUS</th>
//                   <th>PRODUCT ID</th>
//                   <th>NAME</th>
//                   <th>DAY</th>
//                   <th>MEAL</th>
//                   <th>CALORIES</th>
//                   <th>CONTENTS/ALLERGENS</th>
//                   <th>DESCRIPTION</th>
//                 </tr>
//                 </thead>
//                 <tbody>
//                 {filtered.map((p) => (
//                     <tr key={p.Id} onClick={() => openEdit(p)}>
//                       <td onClick={(e) => e.stopPropagation()}>
//                         <input
//                             type="checkbox"
//                             checked={selectedIds.includes(p.Id)}
//                             onChange={() => toggleSelect(p.Id)}
//                         />
//                       </td>
//                       <td>{getStatus(p.send_status)}</td>
//                       <td>{p.displayId || '-'}</td>
//                       <td>{p.itemName || '-'}</td>
//                       <td>{p.day || '-'}</td>
//                       <td>{p.meal || '-'}</td>
//                       <td>{p.calories || '-'}</td>
//                       <td>{p.contents || '-'}</td>
//                       <td>{p.description || '-'}</td>
//                     </tr>
//                 ))}
//                 </tbody>
//               </table>
//           )}
//         </div>
//
//         <div className="card-list mobile-only">
//           {filtered.length === 0 ? (
//               <div className="empty">
//                 <p>No products found</p>
//                 <button type="button" className="btn primary" onClick={loadProducts}>
//                   Refresh
//                 </button>
//               </div>
//           ) : (
//               filtered.map((p) => (
//                   <div
//                       key={p.Id}
//                       className="product-card"
//                       onClick={() => openEdit(p)}
//                   >
//                     <div className="card-top">
//                       <label
//                           className="card-check"
//                           onClick={(e) => e.stopPropagation()}
//                       >
//                         <input
//                             type="checkbox"
//                             checked={selectedIds.includes(p.Id)}
//                             onChange={() => toggleSelect(p.Id)}
//                         />
//                       </label>
//                       <div className="card-id">{p.displayId || '-'}</div>
//                       <div className="card-status">{getStatus(p.send_status)}</div>
//                     </div>
//                     <div className="card-body">
//                       <div className="card-row">
//                         <span className="card-label">Name:</span>
//                         <span className="card-value">{p.itemName || '-'}</span>
//                       </div>
//                       <div className="card-row">
//                         <span className="card-label">Description:</span>
//                         <span className="card-value">{p.description || '-'}</span>
//                       </div>
//                       <div className="card-row multi">
//                         <div className="card-field">
//                           <span className="card-label">Day:</span>
//                           <span className="card-value chip">{p.day || '-'}</span>
//                         </div>
//                         <div className="card-field">
//                           <span className="card-label">Meal:</span>
//                           <span className="card-value chip">{p.meal || '-'}</span>
//                         </div>
//                         <div className="card-field">
//                           <span className="card-label">Calories:</span>
//                           <span className="card-value chip cal">
//                       {p.calories ? `${p.calories} kcal` : '-'}
//                     </span>
//                         </div>
//                       </div>
//                       <div className="card-row">
//                         <span className="card-label">Allergen:</span>
//                         <span className="card-value">{p.contents || '-'}</span>
//                       </div>
//                     </div>
//                   </div>
//               ))
//           )}
//         </div>
//
//         <TokenImageModal
//             open={modalOpen}
//             onClose={() => {
//               setModalOpen(false);
//               setBleStatus(null);
//             }}
//             product={editingProduct}
//             onSave={handleSave}
//             displaySize={displaySize}
//             bleStatus={bleStatus}
//         />
//
//         <MakeFormatModal
//             open={formatOpen}
//             onClose={() => setFormatOpen(false)}
//             onSave={handleFormatSave}
//         />
//
//         <AddTokenModal
//             open={tokenOpen}
//             onClose={() => setTokenOpen(false)}
//             onDone={loadProducts}
//         />
//       </div>
//   );
// }
//
// export default App;



//working code
// import { useEffect, useState, useRef } from 'react';
// import {
//   getProducts,
//   createProduct,
//   updateProduct,
//   deleteProduct,
// } from './services/api';
// import { generateImageAndHex } from './utils/imageHex';
// import TokenImageModal from './components/TokenImageModal';
// import MakeFormatModal from './components/MakeFormatModal';
// import AddTokenModal from './components/AddTokenModal';
// import axios from 'axios';
// import './App.css';
// import WifiModal from './components/WifiModal.jsx';
//
// const API = import.meta.env.VITE_API_URL || '';
//
// function parseContents(str) {
//   if (!str) return [];
//   if (Array.isArray(str)) {
//     return str.map((s) => String(s).trim().toUpperCase()).filter(Boolean);
//   }
//   return String(str)
//     .split(/[,;|]/)
//     .map((s) => s.trim().toUpperCase())
//     .filter(Boolean);
// }
//
// /** Always compare IDs as strings (avoids 1 !== "1") */
// function idOf(p) {
//   if (p == null) return '';
//   if (typeof p === 'object') return String(p.Id ?? p.id ?? '');
//   return String(p);
// }
//
// function productToForm(p) {
//   return {
//     Id: p.Id ?? p.id,
//     buffet_id: p.displayId || p.display_id || '',
//     displayId: p.displayId || p.display_id || '',
//     name: p.itemName || p.item_name || p.name || '',
//     itemName: p.itemName || p.item_name || '',
//     description: p.description || '',
//     calories:
//       p.calories != null && p.calories !== '' ? String(p.calories) : '',
//     calories_unit: p.calories_unit || 'kcal',
//     contents: p.contents || '',
//     allergens: parseContents(p.contents),
//     day: p.day || '',
//     meal: p.meal || '',
//   };
// }
//
// function App() {
//   const [products, setProducts] = useState([]);
//   const [loading, setLoading] = useState(true);
//   const [menuOpen, setMenuOpen] = useState(false);
//   const [selectedIds, setSelectedIds] = useState([]);
//   const [filterDay, setFilterDay] = useState('');
//   const [filterMeal, setFilterMeal] = useState('');
//   const [displaySize, setDisplaySize] = useState('3.52');
//   const [autoUpdate, setAutoUpdate] = useState(false);
//   const [sending, setSending] = useState(false);
//   const [modalOpen, setModalOpen] = useState(false);
//   const [editingProduct, setEditingProduct] = useState(null);
//   const [formatOpen, setFormatOpen] = useState(false);
//   const [tokenOpen, setTokenOpen] = useState(false);
//   const [bleStatus, setBleStatus] = useState(null);
//
//   const excelInputRef = useRef(null);
//   const [importing, setImporting] = useState(false);
//
//   const [wifiOpen, setWifiOpen] = useState(false);
//   const [wifiSending, setWifiSending] = useState(false);
//   const [wifiConnected, setWifiConnected] = useState(null);
//   const [wifiMeta, setWifiMeta] = useState({ ssid: null, ip: null });
//   const wifiPollRef = useRef(null);
//
//   const stopRef = useRef(false);
//
//   const loadProducts = async () => {
//     try {
//       setLoading(true);
//       const res = await getProducts();
//       setProducts(res.data.data || []);
//     } catch (err) {
//       console.error(err);
//     } finally {
//       setLoading(false);
//     }
//   };
//
//
//   const fetchWifiStatus = async () => {
//     try {
//       const res = await axios.get(`${API}/api/wifi/status`, { timeout: 8000 });
//       const d = res.data || {};
//       setWifiConnected(Boolean(d.connected));
//       setWifiMeta({ ssid: d.ssid || null, ip: d.ip || null });
//       return Boolean(d.connected);
//     } catch {
//       setWifiConnected(false);
//       return false;
//     }
//   };
//
//   const stopWifiPoll = () => {
//     if (wifiPollRef.current) {
//       clearInterval(wifiPollRef.current);
//       wifiPollRef.current = null;
//     }
//   };
//
//   /** After credentials sent: check a few times, then stop */
//   const watchWifiAfterSend = () => {
//     stopWifiPoll();
//     let n = 0;
//     const max = 12; // ~12 × 3s ≈ 36s max
//
//     wifiPollRef.current = setInterval(async () => {
//       n += 1;
//       const ok = await fetchWifiStatus();
//       if (ok || n >= max) {
//         stopWifiPoll();
//       }
//     }, 3000);
//   };
//
// // Only once when app opens
//   useEffect(() => {
//     fetchWifiStatus();
//     return () => stopWifiPoll();
//   }, []);
//
//   const handleWifiSubmit = async ({ ssid, password }) => {
//     try {
//       setWifiSending(true);
//
//       const res = await axios.post(
//           `${API}/api/wifi`,
//           { ssid, password },
//           { timeout: 15000 }
//       );
//
//       if (!res.data?.success) {
//         throw new Error(res.data?.error || res.data?.message || 'WiFi send failed');
//       }
//
//       setBleStatus({
//         state: 'success',
//         message: 'WiFi credentials sent successfully',
//       });
//       setWifiOpen(false);
//
//       // status only while connection may change
//       await fetchWifiStatus();
//       watchWifiAfterSend();
//     } catch (err) {
//       console.error('WiFi send error:', err);
//       setBleStatus({
//         state: 'failed',
//         message:
//             err.response?.data?.error || err.message || 'WiFi failed',
//       });
//     } finally {
//       setWifiSending(false);
//     }
//   };
//
//   useEffect(() => {
//     loadProducts();
//   }, []);
//
//   useEffect(() => {
//     const close = () => setMenuOpen(false);
//     document.addEventListener('click', close);
//     return () => document.removeEventListener('click', close);
//   }, []);
//
//   const filtered = products.filter((p) => {
//     if (filterDay && (p.day || '') !== filterDay) return false;
//     if (filterMeal && (p.meal || '') !== filterMeal) return false;
//     return true;
//   });
//
//   const allFilteredSelected =
//     filtered.length > 0 &&
//     filtered.every((p) => selectedIds.includes(idOf(p)));
//
//   const toggleSelectAll = (e) => {
//     if (e.target.checked) {
//       setSelectedIds(filtered.map((p) => idOf(p)));
//     } else {
//       setSelectedIds([]);
//     }
//   };
//
//   const toggleSelect = (id) => {
//     const sid = idOf(id);
//     setSelectedIds((prev) =>
//       prev.includes(sid) ? prev.filter((x) => x !== sid) : [...prev, sid]
//     );
//   };
//
//
//   const handleDeleteSelected = async () => {
//     if (!selectedIds.length) return alert('Please select items to delete');
//     if (!window.confirm('Delete all selected items?')) return;
//     for (const id of selectedIds) {
//       await deleteProduct(id);
//     }
//     setSelectedIds([]);
//     loadProducts();
//   };
//
//   const openEdit = (product) => {
//     if (sending) return;
//     setEditingProduct(product);
//     setModalOpen(true);
//     setBleStatus(null);
//   };
//
//   const handleExcelExport = async () => {
//     try {
//       setBleStatus({ state: 'sending', message: 'Exporting Excel…' });
//
//       const res = await axios.get(`${API}/api/products/export-excel`, {
//         responseType: 'blob',
//         timeout: 120000,
//       });
//
//       const blob = new Blob([res.data], {
//         type:
//             res.headers['content-type'] ||
//             'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
//       });
//
//       const url = window.URL.createObjectURL(blob);
//       const a = document.createElement('a');
//       a.href = url;
//       a.download = `products_${new Date().toISOString().slice(0, 10)}.xlsx`;
//       document.body.appendChild(a);
//       a.click();
//       a.remove();
//       window.URL.revokeObjectURL(url);
//
//       setBleStatus({ state: 'success', message: 'Excel downloaded' });
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.response?.data?.error || err.message || 'Export failed',
//       });
//     }
//   };
//
//   const handleExcelUpload = async (e) => {
//     const file = e.target.files?.[0];
//     e.target.value = ''; // allow same file again
//     if (!file) return;
//
//     const formData = new FormData();
//     formData.append('file', file);
//
//     setImporting(true);
//     setBleStatus({ state: 'sending', message: `Importing ${file.name}…` });
//
//     try {
//       const res = await axios.post(`${API}/api/products/import-excel`, formData, {
//         headers: { 'Content-Type': 'multipart/form-data' },
//         timeout: 120000,
//       });
//
//       const d = res.data || {};
//       if (!d.success) {
//         throw new Error(d.error || 'Import failed');
//       }
//
//       setBleStatus({
//         state: 'success',
//         message: `Imported ${d.inserted || 0} new, updated ${d.updated || 0}`,
//       });
//       await loadProducts();
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.response?.data?.error || err.message || 'Import failed',
//       });
//     } finally {
//       setImporting(false);
//     }
//   };
//
//   /**
//    * One POST = full BLE transfer (no status polling).
//    */
//   const sendBleHex = async (form) => {
//     const tokenId = (form.buffet_id || form.displayId || '').trim();
//     if (!tokenId) {
//       throw new Error('Token / buffet id required (e.g. TS1)');
//     }
//
//     const allergens = form.allergens?.length
//       ? form.allergens.map((a) => String(a).trim().toUpperCase())
//       : parseContents(form.contents);
//
//     const { hex, length } = await generateImageAndHex(
//       {
//         name: form.name || form.itemName || '',
//         itemName: form.name || form.itemName || '',
//         description: form.description || '',
//         calories: form.calories || '',
//         // calories_unit: form.calories_unit || 'kcal',
//         calories_unit: form.calories_unit || 'gm',
//         contents: form.contents || allergens.join(', '),
//         allergens,
//       },
//       { displaySize: displaySize || '3.52' }
//     );
//
//     if (
//       !hex?.startsWith('start#') ||
//       !hex?.endsWith('#end') ||
//       !hex.includes('2A')
//     ) {
//       throw new Error(`BAD HEX length=${hex?.length}`);
//     }
//     if (displaySize === '3.52' && length !== 43212) {
//       throw new Error(`BAD LENGTH ${length} (expected 43212)`);
//     }
//
//     const res = await axios.post(
//       `${API}/api/ble/send-hex`,
//       {
//         token_id: tokenId,
//         hex_data: hex,
//         product_id: form.Id || editingProduct?.Id || null,
//       },
//       { timeout: 180000 }
//     );
//
//     if (!res.data?.success) {
//       throw new Error(
//         res.data?.error || res.data?.message || 'BLE send failed'
//       );
//     }
//     return res.data;
//   };
//
//   /** Modal save / save+send */
//   const handleSave = async (form, sendAlso = false) => {
//     try {
//       const payload = {
//         display_id: form.buffet_id,
//         item_name: form.name,
//         day: form.day,
//         meal: form.meal,
//         calories: form.calories,
//         contents: form.contents,
//         description: form.description,
//       };
//
//       if (editingProduct) {
//         await updateProduct(editingProduct.Id, payload);
//       } else {
//         await createProduct(payload);
//       }
//
//       if (!sendAlso) {
//         setModalOpen(false);
//         loadProducts();
//         return;
//       }
//
//       setBleStatus({ state: 'sending', message: 'Sending…' });
//
//       await sendBleHex({
//         ...form,
//         Id: editingProduct?.Id,
//       });
//
//       setBleStatus({ state: 'success', message: 'Success' });
//       setTimeout(() => {
//         setModalOpen(false);
//         setBleStatus(null);
//         loadProducts();
//       }, 800);
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.message || 'Failed',
//       });
//     }
//   };
//
//   // /** Send All — selected only, one by one */
//   // const BLE_GAP_MS = 2000;
//   // const MAX_ATTEMPTS_PER_DEVICE = 3; // 1st try + 2 retries, then close
//
//   // const handleSendSelected = async () => {
//   //   // selectedIds is an array — use includes, not .has()
//   //   const queue = products.filter((p) => selectedIds.includes(idOf(p)));
//   //
//   //   if (!queue.length) {
//   //     alert('Select at least one product');
//   //     return;
//   //   }
//   //
//   //   setSending(true);
//   //   let ok = 0;
//   //   let fail = 0;
//   //
//   //   try {
//   //     for (let i = 0; i < queue.length; i++) {
//   //       const product = queue[i];
//   //       const form = productToForm(product);
//   //       const tokenLabel = form.buffet_id || form.displayId || product.displayId;
//   //
//   //       let sent = false;
//   //       let lastErr = null;
//   //
//   //       for (let attempt = 1; attempt <= MAX_ATTEMPTS_PER_DEVICE; attempt++) {
//   //         setBleStatus({
//   //           state: 'sending',
//   //           message:
//   //               attempt === 1
//   //                   ? `Sending ${i + 1}/${queue.length}: ${tokenLabel}`
//   //                   : `Retry ${attempt - 1}/2 — ${tokenLabel}`,
//   //         });
//   //
//   //         try {
//   //           await sendBleHex(form);
//   //           sent = true;
//   //           ok += 1;
//   //           setBleStatus({
//   //             state: 'success',
//   //             message: `Sent ${tokenLabel}`,
//   //           });
//   //           break;
//   //         } catch (err) {
//   //           lastErr = err;
//   //           console.error(`${tokenLabel} attempt ${attempt}:`, err);
//   //
//   //           if (attempt < MAX_ATTEMPTS_PER_DEVICE) {
//   //             setBleStatus({
//   //               state: 'sending',
//   //               message: `Failed ${tokenLabel}, retry ${attempt}/2…`,
//   //             });
//   //             await new Promise((r) => setTimeout(r, 1500));
//   //           }
//   //         }
//   //       }
//   //
//   //       if (!sent) {
//   //         fail += 1;
//   //         setBleStatus({
//   //           state: 'failed',
//   //           message:
//   //               lastErr?.message ||
//   //               `${tokenLabel} failed after ${MAX_ATTEMPTS_PER_DEVICE} attempts`,
//   //         });
//   //       }
//   //
//   //       if (i < queue.length - 1) {
//   //         await new Promise((r) => setTimeout(r, BLE_GAP_MS));
//   //       }
//   //     }
//   //
//   //     setBleStatus({
//   //       state: fail ? 'failed' : 'success',
//   //       message: `Done: ${ok} ok, ${fail} failed`,
//   //     });
//   //     await loadProducts();
//   //   } finally {
//   //     setSending(false);
//   //   }
//   // };
//
//
//   const BLE_GAP_MS = 2000;
//   const MAX_ATTEMPTS_PER_DEVICE = 3; // tries per device inside a cycle
//
//   const handleSendSelected = async () => {
//     let queue = products.filter((p) => selectedIds.includes(idOf(p)));
//     if (!queue.length) {
//       alert('Select at least one product');
//       return;
//     }
//
//     setSending(true);
//     stopRef.current = false;
//
//     let totalOk = 0;
//
//     const sendOne = async (product, cycle, index, total) => {
//       const form = productToForm(product);
//       const label =
//           form.buffet_id || form.displayId || product.displayId || idOf(product);
//
//       for (let attempt = 1; attempt <= MAX_ATTEMPTS_PER_DEVICE; attempt++) {
//         if (stopRef.current) return false;
//
//         setBleStatus({
//           state: 'sending',
//           message: `Cycle ${cycle} · ${index + 1}/${total}: ${label}${
//               attempt > 1 ? ` (try ${attempt})` : ''
//           }`,
//         });
//
//         try {
//           await sendBleHex(form);
//           totalOk += 1;
//           setBleStatus({ state: 'success', message: `Sent ${label}` });
//           return true;
//         } catch (err) {
//           console.error(`[SendAll] cycle${cycle} ${label}`, err);
//           if (attempt < MAX_ATTEMPTS_PER_DEVICE) {
//             await new Promise((r) => setTimeout(r, 1500));
//           } else {
//             setBleStatus({
//               state: 'failed',
//               message: err?.message || `${label} failed`,
//             });
//           }
//         }
//       }
//       return false;
//     };
//
//     try {
//       // ----- Cycle 1: all selected -----
//       const failed = [];
//       for (let i = 0; i < queue.length; i++) {
//         if (stopRef.current) break;
//         const ok = await sendOne(queue[i], 1, i, queue.length);
//         if (!ok) failed.push(queue[i]);
//         if (i < queue.length - 1 && !stopRef.current) {
//           await new Promise((r) => setTimeout(r, BLE_GAP_MS));
//         }
//       }
//
//       // ----- Cycle 2: only failed -----
//       if (failed.length && !stopRef.current) {
//         setBleStatus({
//           state: 'sending',
//           message: `${failed.length} failed — auto retry (cycle 2)…`,
//         });
//         await new Promise((r) => setTimeout(r, 2000));
//
//         const stillFailed = [];
//         for (let i = 0; i < failed.length; i++) {
//           if (stopRef.current) break;
//           const ok = await sendOne(failed[i], 2, i, failed.length);
//           if (!ok) stillFailed.push(failed[i]);
//           if (i < failed.length - 1 && !stopRef.current) {
//             await new Promise((r) => setTimeout(r, BLE_GAP_MS));
//           }
//         }
//
//         setBleStatus({
//           state: stillFailed.length ? 'failed' : 'success',
//           message: stillFailed.length
//               ? `Done — ${totalOk} ok, ${stillFailed.length} still failed`
//               : `✓ All done (${totalOk} sent)`,
//         });
//       } else if (!stopRef.current) {
//         setBleStatus({
//           state: 'success',
//           message: `✓ All done (${totalOk} sent)`,
//         });
//       } else {
//         setBleStatus({
//           state: 'failed',
//           message: `Stopped — ${totalOk} ok, ${failed.length} left`,
//         });
//       }
//
//       await loadProducts();
//     } finally {
//       setSending(false);
//     }
//   };
//
//   const handleStopSending = () => {
//     stopRef.current = true;
//     setBleStatus({ state: 'failed', message: 'Stopping after current…' });
//   };
//
//   const handleFormatSave = (payload) => {
//     console.log('Format settings:', payload);
//     alert('Format saved! (API next)');
//     setFormatOpen(false);
//   };
//
//   const getStatus = (status) => {
//     if (status === 'success') {
//       return <span className="status success">✓ Success</span>;
//     }
//     if (status === 'failed') {
//       return <span className="status failed">✗ Failed</span>;
//     }
//     return <span className="status pending">⏳ Pending</span>;
//   };
//
//   const days = [
//     'Any Day',
//     ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`),
//   ];
//
//   return (
//     <div className="app">
//       {loading && (
//         <div className="loader-overlay">
//           <div className="spinner"></div>
//         </div>
//       )}
//
//       {/*<div className="top-bar">*/}
//       {/*  <div className="top-bar-left">*/}
//       {/*    <img*/}
//       {/*        src="/logo.png"*/}
//       {/*        alt="Logo"*/}
//       {/*        className="app-logo"*/}
//       {/*    />*/}
//       {/*    <span className="app-title">E-Paper</span>*/}
//       {/*  </div>*/}
//
//       {/*  <div*/}
//       {/*      className={`menu-wrap ${menuOpen ? 'open' : ''}`}*/}
//       {/*      onClick={(e) => e.stopPropagation()}*/}
//       {/*  >*/}
//       {/*    <button*/}
//       {/*        type="button"*/}
//       {/*        className="menu-btn"*/}
//       {/*        onClick={() => setMenuOpen(!menuOpen)}*/}
//       {/*    >*/}
//       {/*      ☰*/}
//       {/*    </button>*/}
//       {/*    <div className="menu-dropdown">*/}
//       {/*      <button type="button" onClick={() => { setMenuOpen(false); setWifiOpen(true); }}>*/}
//       {/*        Add WiFi*/}
//       {/*      </button>*/}
//       {/*    </div>*/}
//       {/*  </div>*/}
//       {/*</div>*/}
//
//
//       <div className="top-bar">
//         <div className="top-bar-left">
//           <img src="/logo.png" alt="Logo" className="app-logo" />
//           {/*<span className="app-title">E-Paper</span>*/}
//
//           {/* Pi WiFi status — polled via GET /api/wifi/status */}
//           <div
//               className={
//                   'wifi-indicator ' +
//                   (wifiConnected === true
//                       ? 'wifi-on'
//                       : wifiConnected === false
//                           ? 'wifi-off'
//                           : 'wifi-unknown')
//               }
//               title={
//                 wifiConnected
//                     ? `Connected${wifiMeta?.ssid ? ': ' + wifiMeta.ssid : ''}${
//                         wifiMeta?.ip ? ' (' + wifiMeta.ip + ')' : ''
//                     }`
//                     : 'WiFi disconnected'
//               }
//           >
//             <span className="wifi-dot" />
//             <span className="wifi-label">
//         {wifiConnected === true
//             ? wifiMeta?.ssid
//                 ? `WiFi: ${wifiMeta.ssid}`
//                 : 'WiFi connected'
//             : wifiConnected === false
//                 ? 'WiFi offline'
//                 : 'WiFi…'}
//       </span>
//           </div>
//         </div>
//
//         <div
//             className={`menu-wrap ${menuOpen ? 'open' : ''}`}
//             onClick={(e) => e.stopPropagation()}
//         >
//           <button
//               type="button"
//               className="menu-btn"
//               onClick={() => setMenuOpen(!menuOpen)}
//               aria-label="Menu"
//           >
//             ☰
//           </button>
//           <div className="menu-dropdown">
//             <button
//                 type="button"
//                 onClick={() => {
//                   setMenuOpen(false);
//                   setWifiOpen(true);
//                 }}
//             >
//               Add WiFi
//             </button>
//           </div>
//         </div>
//       </div>
//
//       <div className="filters">
//         <label>
//           Day:
//           <select
//             value={filterDay}
//             onChange={(e) => setFilterDay(e.target.value)}
//           >
//             <option value="">All</option>
//             {days.map((d) => (
//               <option key={d} value={d}>
//                 {d}
//               </option>
//             ))}
//           </select>
//         </label>
//
//         <label>
//           Meal:
//           <select
//             value={filterMeal}
//             onChange={(e) => setFilterMeal(e.target.value)}
//           >
//             <option value="">All</option>
//             <option value="Breakfast">Breakfast</option>
//             <option value="Lunch">Lunch</option>
//             <option value="Dinner">Dinner</option>
//             <option value="Snack">Snack</option>
//           </select>
//         </label>
//
//         <label>
//           Display Size:
//           <select
//             value={displaySize}
//             onChange={(e) => setDisplaySize(e.target.value)}
//           >
//             <option value="3.52">3.52 Inch</option>
//             <option value="2.9">2.9 Inch</option>
//           </select>
//         </label>
//
//         <button type="button" className="btn primary">
//           Master Database
//         </button>
//         <button
//           type="button"
//           className="btn primary"
//           onClick={handleDeleteSelected}
//           disabled={sending}
//         >
//           Delete
//         </button>
//
//         {!sending ? (
//             <button
//                 type="button"
//                 className="btn danger"
//                 onClick={() => {
//                   // alert(`Send All\nselected: ${selectedIds.length}\nids: ${selectedIds.join(', ') || '(none)'}`);
//                   handleSendSelected();
//                 }}
//             >
//               Send All
//             </button>
//         ) : (
//             <button
//                 type="button"
//                 className="btn warning"
//                 onClick={handleStopSending}
//             >
//               Stop Sending
//             </button>
//         )}
//
//         <button
//           type="button"
//           className="btn success"
//           onClick={() => setFormatOpen(true)}
//           disabled={sending}
//         >
//           Make Format
//         </button>
//
//         <button
//             type="button"
//             className="btn primary"
//             onClick={() => setTokenOpen(true)}
//             disabled={sending}
//         >
//           Add Token
//         </button>
//
//         <button
//             type="button"
//             className="btn success"
//             onClick={() => excelInputRef.current?.click()}
//             disabled={sending || importing}
//         >
//           {importing ? 'Importing…' : 'Upload Excel'}
//         </button>
//
//         <button
//             type="button"
//             className="btn success"
//             onClick={handleExcelExport}
//             disabled={sending || importing}
//         >
//           Export Excel
//         </button>
//         <input
//             ref={excelInputRef}
//             type="file"
//             accept=".xlsx,.xls,.csv"
//             style={{ display: 'none' }}
//             onChange={handleExcelUpload}
//         />
//
//       </div>
//
//       {bleStatus && (
//         <div className={`ble-status-bar ble-${bleStatus.state}`}>
//           {bleStatus.state === 'sending' &&
//             `⏳ ${bleStatus.message || 'Sending…'}`}
//           {bleStatus.state === 'success' &&
//             `✓ ${bleStatus.message || 'Success'}`}
//           {bleStatus.state === 'failed' && `✗ ${bleStatus.message || 'Failed'}`}
//         </div>
//       )}
//
//       <div className="table-wrap desktop-only">
//         {filtered.length === 0 ? (
//           <div className="empty">
//             <p>No products found</p>
//             <button type="button" className="btn primary" onClick={loadProducts}>
//               Refresh
//             </button>
//           </div>
//         ) : (
//           <table>
//             <thead>
//               <tr>
//                 <th>
//                   <input
//                     type="checkbox"
//                     checked={allFilteredSelected}
//                     onChange={toggleSelectAll}
//                     disabled={sending}
//                   />
//                 </th>
//                 <th>STATUS</th>
//                 <th>PRODUCT ID</th>
//                 <th>NAME</th>
//                 <th>DAY</th>
//                 <th>MEAL</th>
//                 <th>CALORIES</th>
//                 <th>CONTENTS/ALLERGENS</th>
//                 <th>DESCRIPTION</th>
//               </tr>
//             </thead>
//             <tbody>
//               {filtered.map((p) => (
//                 <tr key={idOf(p)} onClick={() => openEdit(p)}>
//                   <td onClick={(e) => e.stopPropagation()}>
//                     <input
//                       type="checkbox"
//                       checked={selectedIds.includes(idOf(p))}
//                       onChange={() => toggleSelect(idOf(p))}
//                       disabled={sending}
//                     />
//                   </td>
//                   <td>{getStatus(p.send_status)}</td>
//                   <td>{p.displayId || '-'}</td>
//                   <td>{p.itemName || '-'}</td>
//                   <td>{p.day || '-'}</td>
//                   <td>{p.meal || '-'}</td>
//                   <td>{p.calories || '-'}</td>
//                   <td>{p.contents || '-'}</td>
//                   <td>{p.description || '-'}</td>
//                 </tr>
//               ))}
//             </tbody>
//           </table>
//         )}
//       </div>
//
//       <div className="card-list mobile-only">
//         {filtered.length === 0 ? (
//             <div className="empty">
//               <p>No products found</p>
//               <button type="button" className="btn primary" onClick={loadProducts}>
//                 Refresh
//               </button>
//             </div>
//         ) : (
//             <>
//               {/* Select all — mobile */}
//               <div className="mobile-select-all">
//                 <label onClick={(e) => e.stopPropagation()}>
//                   <input
//                       type="checkbox"
//                       checked={allFilteredSelected}
//                       onChange={toggleSelectAll}
//                       disabled={sending}
//                   />
//                   <span>
//             Select all (
//                     {
//                       selectedIds.filter((id) =>
//                           filtered.some((p) => idOf(p) === id)
//                       ).length
//                     }
//                     /{filtered.length})
//           </span>
//                 </label>
//               </div>
//
//               {filtered.map((p) => (
//                   <div
//                       key={idOf(p)}
//                       className="product-card"
//                       onClick={() => openEdit(p)}
//                   >
//                     <div className="card-top">
//                       <label
//                           className="card-check"
//                           onClick={(e) => e.stopPropagation()}
//                       >
//                         <input
//                             type="checkbox"
//                             checked={selectedIds.includes(idOf(p))}
//                             onChange={() => toggleSelect(idOf(p))}
//                             disabled={sending}
//                         />
//                       </label>
//                       <div className="card-id">{p.displayId || '-'}</div>
//                       <div className="card-status">{getStatus(p.send_status)}</div>
//                     </div>
//                     <div className="card-body">
//                       <div className="card-row">
//                         <span className="card-label">Name:</span>
//                         <span className="card-value">{p.itemName || '-'}</span>
//                       </div>
//                       <div className="card-row">
//                         <span className="card-label">Description:</span>
//                         <span className="card-value">{p.description || '-'}</span>
//                       </div>
//                       <div className="card-row multi">
//                         <div className="card-field">
//                           <span className="card-label">Day:</span>
//                           <span className="card-value chip">{p.day || '-'}</span>
//                         </div>
//                         <div className="card-field">
//                           <span className="card-label">Meal:</span>
//                           <span className="card-value chip">{p.meal || '-'}</span>
//                         </div>
//                         <div className="card-field">
//                           <span className="card-label">Calories:</span>
//                           <span className="card-value chip cal">
//                   {p.calories ? `${p.calories} kcal` : '-'}
//                 </span>
//                         </div>
//                       </div>
//                       <div className="card-row">
//                         <span className="card-label">Allergen:</span>
//                         <span className="card-value">{p.contents || '-'}</span>
//                       </div>
//                     </div>
//                   </div>
//               ))}
//             </>
//         )}
//       </div>
//
//       <TokenImageModal
//           open={modalOpen}
//           onClose={() => { setModalOpen(false); setBleStatus(null); }}
//           product={editingProduct}
//           onSave={handleSave}
//           displaySize={displaySize}
//           bleStatus={bleStatus}
//       />
//
//       <MakeFormatModal
//         open={formatOpen}
//         onClose={() => setFormatOpen(false)}
//         onSave={handleFormatSave}
//       />
//
//       <AddTokenModal
//         open={tokenOpen}
//         onClose={() => setTokenOpen(false)}
//         onDone={loadProducts}
//       />
//
//       {/*<WifiModal*/}
//       {/*    open={wifiOpen}*/}
//       {/*    onClose={() => !wifiSending && setWifiOpen(false)}*/}
//       {/*    onSubmit={handleWifiSubmit}*/}
//       {/*    sending={wifiSending}*/}
//       {/*/>*/}
//
//       <WifiModal
//           open={wifiOpen}
//           onClose={() => {
//             if (!wifiSending) setWifiOpen(false);
//           }}
//           onSubmit={handleWifiSubmit}
//           sending={wifiSending}
//       />
//
//     </div>
//   );
// }
//
// export default App;


// import { useEffect, useState, useRef } from 'react';
// import {
//   getProducts,
//   createProduct,
//   updateProduct,
//   deleteProduct,
// } from './services/api';
// import { generateImageAndHex } from './utils/imageHex';
// import TokenImageModal from './components/TokenImageModal';
// import AddTokenModal from './components/AddTokenModal';
// import axios from 'axios';
// import './App.css';
// import WifiModal from './components/WifiModal.jsx';
// import { loadFormat, saveFormat } from './formatConfig';
//
// const API = import.meta.env.VITE_API_URL || '';
//
// function parseContents(str) {
//   if (!str) return [];
//   if (Array.isArray(str)) {
//     return str.map((s) => String(s).trim().toUpperCase()).filter(Boolean);
//   }
//   return String(str)
//       .split(/[,;|]/)
//       .map((s) => s.trim().toUpperCase())
//       .filter(Boolean);
// }
//
// /** Always compare IDs as strings (avoids 1 !== "1") */
// function idOf(p) {
//   if (p == null) return '';
//   if (typeof p === 'object') return String(p.Id ?? p.id ?? '');
//   return String(p);
// }
//
// function productToForm(p) {
//   return {
//     Id: p.Id ?? p.id,
//     buffet_id: p.displayId || p.display_id || '',
//     displayId: p.displayId || p.display_id || '',
//     name: p.itemName || p.item_name || p.name || '',
//     itemName: p.itemName || p.item_name || '',
//     description: p.description || '',
//     calories:
//         p.calories != null && p.calories !== '' ? String(p.calories) : '',
//     calories_unit: p.calories_unit || 'kcal',
//     contents: p.contents || '',
//     allergens: parseContents(p.contents),
//     day: p.day || '',
//     meal: p.meal || '',
//   };
// }
//
// function App() {
//   const [products, setProducts] = useState([]);
//   const [loading, setLoading] = useState(true);
//   const [menuOpen, setMenuOpen] = useState(false);
//   const [selectedIds, setSelectedIds] = useState([]);
//   const [filterDay, setFilterDay] = useState('');
//   const [filterMeal, setFilterMeal] = useState('');
//   const [displaySize, setDisplaySize] = useState('3.52');
//   const [autoUpdate, setAutoUpdate] = useState(false);
//   const [sending, setSending] = useState(false);
//   const [modalOpen, setModalOpen] = useState(false);
//   const [editingProduct, setEditingProduct] = useState(null);
//
//   const [formatOpen, setFormatOpen] = useState(false);
//   const [format, setFormat] = useState(() => loadFormat());
//
//   const [tokenOpen, setTokenOpen] = useState(false);
//   const [bleStatus, setBleStatus] = useState(null);
//
//   const excelInputRef = useRef(null);
//   const [importing, setImporting] = useState(false);
//
//   const [wifiOpen, setWifiOpen] = useState(false);
//   const [wifiSending, setWifiSending] = useState(false);
//   const [wifiConnected, setWifiConnected] = useState(null);
//   const [wifiMeta, setWifiMeta] = useState({ ssid: null, ip: null });
//   const wifiPollRef = useRef(null);
//
//   const stopRef = useRef(false);
//
//   const loadProducts = async () => {
//     try {
//       setLoading(true);
//       const res = await getProducts();
//       setProducts(res.data.data || []);
//     } catch (err) {
//       console.error(err);
//     } finally {
//       setLoading(false);
//     }
//   };
//
//
//   const fetchWifiStatus = async () => {
//     try {
//       const res = await axios.get(`${API}/api/wifi/status`, { timeout: 8000 });
//       const d = res.data || {};
//       setWifiConnected(Boolean(d.connected));
//       setWifiMeta({ ssid: d.ssid || null, ip: d.ip || null });
//       return Boolean(d.connected);
//     } catch {
//       setWifiConnected(false);
//       return false;
//     }
//   };
//
//   const stopWifiPoll = () => {
//     if (wifiPollRef.current) {
//       clearInterval(wifiPollRef.current);
//       wifiPollRef.current = null;
//     }
//   };
//
//   /** After credentials sent: check a few times, then stop */
//   const watchWifiAfterSend = () => {
//     stopWifiPoll();
//     let n = 0;
//     const max = 12; // ~12 × 3s ≈ 36s max
//
//     wifiPollRef.current = setInterval(async () => {
//       n += 1;
//       const ok = await fetchWifiStatus();
//       if (ok || n >= max) {
//         stopWifiPoll();
//       }
//     }, 3000);
//   };
//
// // Only once when app opens
//   useEffect(() => {
//     fetchWifiStatus();
//     return () => stopWifiPoll();
//   }, []);
//
//   const handleWifiSubmit = async ({ ssid, password }) => {
//     try {
//       setWifiSending(true);
//
//       const res = await axios.post(
//           `${API}/api/wifi`,
//           { ssid, password },
//           { timeout: 15000 }
//       );
//
//       if (!res.data?.success) {
//         throw new Error(res.data?.error || res.data?.message || 'WiFi send failed');
//       }
//
//       setBleStatus({
//         state: 'success',
//         message: 'WiFi credentials sent successfully',
//       });
//       setWifiOpen(false);
//
//       // status only while connection may change
//       await fetchWifiStatus();
//       watchWifiAfterSend();
//     } catch (err) {
//       console.error('WiFi send error:', err);
//       setBleStatus({
//         state: 'failed',
//         message:
//             err.response?.data?.error || err.message || 'WiFi failed',
//       });
//     } finally {
//       setWifiSending(false);
//     }
//   };
//
//   useEffect(() => {
//     loadProducts();
//   }, []);
//
//   useEffect(() => {
//     const close = () => setMenuOpen(false);
//     document.addEventListener('click', close);
//     return () => document.removeEventListener('click', close);
//   }, []);
//
//   const filtered = products.filter((p) => {
//     if (filterDay && (p.day || '') !== filterDay) return false;
//     if (filterMeal && (p.meal || '') !== filterMeal) return false;
//     return true;
//   });
//
//   const allFilteredSelected =
//       filtered.length > 0 &&
//       filtered.every((p) => selectedIds.includes(idOf(p)));
//
//   const toggleSelectAll = (e) => {
//     if (e.target.checked) {
//       setSelectedIds(filtered.map((p) => idOf(p)));
//     } else {
//       setSelectedIds([]);
//     }
//   };
//
//   const toggleSelect = (id) => {
//     const sid = idOf(id);
//     setSelectedIds((prev) =>
//         prev.includes(sid) ? prev.filter((x) => x !== sid) : [...prev, sid]
//     );
//   };
//
//
//   const handleDeleteSelected = async () => {
//     if (!selectedIds.length) return alert('Please select items to delete');
//     if (!window.confirm('Delete all selected items?')) return;
//     for (const id of selectedIds) {
//       await deleteProduct(id);
//     }
//     setSelectedIds([]);
//     loadProducts();
//   };
//
//   const openEdit = (product) => {
//     if (sending) return;
//     setEditingProduct(product);
//     setModalOpen(true);
//     setBleStatus(null);
//   };
//
//   const handleExcelExport = async () => {
//     try {
//       setBleStatus({ state: 'sending', message: 'Exporting Excel…' });
//
//       const res = await axios.get(`${API}/api/products/export-excel`, {
//         responseType: 'blob',
//         timeout: 120000,
//       });
//
//       const blob = new Blob([res.data], {
//         type:
//             res.headers['content-type'] ||
//             'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
//       });
//
//       const url = window.URL.createObjectURL(blob);
//       const a = document.createElement('a');
//       a.href = url;
//       a.download = `products_${new Date().toISOString().slice(0, 10)}.xlsx`;
//       document.body.appendChild(a);
//       a.click();
//       a.remove();
//       window.URL.revokeObjectURL(url);
//
//       setBleStatus({ state: 'success', message: 'Excel downloaded' });
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.response?.data?.error || err.message || 'Export failed',
//       });
//     }
//   };
//
//   const handleExcelUpload = async (e) => {
//     const file = e.target.files?.[0];
//     e.target.value = ''; // allow same file again
//     if (!file) return;
//
//     const formData = new FormData();
//     formData.append('file', file);
//
//     setImporting(true);
//     setBleStatus({ state: 'sending', message: `Importing ${file.name}…` });
//
//     try {
//       const res = await axios.post(`${API}/api/products/import-excel`, formData, {
//         headers: { 'Content-Type': 'multipart/form-data' },
//         timeout: 120000,
//       });
//
//       const d = res.data || {};
//       if (!d.success) {
//         throw new Error(d.error || 'Import failed');
//       }
//
//       setBleStatus({
//         state: 'success',
//         message: `Imported ${d.inserted || 0} new, updated ${d.updated || 0}`,
//       });
//       await loadProducts();
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.response?.data?.error || err.message || 'Import failed',
//       });
//     } finally {
//       setImporting(false);
//     }
//   };
//
//   /**
//    * One POST = full BLE transfer (no status polling).
//    */
//   const sendBleHex = async (form) => {
//     const tokenId = (form.buffet_id || form.displayId || '').trim();
//     if (!tokenId) {
//       throw new Error('Token / buffet id required (e.g. TS1)');
//     }
//
//     const allergens = form.allergens?.length
//         ? form.allergens.map((a) => String(a).trim().toUpperCase())
//         : parseContents(form.contents);
//
//     const { hex, length } = await generateImageAndHex(
//         {
//           name: form.name || form.itemName || '',
//           itemName: form.name || form.itemName || '',
//           description: form.description || '',
//           calories: form.calories || '',
//           // calories_unit: form.calories_unit || 'kcal',
//           calories_unit: form.calories_unit || 'gm',
//           contents: form.contents || allergens.join(', '),
//           allergens,
//         },
//         { displaySize: displaySize || '3.52' }
//     );
//
//     if (
//         !hex?.startsWith('start#') ||
//         !hex?.endsWith('#end') ||
//         !hex.includes('2A')
//     ) {
//       throw new Error(`BAD HEX length=${hex?.length}`);
//     }
//     if (displaySize === '3.52' && length !== 43212) {
//       throw new Error(`BAD LENGTH ${length} (expected 43212)`);
//     }
//
//     const res = await axios.post(
//         `${API}/api/ble/send-hex`,
//         {
//           token_id: tokenId,
//           hex_data: hex,
//           product_id: form.Id || editingProduct?.Id || null,
//         },
//         { timeout: 180000 }
//     );
//
//     if (!res.data?.success) {
//       throw new Error(
//           res.data?.error || res.data?.message || 'BLE send failed'
//       );
//     }
//     return res.data;
//   };
//
//   /** Modal save / save+send */
//   const handleSave = async (form, sendAlso = false) => {
//     try {
//       const payload = {
//         display_id: form.buffet_id,
//         item_name: form.name,
//         day: form.day,
//         meal: form.meal,
//         calories: form.calories,
//         contents: form.contents,
//         description: form.description,
//       };
//
//       if (editingProduct) {
//         await updateProduct(editingProduct.Id, payload);
//       } else {
//         await createProduct(payload);
//       }
//
//       if (!sendAlso) {
//         setModalOpen(false);
//         loadProducts();
//         return;
//       }
//
//       setBleStatus({ state: 'sending', message: 'Sending…' });
//
//       await sendBleHex({
//         ...form,
//         Id: editingProduct?.Id,
//       });
//
//       setBleStatus({ state: 'success', message: 'Success' });
//       setTimeout(() => {
//         setModalOpen(false);
//         setBleStatus(null);
//         loadProducts();
//       }, 800);
//     } catch (err) {
//       console.error(err);
//       setBleStatus({
//         state: 'failed',
//         message: err.message || 'Failed',
//       });
//     }
//   };
//
//
//   const BLE_GAP_MS = 2000;
//   const MAX_ATTEMPTS_PER_DEVICE = 3; // tries per device inside a cycle
//
//   const handleSendSelected = async () => {
//     let queue = products.filter((p) => selectedIds.includes(idOf(p)));
//     if (!queue.length) {
//       alert('Select at least one product');
//       return;
//     }
//
//     setSending(true);
//     stopRef.current = false;
//
//     let totalOk = 0;
//
//     const sendOne = async (product, cycle, index, total) => {
//       const form = productToForm(product);
//       const label =
//           form.buffet_id || form.displayId || product.displayId || idOf(product);
//
//       for (let attempt = 1; attempt <= MAX_ATTEMPTS_PER_DEVICE; attempt++) {
//         if (stopRef.current) return false;
//
//         setBleStatus({
//           state: 'sending',
//           message: `Cycle ${cycle} · ${index + 1}/${total}: ${label}${
//               attempt > 1 ? ` (try ${attempt})` : ''
//           }`,
//         });
//
//         try {
//           await sendBleHex(form);
//           totalOk += 1;
//           setBleStatus({ state: 'success', message: `Sent ${label}` });
//           return true;
//         } catch (err) {
//           console.error(`[SendAll] cycle${cycle} ${label}`, err);
//           if (attempt < MAX_ATTEMPTS_PER_DEVICE) {
//             await new Promise((r) => setTimeout(r, 1500));
//           } else {
//             setBleStatus({
//               state: 'failed',
//               message: err?.message || `${label} failed`,
//             });
//           }
//         }
//       }
//       return false;
//     };
//
//     try {
//       // ----- Cycle 1: all selected -----
//       const failed = [];
//       for (let i = 0; i < queue.length; i++) {
//         if (stopRef.current) break;
//         const ok = await sendOne(queue[i], 1, i, queue.length);
//         if (!ok) failed.push(queue[i]);
//         if (i < queue.length - 1 && !stopRef.current) {
//           await new Promise((r) => setTimeout(r, BLE_GAP_MS));
//         }
//       }
//
//       // ----- Cycle 2: only failed -----
//       if (failed.length && !stopRef.current) {
//         setBleStatus({
//           state: 'sending',
//           message: `${failed.length} failed — auto retry (cycle 2)…`,
//         });
//         await new Promise((r) => setTimeout(r, 2000));
//
//         const stillFailed = [];
//         for (let i = 0; i < failed.length; i++) {
//           if (stopRef.current) break;
//           const ok = await sendOne(failed[i], 2, i, failed.length);
//           if (!ok) stillFailed.push(failed[i]);
//           if (i < failed.length - 1 && !stopRef.current) {
//             await new Promise((r) => setTimeout(r, BLE_GAP_MS));
//           }
//         }
//
//         setBleStatus({
//           state: stillFailed.length ? 'failed' : 'success',
//           message: stillFailed.length
//               ? `Done — ${totalOk} ok, ${stillFailed.length} still failed`
//               : `✓ All done (${totalOk} sent)`,
//         });
//       } else if (!stopRef.current) {
//         setBleStatus({
//           state: 'success',
//           message: `✓ All done (${totalOk} sent)`,
//         });
//       } else {
//         setBleStatus({
//           state: 'failed',
//           message: `Stopped — ${totalOk} ok, ${failed.length} left`,
//         });
//       }
//
//       await loadProducts();
//     } finally {
//       setSending(false);
//     }
//   };
//
//   const handleStopSending = () => {
//     stopRef.current = true;
//     setBleStatus({ state: 'failed', message: 'Stopping after current…' });
//   };
//
//   // const handleFormatSave = (payload) => {
//   //   console.log('Format settings:', payload);
//   //   alert('Format saved! (API next)');
//   //   setFormatOpen(false);
//   // };
//
//   function openFormatDialog() {
//     setFormat(loadFormat());
//     setFormatOpen(true);
//   }
//
//   function handleFormatSave() {
//     setFormat(saveFormat(format));
//     setFormatOpen(false);
//   }
//
//   const getStatus = (status) => {
//     if (status === 'success') {
//       return <span className="status success">✓ Success</span>;
//     }
//     if (status === 'failed') {
//       return <span className="status failed">✗ Failed</span>;
//     }
//     return <span className="status pending">⏳ Pending</span>;
//   };
//
//   const days = [
//     'Any Day',
//     ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`),
//   ];
//
//   return (
//       <div className="app">
//         {loading && (
//             <div className="loader-overlay">
//               <div className="spinner"></div>
//             </div>
//         )}
//
//         <div className="top-bar">
//           <div className="top-bar-left">
//             <img src="/logo.png" alt="Logo" className="app-logo" />
//             {/*<span className="app-title">E-Paper</span>*/}
//
//             {/* Pi WiFi status — polled via GET /api/wifi/status */}
//             <div
//                 className={
//                     'wifi-indicator ' +
//                     (wifiConnected === true
//                         ? 'wifi-on'
//                         : wifiConnected === false
//                             ? 'wifi-off'
//                             : 'wifi-unknown')
//                 }
//                 title={
//                   wifiConnected
//                       ? `Connected${wifiMeta?.ssid ? ': ' + wifiMeta.ssid : ''}${
//                           wifiMeta?.ip ? ' (' + wifiMeta.ip + ')' : ''
//                       }`
//                       : 'WiFi disconnected'
//                 }
//             >
//               <span className="wifi-dot" />
//               <span className="wifi-label">
//         {wifiConnected === true
//             ? wifiMeta?.ssid
//                 ? `WiFi: ${wifiMeta.ssid}`
//                 : 'WiFi connected'
//             : wifiConnected === false
//                 ? 'WiFi offline'
//                 : 'WiFi…'}
//       </span>
//             </div>
//           </div>
//
//           <div
//               className={`menu-wrap ${menuOpen ? 'open' : ''}`}
//               onClick={(e) => e.stopPropagation()}
//           >
//             <button
//                 type="button"
//                 className="menu-btn"
//                 onClick={() => setMenuOpen(!menuOpen)}
//                 aria-label="Menu"
//             >
//               ☰
//             </button>
//             <div className="menu-dropdown">
//               <button
//                   type="button"
//                   onClick={() => {
//                     setMenuOpen(false);
//                     setWifiOpen(true);
//                   }}
//               >
//                 Add WiFi
//               </button>
//             </div>
//           </div>
//         </div>
//
//         <div className="filters">
//           <label>
//             Day:
//             <select
//                 value={filterDay}
//                 onChange={(e) => setFilterDay(e.target.value)}
//             >
//               <option value="">All</option>
//               {days.map((d) => (
//                   <option key={d} value={d}>
//                     {d}
//                   </option>
//               ))}
//             </select>
//           </label>
//
//           <label>
//             Meal:
//             <select
//                 value={filterMeal}
//                 onChange={(e) => setFilterMeal(e.target.value)}
//             >
//               <option value="">All</option>
//               <option value="Breakfast">Breakfast</option>
//               <option value="Lunch">Lunch</option>
//               <option value="Dinner">Dinner</option>
//               <option value="Snack">Snack</option>
//             </select>
//           </label>
//
//           <label>
//             Display Size:
//             <select
//                 value={displaySize}
//                 onChange={(e) => setDisplaySize(e.target.value)}
//             >
//               <option value="3.52">3.52 Inch</option>
//               <option value="2.9">2.9 Inch</option>
//             </select>
//           </label>
//
//           <button type="button" className="btn primary">
//             Master Database
//           </button>
//           <button
//               type="button"
//               className="btn primary"
//               onClick={handleDeleteSelected}
//               disabled={sending}
//           >
//             Delete
//           </button>
//
//           {!sending ? (
//               <button
//                   type="button"
//                   className="btn danger"
//                   onClick={() => {
//                     // alert(`Send All\nselected: ${selectedIds.length}\nids: ${selectedIds.join(', ') || '(none)'}`);
//                     handleSendSelected();
//                   }}
//               >
//                 Send All
//               </button>
//           ) : (
//               <button
//                   type="button"
//                   className="btn warning"
//                   onClick={handleStopSending}
//               >
//                 Stop Sending
//               </button>
//           )}
//
//           <button
//               type="button"
//               className="btn success"
//               onClick={() => openFormatDialog(true)}
//               disabled={sending}
//           >
//             Make Format
//           </button>
//
//           <button
//               type="button"
//               className="btn primary"
//               onClick={() => setTokenOpen(true)}
//               disabled={sending}
//           >
//             Add Token
//           </button>
//
//           <button
//               type="button"
//               className="btn success"
//               onClick={() => excelInputRef.current?.click()}
//               disabled={sending || importing}
//           >
//             {importing ? 'Importing…' : 'Upload Excel'}
//           </button>
//
//           <button
//               type="button"
//               className="btn success"
//               onClick={handleExcelExport}
//               disabled={sending || importing}
//           >
//             Export Excel
//           </button>
//           <input
//               ref={excelInputRef}
//               type="file"
//               accept=".xlsx,.xls,.csv"
//               style={{ display: 'none' }}
//               onChange={handleExcelUpload}
//           />
//
//         </div>
//
//         {bleStatus && (
//             <div className={`ble-status-bar ble-${bleStatus.state}`}>
//               {bleStatus.state === 'sending' &&
//                   `⏳ ${bleStatus.message || 'Sending…'}`}
//               {bleStatus.state === 'success' &&
//                   `✓ ${bleStatus.message || 'Success'}`}
//               {bleStatus.state === 'failed' && `✗ ${bleStatus.message || 'Failed'}`}
//             </div>
//         )}
//
//         <div className="table-wrap desktop-only">
//           {filtered.length === 0 ? (
//               <div className="empty">
//                 <p>No products found</p>
//                 <button type="button" className="btn primary" onClick={loadProducts}>
//                   Refresh
//                 </button>
//               </div>
//           ) : (
//               <table>
//                 <thead>
//                 <tr>
//                   <th>
//                     <input
//                         type="checkbox"
//                         checked={allFilteredSelected}
//                         onChange={toggleSelectAll}
//                         disabled={sending}
//                     />
//                   </th>
//                   <th>STATUS</th>
//                   <th>PRODUCT ID</th>
//                   <th>NAME</th>
//                   <th>DAY</th>
//                   <th>MEAL</th>
//                   <th>CALORIES</th>
//                   <th>CONTENTS/ALLERGENS</th>
//                   <th>DESCRIPTION</th>
//                 </tr>
//                 </thead>
//                 <tbody>
//                 {filtered.map((p) => (
//                     <tr key={idOf(p)} onClick={() => openEdit(p)}>
//                       <td onClick={(e) => e.stopPropagation()}>
//                         <input
//                             type="checkbox"
//                             checked={selectedIds.includes(idOf(p))}
//                             onChange={() => toggleSelect(idOf(p))}
//                             disabled={sending}
//                         />
//                       </td>
//                       <td>{getStatus(p.send_status)}</td>
//                       <td>{p.displayId || '-'}</td>
//                       <td>{p.itemName || '-'}</td>
//                       <td>{p.day || '-'}</td>
//                       <td>{p.meal || '-'}</td>
//                       <td>{p.calories || '-'}</td>
//                       <td>{p.contents || '-'}</td>
//                       <td>{p.description || '-'}</td>
//                     </tr>
//                 ))}
//                 </tbody>
//               </table>
//           )}
//         </div>
//
//         <div className="card-list mobile-only">
//           {filtered.length === 0 ? (
//               <div className="empty">
//                 <p>No products found</p>
//                 <button type="button" className="btn primary" onClick={loadProducts}>
//                   Refresh
//                 </button>
//               </div>
//           ) : (
//               <>
//                 {/* Select all — mobile */}
//                 <div className="mobile-select-all">
//                   <label onClick={(e) => e.stopPropagation()}>
//                     <input
//                         type="checkbox"
//                         checked={allFilteredSelected}
//                         onChange={toggleSelectAll}
//                         disabled={sending}
//                     />
//                     <span>
//             Select all (
//                       {
//                         selectedIds.filter((id) =>
//                             filtered.some((p) => idOf(p) === id)
//                         ).length
//                       }
//                       /{filtered.length})
//           </span>
//                   </label>
//                 </div>
//
//                 {filtered.map((p) => (
//                     <div
//                         key={idOf(p)}
//                         className="product-card"
//                         onClick={() => openEdit(p)}
//                     >
//                       <div className="card-top">
//                         <label
//                             className="card-check"
//                             onClick={(e) => e.stopPropagation()}
//                         >
//                           <input
//                               type="checkbox"
//                               checked={selectedIds.includes(idOf(p))}
//                               onChange={() => toggleSelect(idOf(p))}
//                               disabled={sending}
//                           />
//                         </label>
//                         <div className="card-id">{p.displayId || '-'}</div>
//                         <div className="card-status">{getStatus(p.send_status)}</div>
//                       </div>
//                       <div className="card-body">
//                         <div className="card-row">
//                           <span className="card-label">Name:</span>
//                           <span className="card-value">{p.itemName || '-'}</span>
//                         </div>
//                         <div className="card-row">
//                           <span className="card-label">Description:</span>
//                           <span className="card-value">{p.description || '-'}</span>
//                         </div>
//                         <div className="card-row multi">
//                           <div className="card-field">
//                             <span className="card-label">Day:</span>
//                             <span className="card-value chip">{p.day || '-'}</span>
//                           </div>
//                           <div className="card-field">
//                             <span className="card-label">Meal:</span>
//                             <span className="card-value chip">{p.meal || '-'}</span>
//                           </div>
//                           <div className="card-field">
//                             <span className="card-label">Calories:</span>
//                             <span className="card-value chip cal">
//                   {p.calories ? `${p.calories} kcal` : '-'}
//                 </span>
//                           </div>
//                         </div>
//                         <div className="card-row">
//                           <span className="card-label">Allergen:</span>
//                           <span className="card-value">{p.contents || '-'}</span>
//                         </div>
//                       </div>
//                     </div>
//                 ))}
//               </>
//           )}
//         </div>
//
//         <TokenImageModal
//             open={modalOpen}
//             onClose={() => { setModalOpen(false); setBleStatus(null); }}
//             product={editingProduct}
//             onSave={handleSave}
//             displaySize={displaySize}
//             bleStatus={bleStatus}
//         />
//
//         {/*<MakeFormatModal*/}
//         {/*    open={formatOpen}*/}
//         {/*    onClose={() => setFormatOpen(false)}*/}
//         {/*    onSave={handleFormatSave}*/}
//         {/*/>*/}
//
//
//         <AddTokenModal
//             open={tokenOpen}
//             onClose={() => setTokenOpen(false)}
//             onDone={loadProducts}
//         />
//
//         {/*<WifiModal*/}
//         {/*    open={wifiOpen}*/}
//         {/*    onClose={() => !wifiSending && setWifiOpen(false)}*/}
//         {/*    onSubmit={handleWifiSubmit}*/}
//         {/*    sending={wifiSending}*/}
//         {/*/>*/}
//
//         <WifiModal
//             open={wifiOpen}
//             onClose={() => {
//               if (!wifiSending) setWifiOpen(false);
//             }}
//             onSubmit={handleWifiSubmit}
//             sending={wifiSending}
//         />
//
//         {formatOpen && (
//             <div className="modal" onClick={() => setFormatOpen(false)}>
//               <div className="modal-content" onClick={(e) => e.stopPropagation()}>
//       <span className="close" onClick={() => setFormatOpen(false)}>
//         &times;
//       </span>
//                 <h2>Format Settings</h2>
//
//                 <label>Method</label>
//                 <select
//                     value={format.generation_method}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, generation_method: e.target.value }))
//                     }
//                 >
//                   <option value="method1">Method 1</option>
//                   <option value="method2">Method 2</option>
//                   <option value="method3">Method 3</option>
//                 </select>
//
//                 <label>Name font</label>
//                 <select
//                     value={format.name_font}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, name_font: e.target.value }))
//                     }
//                 >
//                   <option value="Arial">Arial</option>
//                   <option value="luckiest_guy">luckiest_guy</option>
//                   <option value="aclonica">aclonica</option>
//                 </select>
//
//                 <label>Name size</label>
//                 <select
//                     value={format.name_size}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, name_size: Number(e.target.value) }))
//                     }
//                 >
//                   {[18, 20, 24, 26, 28, 32].map((s) => (
//                       <option key={s} value={s}>
//                         {s}px
//                       </option>
//                   ))}
//                 </select>
//
//                 <label>Desc font</label>
//                 <select
//                     value={format.desc_font}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, desc_font: e.target.value }))
//                     }
//                 >
//                   <option value="Arial">Arial</option>
//                   <option value="luckiest_guy">luckiest_guy</option>
//                   <option value="aclonica">aclonica</option>
//                 </select>
//
//                 <label>Desc size</label>
//                 <select
//                     value={format.desc_size}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, desc_size: Number(e.target.value) }))
//                     }
//                 >
//                   {[16, 18, 20, 22, 24].map((s) => (
//                       <option key={s} value={s}>
//                         {s}px
//                       </option>
//                   ))}
//                 </select>
//
//                 <label>Calories font</label>
//                 <select
//                     value={format.calories_font}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, calories_font: e.target.value }))
//                     }
//                 >
//                   <option value="Arial">Arial</option>
//                   <option value="luckiest_guy">luckiest_guy</option>
//                   <option value="aclonica">aclonica</option>
//                 </select>
//
//                 <label>Calories size</label>
//                 <select
//                     value={format.calories_size}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, calories_size: Number(e.target.value) }))
//                     }
//                 >
//                   {[18, 20, 22, 24, 26, 28].map((s) => (
//                       <option key={s} value={s}>
//                         {s}px
//                       </option>
//                   ))}
//                 </select>
//
//                 <label>Calories unit</label>
//                 <select
//                     value={format.calories_unit}
//                     onChange={(e) =>
//                         setFormat((f) => ({ ...f, calories_unit: e.target.value }))
//                     }
//                 >
//                   <option value="kcal">kcal</option>
//                   <option value="kcal/100gm">kcal/100gm</option>
//                   <option value="kcal/100ml">kcal/100ml</option>
//                   <option value="none">none</option>
//                 </select>
//
//                 <div className="modal-actions">
//                   <button type="button" className="btn" onClick={() => setFormatOpen(false)}>
//                     Cancel
//                   </button>
//                   <button type="button" className="btn primary" onClick={handleFormatSave}>
//                     Save Format
//                   </button>
//                 </div>
//               </div>
//             </div>
//         )}
//
//       </div>
//   );
// }
//
// export default App;


import { useEffect, useState, useRef } from 'react';
import {
  getProducts,
  createProduct,
  updateProduct,
  deleteProduct,
} from './services/api';
import { generateImageAndHex } from './utils/imageHex';
import TokenImageModal from './components/TokenImageModal';
import AddTokenModal from './components/AddTokenModal';
import axios from 'axios';
import './App.css';
import WifiModal from './components/WifiModal.jsx';
import { loadFormat, saveFormat } from './formatConfig';
import { loadAppFonts, FONT_FAMILIES } from './fonts';

const API = import.meta.env.VITE_API_URL || '';

function parseContents(str) {
  if (!str) return [];
  if (Array.isArray(str)) {
    return str.map((s) => String(s).trim().toUpperCase()).filter(Boolean);
  }
  return String(str)
      .split(/[,;|]/)
      .map((s) => s.trim().toUpperCase())
      .filter(Boolean);
}

function idOf(p) {
  if (p == null) return '';
  if (typeof p === 'object') return String(p.Id ?? p.id ?? '');
  return String(p);
}



function productToForm(p) {
  return {
    Id: p.Id ?? p.id,
    buffet_id: p.displayId || p.display_id || '',
    displayId: p.displayId || p.display_id || '',
    name: p.itemName || p.item_name || p.name || '',
    itemName: p.itemName || p.item_name || '',
    description: p.description || '',
    calories:
        p.calories != null && p.calories !== '' ? String(p.calories) : '',
    calories_unit: p.calories_unit || 'kcal',
    contents: p.contents || '',
    allergens: parseContents(p.contents),
    day: p.day || '',
    meal: p.meal || '',
  };
}

function App() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [menuOpen, setMenuOpen] = useState(false);
  const [selectedIds, setSelectedIds] = useState([]);
  const [filterDay, setFilterDay] = useState('');
  const [filterMeal, setFilterMeal] = useState('');
  const [displaySize, setDisplaySize] = useState('3.52');
  const [sending, setSending] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);


  const [formatOpen, setFormatOpen] = useState(false);
  const [format, setFormat] = useState(() => loadFormat());
  const [formatPreview, setFormatPreview] = useState('');

  async function openFormatDialog() {
    await loadAppFonts(); // ★ required

    const fmt = loadFormat();
    setFormat(fmt);
    setFormatOpen(true);
    await refreshFormatPreview(fmt);
  }

  function onFormatField(key, value) {
    const next = { ...format, [key]: value };
    setFormat(next);
    refreshFormatPreview(next); // REQUIRED
  }

  function handleFormatSave() {
    const saved = saveFormat(format);
    setFormat(saved);
    setFormatOpen(false);
  }

  async function refreshFormatPreview(fmt) {
    await loadAppFonts();

    const p = products[0];
    if (!p) {
      setFormatPreview('');
      console.warn('[format preview] no products in DB');
      return;
    }

    const form = productToForm(p);
    const allergens = form.allergens?.length
        ? form.allergens
        : parseContents(form.contents);

    try {
      const { dataUrl } = await generateImageAndHex(
          {
            name: form.name || form.itemName || '',
            itemName: form.name || form.itemName || '',
            description: form.description || '',
            calories: form.calories || '',
            calories_unit:
                form.calories_unit || fmt.calories_unit || 'gm',
            contents: form.contents || allergens.join(', '),
            allergens,
          },
          {
            displaySize: displaySize || '3.52',
            name_font: fmt.name_font || 'Arial',
            desc_font: fmt.desc_font || 'Arial',
            calories_font: fmt.calories_font || 'Arial',
            calories_unit: fmt.calories_unit,
          }
      );
      setFormatPreview(`${dataUrl}#${Date.now()}`);
    } catch (e) {
      console.error('[format preview]', e);
      setFormatPreview('');
    }
  }

  useEffect(() => {
    loadAppFonts().catch(console.error);
  }, []);

  const [tokenOpen, setTokenOpen] = useState(false);
  const [bleStatus, setBleStatus] = useState(null);

  const excelInputRef = useRef(null);
  const [importing, setImporting] = useState(false);

  const [wifiOpen, setWifiOpen] = useState(false);
  const [wifiSending, setWifiSending] = useState(false);
  const [wifiConnected, setWifiConnected] = useState(null);
  const [wifiMeta, setWifiMeta] = useState({ ssid: null, ip: null });
  const wifiPollRef = useRef(null);

  const stopRef = useRef(false);

  const loadProducts = async () => {
    try {
      setLoading(true);
      const res = await getProducts();
      setProducts(res.data.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchWifiStatus = async () => {
    try {
      const res = await axios.get(`${API}/api/wifi/status`, { timeout: 8000 });
      const d = res.data || {};
      setWifiConnected(Boolean(d.connected));
      setWifiMeta({ ssid: d.ssid || null, ip: d.ip || null });
      return Boolean(d.connected);
    } catch {
      setWifiConnected(false);
      return false;
    }
  };

  const stopWifiPoll = () => {
    if (wifiPollRef.current) {
      clearInterval(wifiPollRef.current);
      wifiPollRef.current = null;
    }
  };

  const watchWifiAfterSend = () => {
    stopWifiPoll();
    let n = 0;
    const max = 12;
    wifiPollRef.current = setInterval(async () => {
      n += 1;
      const ok = await fetchWifiStatus();
      if (ok || n >= max) stopWifiPoll();
    }, 3000);
  };

  useEffect(() => {
    fetchWifiStatus();
    return () => stopWifiPoll();
  }, []);

  const handleWifiSubmit = async ({ ssid, password }) => {
    try {
      setWifiSending(true);
      const res = await axios.post(
          `${API}/api/wifi`,
          { ssid, password },
          { timeout: 15000 }
      );
      if (!res.data?.success) {
        throw new Error(res.data?.error || res.data?.message || 'WiFi send failed');
      }
      setBleStatus({
        state: 'success',
        message: 'WiFi credentials sent successfully',
      });
      setWifiOpen(false);
      await fetchWifiStatus();
      watchWifiAfterSend();
    } catch (err) {
      console.error('WiFi send error:', err);
      setBleStatus({
        state: 'failed',
        message: err.response?.data?.error || err.message || 'WiFi failed',
      });
    } finally {
      setWifiSending(false);
    }
  };

  useEffect(() => {
    loadProducts();
  }, []);

  useEffect(() => {
    const close = () => setMenuOpen(false);
    document.addEventListener('click', close);
    return () => document.removeEventListener('click', close);
  }, []);

  const filtered = products.filter((p) => {
    if (filterDay && (p.day || '') !== filterDay) return false;
    if (filterMeal && (p.meal || '') !== filterMeal) return false;
    return true;
  });

  const allFilteredSelected =
      filtered.length > 0 &&
      filtered.every((p) => selectedIds.includes(idOf(p)));

  const toggleSelectAll = (e) => {
    if (e.target.checked) {
      setSelectedIds(filtered.map((p) => idOf(p)));
    } else {
      setSelectedIds([]);
    }
  };

  const toggleSelect = (id) => {
    const sid = idOf(id);
    setSelectedIds((prev) =>
        prev.includes(sid) ? prev.filter((x) => x !== sid) : [...prev, sid]
    );
  };

  const handleDeleteSelected = async () => {
    if (!selectedIds.length) return alert('Please select items to delete');
    if (!window.confirm('Delete all selected items?')) return;
    for (const id of selectedIds) {
      await deleteProduct(id);
    }
    setSelectedIds([]);
    loadProducts();
  };

  const openEdit = (product) => {
    if (sending) return;
    setEditingProduct(product);
    setModalOpen(true);
    setBleStatus(null);
  };

  const handleExcelExport = async () => {
    try {
      setBleStatus({ state: 'sending', message: 'Exporting Excel…' });
      const res = await axios.get(`${API}/api/products/export-excel`, {
        responseType: 'blob',
        timeout: 120000,
      });
      const blob = new Blob([res.data], {
        type:
            res.headers['content-type'] ||
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `products_${new Date().toISOString().slice(0, 10)}.xlsx`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      setBleStatus({ state: 'success', message: 'Excel downloaded' });
    } catch (err) {
      console.error(err);
      setBleStatus({
        state: 'failed',
        message: err.response?.data?.error || err.message || 'Export failed',
      });
    }
  };

  const handleExcelUpload = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setImporting(true);
    setBleStatus({ state: 'sending', message: `Importing ${file.name}…` });

    try {
      const res = await axios.post(`${API}/api/products/import-excel`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000,
      });
      const d = res.data || {};
      if (!d.success) throw new Error(d.error || 'Import failed');
      setBleStatus({
        state: 'success',
        message: `Imported ${d.inserted || 0} new, updated ${d.updated || 0}`,
      });
      await loadProducts();
    } catch (err) {
      console.error(err);
      setBleStatus({
        state: 'failed',
        message: err.response?.data?.error || err.message || 'Import failed',
      });
    } finally {
      setImporting(false);
    }
  };

  // const sendBleHex = async (form) => {
  //   const tokenId = (form.buffet_id || form.displayId || '').trim();
  //   if (!tokenId) {
  //     throw new Error('Token / buffet id required (e.g. TS1)');
  //   }
  //
  //   const allergens = form.allergens?.length
  //       ? form.allergens.map((a) => String(a).trim().toUpperCase())
  //       : parseContents(form.contents);
  //
  //   // use saved format fonts/sizes
  //   const fmt = loadFormat();
  //
  //   const { hex, length } = await generateImageAndHex(
  //       {
  //         name: form.name || form.itemName || '',
  //         itemName: form.name || form.itemName || '',
  //         description: form.description || '',
  //         calories: form.calories || '',
  //         calories_unit: form.calories_unit || fmt.calories_unit || 'gm',
  //         contents: form.contents || allergens.join(', '),
  //         allergens,
  //       },
  //       {
  //         displaySize: displaySize || '3.52',
  //         ...fmt,
  //         calSize: fmt.calories_size,
  //       }
  //   );
  //
  //   if (
  //       !hex?.startsWith('start#') ||
  //       !hex?.endsWith('#end') ||
  //       !hex.includes('2A')
  //   ) {
  //     throw new Error(`BAD HEX length=${hex?.length}`);
  //   }
  //   if (displaySize === '3.52' && length !== 43212) {
  //     throw new Error(`BAD LENGTH ${length} (expected 43212)`);
  //   }
  //
  //   const res = await axios.post(
  //       `${API}/api/ble/send-hex`,
  //       {
  //         token_id: tokenId,
  //         hex_data: hex,
  //         product_id: form.Id || editingProduct?.Id || null,
  //       },
  //       { timeout: 180000 }
  //   );
  //
  //   if (!res.data?.success) {
  //     throw new Error(
  //         res.data?.error || res.data?.message || 'BLE send failed'
  //     );
  //   }
  //   return res.data;
  // };

  const pollJobStatus = async (jobId, tokenId) => {
    const maxTries = 90;      // ~3 minutes
    const interval = 2000;    // 2 seconds

    for (let i = 0; i < maxTries; i++) {
      if (stopRef.current) {
        throw new Error('Stopped by user');
      }

      await new Promise((r) => setTimeout(r, interval));

      try {
        const res = await axios.get(`${API}/api/ble/status/${jobId}`, {
          timeout: 8000,
        });

        const job = res.data?.data;
        if (!job) continue;

        const stage = job.stage || '';
        const message = job.message || stage;

        // Live status mapping
        let displayMsg = message;
        if (stage === 'pending_scan') displayMsg = 'Scanning...';
        else if (stage === 'connecting') displayMsg = 'Connecting...';
        else if (stage === 'connected') displayMsg = 'Connected';
        else if (stage === 'sending') displayMsg = 'Sending data...';
        else if (stage === 'done') displayMsg = 'Success';
        else if (stage === 'failed') displayMsg = message || 'Failed';

        setBleStatus({
          state:
              stage === 'done'
                  ? 'success'
                  : stage === 'failed'
                      ? 'failed'
                      : 'sending',
          message: `${tokenId}: ${displayMsg}`,
        });

        if (stage === 'done') {
          return { success: true, message: job.message || 'Success' };
        }

        if (stage === 'failed') {
          throw new Error(job.message || 'BLE failed');
        }
      } catch (err) {
        // ignore temporary network errors while polling
        console.warn('Poll error:', err.message);
      }
    }

    throw new Error('Timeout waiting for BLE result');
  };


  const sendBleHex = async (form) => {
    const tokenId = (form.buffet_id || form.displayId || '').trim();
    if (!tokenId) {
      throw new Error('Token / buffet id required (e.g. TS1)');
    }

    const allergens = form.allergens?.length
        ? form.allergens.map((a) => String(a).trim().toUpperCase())
        : parseContents(form.contents);

    const fmt = loadFormat();

    const { hex, length } = await generateImageAndHex(
        {
          name: form.name || form.itemName || '',
          itemName: form.name || form.itemName || '',
          description: form.description || '',
          calories: form.calories || '',
          calories_unit: form.calories_unit || fmt.calories_unit || 'gm',
          contents: form.contents || allergens.join(', '),
          allergens,
        },
        {
          displaySize: displaySize || '3.52',
          ...fmt,
          calSize: fmt.calories_size,
        }
    );

    if (
        !hex?.startsWith('start#') ||
        !hex?.endsWith('#end') ||
        !hex.includes('2A')
    ) {
      throw new Error(`BAD HEX length=${hex?.length}`);
    }
    if (displaySize === '3.52' && length !== 43212) {
      throw new Error(`BAD LENGTH ${length} (expected 43212)`);
    }

    // 1. Create job on backend
    const res = await axios.post(
        `${API}/api/ble/send-hex`,
        {
          token_id: tokenId,
          hex_data: hex,
          product_id: form.Id || editingProduct?.Id || null,
        },
        { timeout: 30000 }
    );

    if (!res.data?.success) {
      throw new Error(res.data?.error || res.data?.message || 'Failed to create job');
    }

    const jobId = res.data.job_id;

    // 2. Poll job status and show live progress
    return await pollJobStatus(jobId, tokenId);
  };

  const handleSave = async (form, sendAlso = false) => {
    try {
      const payload = {
        display_id: form.buffet_id,
        item_name: form.name,
        day: form.day,
        meal: form.meal,
        calories: form.calories,
        contents: form.contents,
        description: form.description,
      };

      if (editingProduct) {
        await updateProduct(editingProduct.Id, payload);
      } else {
        await createProduct(payload);
      }

      if (!sendAlso) {
        setModalOpen(false);
        loadProducts();
        return;
      }

      setBleStatus({ state: 'sending', message: 'Sending…' });
      await sendBleHex({ ...form, Id: editingProduct?.Id });
      setBleStatus({ state: 'success', message: 'Success' });
      setTimeout(() => {
        setModalOpen(false);
        setBleStatus(null);
        loadProducts();
      }, 800);
    } catch (err) {
      console.error(err);
      setBleStatus({
        state: 'failed',
        message: err.message || 'Failed',
      });
    }
  };

  const BLE_GAP_MS = 2000;
  const MAX_ATTEMPTS_PER_DEVICE = 3;

  const handleSendSelected = async () => {
    const queue = products.filter((p) => selectedIds.includes(idOf(p)));
    if (!queue.length) {
      alert('Select at least one product');
      return;
    }

    setSending(true);
    stopRef.current = false;
    let totalOk = 0;

    const sendOne = async (product, cycle, index, total) => {
      const form = productToForm(product);
      const label =
          form.buffet_id || form.displayId || product.displayId || idOf(product);

      for (let attempt = 1; attempt <= MAX_ATTEMPTS_PER_DEVICE; attempt++) {
        if (stopRef.current) return false;
        setBleStatus({
          state: 'sending',
          message: `Cycle ${cycle} · ${index + 1}/${total}: ${label}${
              attempt > 1 ? ` (try ${attempt})` : ''
          }`,
        });
        try {
          await sendBleHex(form);
          totalOk += 1;
          setBleStatus({ state: 'success', message: `Sent ${label}` });
          return true;
        } catch (err) {
          console.error(`[SendAll] cycle${cycle} ${label}`, err);
          if (attempt < MAX_ATTEMPTS_PER_DEVICE) {
            await new Promise((r) => setTimeout(r, 1500));
          } else {
            setBleStatus({
              state: 'failed',
              message: err?.message || `${label} failed`,
            });
          }
        }
      }
      return false;
    };

    try {
      const failed = [];
      for (let i = 0; i < queue.length; i++) {
        if (stopRef.current) break;
        const ok = await sendOne(queue[i], 1, i, queue.length);
        if (!ok) failed.push(queue[i]);
        if (i < queue.length - 1 && !stopRef.current) {
          await new Promise((r) => setTimeout(r, BLE_GAP_MS));
        }
      }

      if (failed.length && !stopRef.current) {
        setBleStatus({
          state: 'sending',
          message: `${failed.length} failed — auto retry (cycle 2)…`,
        });
        await new Promise((r) => setTimeout(r, 2000));

        const stillFailed = [];
        for (let i = 0; i < failed.length; i++) {
          if (stopRef.current) break;
          const ok = await sendOne(failed[i], 2, i, failed.length);
          if (!ok) stillFailed.push(failed[i]);
          if (i < failed.length - 1 && !stopRef.current) {
            await new Promise((r) => setTimeout(r, BLE_GAP_MS));
          }
        }

        setBleStatus({
          state: stillFailed.length ? 'failed' : 'success',
          message: stillFailed.length
              ? `Done — ${totalOk} ok, ${stillFailed.length} still failed`
              : `✓ All done (${totalOk} sent)`,
        });
      } else if (!stopRef.current) {
        setBleStatus({
          state: 'success',
          message: `✓ All done (${totalOk} sent)`,
        });
      } else {
        setBleStatus({
          state: 'failed',
          message: `Stopped — ${totalOk} ok, ${failed.length} left`,
        });
      }

      await loadProducts();
    } finally {
      setSending(false);
    }
  };

  const handleStopSending = () => {
    stopRef.current = true;
    setBleStatus({ state: 'failed', message: 'Stopping after current…' });
  };


  const getStatus = (status) => {
    if (status === 'success') {
      return <span className="status success">✓ Success</span>;
    }
    if (status === 'failed') {
      return <span className="status failed">✗ Failed</span>;
    }
    return <span className="status pending">⏳ Pending</span>;
  };

  const days = [
    'Any Day',
    ...Array.from({ length: 21 }, (_, i) => `Day ${i + 1}`),
  ];

  return (
      <div className="app">
        {loading && (
            <div className="loader-overlay">
              <div className="spinner"></div>
            </div>
        )}

        <div className="top-bar">
          <div className="top-bar-left">
            <img src="/logo.png" alt="Logo" className="app-logo" />
            <div
                className={
                    'wifi-indicator ' +
                    (wifiConnected === true
                        ? 'wifi-on'
                        : wifiConnected === false
                            ? 'wifi-off'
                            : 'wifi-unknown')
                }
                title={
                  wifiConnected
                      ? `Connected${wifiMeta?.ssid ? ': ' + wifiMeta.ssid : ''}${
                          wifiMeta?.ip ? ' (' + wifiMeta.ip + ')' : ''
                      }`
                      : 'WiFi disconnected'
                }
            >
              <span className="wifi-dot" />
              <span className="wifi-label">
              {wifiConnected === true
                  ? wifiMeta?.ssid
                      ? `WiFi: ${wifiMeta.ssid}`
                      : 'WiFi connected'
                  : wifiConnected === false
                      ? 'WiFi offline'
                      : 'WiFi…'}
            </span>
            </div>
          </div>

          <div
              className={`menu-wrap ${menuOpen ? 'open' : ''}`}
              onClick={(e) => e.stopPropagation()}
          >
            <button
                type="button"
                className="menu-btn"
                onClick={() => setMenuOpen(!menuOpen)}
                aria-label="Menu"
            >
              ☰
            </button>
            <div className="menu-dropdown">
              <button
                  type="button"
                  onClick={() => {
                    setMenuOpen(false);
                    setWifiOpen(true);
                  }}
              >
                Add WiFi
              </button>
            </div>
          </div>
        </div>

        <div className="filters">
          <label>
            Day:
            <select
                value={filterDay}
                onChange={(e) => setFilterDay(e.target.value)}
            >
              <option value="">All</option>
              {days.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
              ))}
            </select>
          </label>

          <label>
            Meal:
            <select
                value={filterMeal}
                onChange={(e) => setFilterMeal(e.target.value)}
            >
              <option value="">All</option>
              <option value="Breakfast">Breakfast</option>
              <option value="Lunch">Lunch</option>
              <option value="Dinner">Dinner</option>
              <option value="Snack">Snack</option>
            </select>
          </label>

          <label>
            Display Size:
            <select
                value={displaySize}
                onChange={(e) => setDisplaySize(e.target.value)}
            >
              <option value="3.52">3.52 Inch</option>
              <option value="2.9">2.9 Inch</option>
            </select>
          </label>

          <button type="button" className="btn primary">
            Master Database
          </button>
          <button
              type="button"
              className="btn primary"
              onClick={handleDeleteSelected}
              disabled={sending}
          >
            Delete
          </button>

          {!sending ? (
              <button
                  type="button"
                  className="btn danger"
                  onClick={handleSendSelected}
              >
                Send All
              </button>
          ) : (
              <button
                  type="button"
                  className="btn warning"
                  onClick={handleStopSending}
              >
                Stop Sending
              </button>
          )}

          {/*<button*/}
          {/*    type="button"*/}
          {/*    className="btn success"*/}
          {/*    onClick={openFormatDialog}*/}
          {/*    disabled={sending}*/}
          {/*>*/}
          {/*  Make Format*/}
          {/*</button>*/}

          <button
              type="button"
              className="btn success"
              onClick={openFormatDialog}
              disabled={sending}
          >
            Make Format
          </button>

          <button
              type="button"
              className="btn primary"
              onClick={() => setTokenOpen(true)}
              disabled={sending}
          >
            Add Token
          </button>

          <button
              type="button"
              className="btn success"
              onClick={() => excelInputRef.current?.click()}
              disabled={sending || importing}
          >
            {importing ? 'Importing…' : 'Upload Excel'}
          </button>

          <button
              type="button"
              className="btn success"
              onClick={handleExcelExport}
              disabled={sending || importing}
          >
            Export Excel
          </button>
          <input
              ref={excelInputRef}
              type="file"
              accept=".xlsx,.xls,.csv"
              style={{ display: 'none' }}
              onChange={handleExcelUpload}
          />
        </div>

        {bleStatus && (
            <div className={`ble-status-bar ble-${bleStatus.state}`}>
              {bleStatus.state === 'sending' &&
                  `⏳ ${bleStatus.message || 'Sending…'}`}
              {bleStatus.state === 'success' &&
                  `✓ ${bleStatus.message || 'Success'}`}
              {bleStatus.state === 'failed' &&
                  `✗ ${bleStatus.message || 'Failed'}`}
            </div>
        )}

        <div className="table-wrap desktop-only">
          {filtered.length === 0 ? (
              <div className="empty">
                <p>No products found</p>
                <button type="button" className="btn primary" onClick={loadProducts}>
                  Refresh
                </button>
              </div>
          ) : (
              <table>
                <thead>
                <tr>
                  <th>
                    <input
                        type="checkbox"
                        checked={allFilteredSelected}
                        onChange={toggleSelectAll}
                        disabled={sending}
                    />
                  </th>
                  <th>STATUS</th>
                  <th>PRODUCT ID</th>
                  <th>NAME</th>
                  <th>DAY</th>
                  <th>MEAL</th>
                  <th>CALORIES</th>
                  <th>CONTENTS/ALLERGENS</th>
                  <th>DESCRIPTION</th>
                </tr>
                </thead>
                <tbody>
                {filtered.map((p) => (
                    <tr key={idOf(p)} onClick={() => openEdit(p)}>
                      <td onClick={(e) => e.stopPropagation()}>
                        <input
                            type="checkbox"
                            checked={selectedIds.includes(idOf(p))}
                            onChange={() => toggleSelect(idOf(p))}
                            disabled={sending}
                        />
                      </td>
                      <td>{getStatus(p.send_status)}</td>
                      <td>{p.displayId || '-'}</td>
                      <td>{p.itemName || '-'}</td>
                      <td>{p.day || '-'}</td>
                      <td>{p.meal || '-'}</td>
                      <td>{p.calories || '-'}</td>
                      <td>{p.contents || '-'}</td>
                      <td>{p.description || '-'}</td>
                    </tr>
                ))}
                </tbody>
              </table>
          )}
        </div>

        <div className="card-list mobile-only">
          {filtered.length === 0 ? (
              <div className="empty">
                <p>No products found</p>
                <button type="button" className="btn primary" onClick={loadProducts}>
                  Refresh
                </button>
              </div>
          ) : (
              <>
                <div className="mobile-select-all">
                  <label onClick={(e) => e.stopPropagation()}>
                    <input
                        type="checkbox"
                        checked={allFilteredSelected}
                        onChange={toggleSelectAll}
                        disabled={sending}
                    />
                    <span>
                  Select all (
                      {
                        selectedIds.filter((id) =>
                            filtered.some((p) => idOf(p) === id)
                        ).length
                      }
                      /{filtered.length})
                </span>
                  </label>
                </div>

                {filtered.map((p) => (
                    <div
                        key={idOf(p)}
                        className="product-card"
                        onClick={() => openEdit(p)}
                    >
                      <div className="card-top">
                        <label
                            className="card-check"
                            onClick={(e) => e.stopPropagation()}
                        >
                          <input
                              type="checkbox"
                              checked={selectedIds.includes(idOf(p))}
                              onChange={() => toggleSelect(idOf(p))}
                              disabled={sending}
                          />
                        </label>
                        <div className="card-id">{p.displayId || '-'}</div>
                        <div className="card-status">{getStatus(p.send_status)}</div>
                      </div>
                      <div className="card-body">
                        <div className="card-row">
                          <span className="card-label">Name:</span>
                          <span className="card-value">{p.itemName || '-'}</span>
                        </div>
                        <div className="card-row">
                          <span className="card-label">Description:</span>
                          <span className="card-value">{p.description || '-'}</span>
                        </div>
                        <div className="card-row multi">
                          <div className="card-field">
                            <span className="card-label">Day:</span>
                            <span className="card-value chip">{p.day || '-'}</span>
                          </div>
                          <div className="card-field">
                            <span className="card-label">Meal:</span>
                            <span className="card-value chip">{p.meal || '-'}</span>
                          </div>
                          <div className="card-field">
                            <span className="card-label">Calories:</span>
                            <span className="card-value chip cal">
                        {p.calories ? `${p.calories} kcal` : '-'}
                      </span>
                          </div>
                        </div>
                        <div className="card-row">
                          <span className="card-label">Allergen:</span>
                          <span className="card-value">{p.contents || '-'}</span>
                        </div>
                      </div>
                    </div>
                ))}
              </>
          )}
        </div>

        {/*<TokenImageModal*/}
        {/*    open={modalOpen}*/}
        {/*    onClose={() => {*/}
        {/*      setModalOpen(false);*/}
        {/*      setBleStatus(null);*/}
        {/*    }}*/}
        {/*    product={editingProduct}*/}
        {/*    onSave={handleSave}*/}
        {/*    displaySize={displaySize}*/}
        {/*    bleStatus={bleStatus}*/}
        {/*/>*/}

        {/*<TokenImageModal*/}
        {/*    open={formatOpen}*/}
        {/*    mode="format"           // new prop*/}
        {/*    format={format}*/}
        {/*    onFormatChange={setFormat}*/}
        {/*    onSaveFormat={handleFormatSave}*/}
        {/*    onClose={() => setFormatOpen(false)}*/}
        {/*    displaySize={displaySize}*/}
        {/*    previewUrl={formatPreview}*/}
        {/*/>*/}

        <TokenImageModal
            open={modalOpen}
            onClose={() => {
              setModalOpen(false);
              setBleStatus(null);
            }}
            product={editingProduct}
            onSave={handleSave}
            displaySize={displaySize}
            bleStatus={bleStatus}
        />

        <AddTokenModal
            open={tokenOpen}
            onClose={() => setTokenOpen(false)}
            onDone={loadProducts}
        />


        <WifiModal
            open={wifiOpen}
            onClose={() => {
              if (!wifiSending) setWifiOpen(false);
            }}
            onSubmit={handleWifiSubmit}
            sending={wifiSending}
        />

        {formatOpen && (
            <div className="modal" onClick={() => setFormatOpen(false)}>
              <div
                  className="modal-content token-modal"
                  onClick={(e) => e.stopPropagation()}
              >
                <div className="modal-header">
                  <h2>Format Settings</h2>
                  <button
                      type="button"
                      className="close"
                      onClick={() => setFormatOpen(false)}
                  >
                    ×
                  </button>
                </div>

                <div className="token-modal-body">
                  <div className="token-form">
                    <label>Method</label>
                    <select
                        value={format.generation_method || 'method1'}
                        onChange={(e) =>
                            onFormatField('generation_method', e.target.value)
                        }
                    >
                      <option value="method1">Method 1</option>
                      <option value="method2">Method 2</option>
                      <option value="method3">Method 3</option>
                    </select>

                    <label>Name font</label>
                    <select
                        value={format.name_font || 'Arial'}
                        onChange={(e) => onFormatField('name_font', e.target.value)}
                    >
                      {FONT_FAMILIES.map((n) => (
                          <option key={`name-${n}`} value={n}>
                            {n}
                          </option>
                      ))}
                    </select>

                    <label>Description font</label>
                    <select
                        value={format.desc_font || 'Arial'}
                        onChange={(e) => onFormatField('desc_font', e.target.value)}
                    >
                      {FONT_FAMILIES.map((n) => (
                          <option key={`desc-${n}`} value={n}>
                            {n}
                          </option>
                      ))}
                    </select>

                    <label>Calories font</label>
                    <select
                        value={format.calories_font || 'Arial'}
                        onChange={(e) => onFormatField('calories_font', e.target.value)}
                    >
                      {FONT_FAMILIES.map((n) => (
                          <option key={`cal-${n}`} value={n}>
                            {n}
                          </option>
                      ))}
                    </select>

                    {/*<label>Calories unit</label>*/}
                    {/*<select*/}
                    {/*    value={format.calories_unit || 'kcal'}*/}
                    {/*    onChange={(e) => onFormatField('calories_unit', e.target.value)}*/}
                    {/*>*/}
                    {/*  <option value="kcal">kcal</option>*/}
                    {/*  <option value="kcal/100gm">kcal/100gm</option>*/}
                    {/*  <option value="kcal/100ml">kcal/100ml</option>*/}
                    {/*  <option value="none">none</option>*/}
                    {/*</select>*/}
                  </div>

                  <div className="token-preview">
                    {formatPreview ? (
                        <img
                            src={formatPreview}
                            alt="preview"
                            className="preview-img"
                        />
                    ) : (
                        <p>{products.length ? 'Loading preview…' : 'No product in DB (index 0)'}</p>
                    )}
                  </div>
                </div>

                <div className="modal-actions">
                  <button
                      type="button"
                      className="btn"
                      onClick={() => setFormatOpen(false)}
                  >
                    Cancel
                  </button>
                  <button
                      type="button"
                      className="btn primary"
                      onClick={() => handleFormatSave()}
                  >
                    Save Format
                  </button>
                </div>
              </div>
            </div>
        )}

      </div>
  );
}

export default App;