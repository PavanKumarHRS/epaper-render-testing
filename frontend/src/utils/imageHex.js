// import { loadAllergenImage } from './allergenAssets';
//
// const SIZES = {
//     '2.9': { width: 296, height: 128 },
//     '3.52': { width: 360, height: 240 },
// };
//
//
// /* ---------- text helpers (same idea as Android) ---------- */
//
// function isAllCaps(str) {
//     const s = String(str || '').trim();
//     if (!s) return false;
//     const letters = s.replace(/[^A-Za-z]/g, '');
//     if (!letters) return false;
//     return letters === letters.toUpperCase();
// }
//
// function isMixedCaps(str) {
//     const s = String(str || '').trim();
//     if (!s || isAllCaps(s)) return false;
//     const letters = s.replace(/[^A-Za-z]/g, '');
//     if (!letters) return false;
//     const hasUpper = /[A-Z]/.test(letters);
//     const hasLower = /[a-z]/.test(letters);
//     return hasUpper && hasLower;
// }
//
// /** Word-wrap like autoSplitText */
// function autoSplitText(text, ctx, maxWidth) {
//     const raw = String(text || '').replace(/\s+/g, ' ').trim();
//     if (!raw) return [];
//
//     const words = raw.split(' ');
//     const lines = [];
//     let current = '';
//
//     for (const word of words) {
//         const test = current ? `${current} ${word}` : word;
//         if (ctx.measureText(test).width <= maxWidth) {
//             current = test;
//         } else {
//             if (current) lines.push(current);
//             // very long single word: hard-split
//             if (ctx.measureText(word).width > maxWidth) {
//                 let chunk = '';
//                 for (const ch of word) {
//                     const t2 = chunk + ch;
//                     if (ctx.measureText(t2).width <= maxWidth) {
//                         chunk = t2;
//                     } else {
//                         if (chunk) lines.push(chunk);
//                         chunk = ch;
//                     }
//                 }
//                 current = chunk;
//             } else {
//                 current = word;
//             }
//         }
//     }
//     if (current) lines.push(current);
//     return lines;
// }
//
// function getWidestLine(lines, ctx) {
//     let max = 0;
//     for (const line of lines) {
//         max = Math.max(max, ctx.measureText(line).width);
//     }
//     return max;
// }
//
// /**
//  * Fit product name: caps rules + shrink until fits (max 2 lines).
//  * Returns { fontSize, lines }
//  */
// function fitNameText(ctx, productName, maxWidth, maxHeight) {
//     const name = String(productName || '').trim();
//     if (!name) return { fontSize: 24, lines: [] };
//
//     let nameBaseFontSize;
//     let nameMinFontSize;
//
//     if (isAllCaps(name)) {
//         nameBaseFontSize = 32;
//         nameMinFontSize = 20;
//     } else if (isMixedCaps(name)) {
//         nameBaseFontSize = 30;
//         nameMinFontSize = 20;
//     } else {
//         nameBaseFontSize = 38;
//         nameMinFontSize = 24;
//     }
//
//     let computed = nameBaseFontSize;
//     let productNameLines = [name];
//
//     while (computed >= nameMinFontSize) {
//         ctx.font = `bold ${computed}px Arial`;
//         let lines = autoSplitText(name, ctx, maxWidth);
//         if (lines.length > 2) lines = lines.slice(0, 2);
//
//         const lineHeight = computed * 1.15;
//         const blockHeight = lines.length * lineHeight;
//         const widest = getWidestLine(lines, ctx);
//
//         if (blockHeight <= maxHeight && widest <= maxWidth) {
//             productNameLines = lines;
//             break;
//         }
//         computed -= 1;
//     }
//
//     ctx.font = `bold ${computed}px Arial`;
//     return { fontSize: computed, lines: productNameLines };
// }
//
// /**
//  * Fit description: same caps idea, max 2 lines.
//  */
// function fitDescText(ctx, productDesc, maxWidth, maxHeight) {
//     const desc = String(productDesc || '').trim();
//     if (!desc) return { fontSize: 18, lines: [] };
//
//     const isAllCapsDesc = isAllCaps(desc);
//     let descBaseFontSize;
//     let descMinFontSize;
//
//     if (isAllCapsDesc) {
//         descBaseFontSize = 18;
//         descMinFontSize = 18;
//     } else {
//         descBaseFontSize = 18;
//         descMinFontSize = 18;
//     }
//
//     let computed = descBaseFontSize;
//     let productDescLines = [desc];
//
//     while (computed >= descMinFontSize) {
//         ctx.font = `${computed}px Arial`;
//         let lines = autoSplitText(desc, ctx, maxWidth);
//         if (lines.length > 2) lines = lines.slice(0, 2);
//
//         const lineHeight = computed * 1.2;
//         const blockHeight = lines.length * lineHeight;
//         const widest = getWidestLine(lines, ctx);
//
//         if (blockHeight <= maxHeight && widest <= maxWidth) {
//             productDescLines = lines;
//             break;
//         }
//         computed -= 1;
//     }
//
//     ctx.font = `${computed}px Arial`;
//     return { fontSize: computed, lines: productDescLines };
// }
//
// function drawCenteredLines(ctx, lines, cx, startY, fontSize, lineHeightFactor = 1.15) {
//     const lineHeight = fontSize * lineHeightFactor;
//     const totalH = lines.length * lineHeight;
//     let y = startY - totalH / 2 + lineHeight / 2;
//     for (const line of lines) {
//         ctx.fillText(line, cx, y);
//         y += lineHeight;
//     }
//     return totalH;
// }
//
// /* ---------- red icon ---------- */
//
// function iconToRed(img) {
//     const c = document.createElement('canvas');
//     c.width = img.width || img.naturalWidth;
//     c.height = img.height || img.naturalHeight;
//     const ctx = c.getContext('2d', { willReadFrequently: true });
//     ctx.drawImage(img, 0, 0);
//     const imageData = ctx.getImageData(0, 0, c.width, c.height);
//     const d = imageData.data;
//     for (let i = 0; i < d.length; i += 4) {
//         if (d[i + 3] < 20) continue;
//         const gray = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
//         if (gray < 200) {
//             d[i] = 255;
//             d[i + 1] = 0;
//             d[i + 2] = 0;
//         }
//     }
//     ctx.putImageData(imageData, 0, 0);
//     return c;
// }
//
// function layoutPositions352({ hasDesc, hasCal, hasAll }) {
//     const LINE1 = 125;
//     const CAL_Y = 145;
//     const LINE2 = 168;
//     const CENTER_Y = 120; // 3.52" height 240 → middle
//
//     let product_name_y = 40;
//     let product_desc_y = 0;
//     let calories_top = 0;
//     let line1_top = 0;
//     let line2_top = 0;
//
//     if (hasCal && hasAll) {
//         product_name_y = 50;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//         line2_top = LINE2;
//     } else if (hasCal && !hasAll) {
//         product_name_y = 40;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//         line2_top = LINE2;
//     } else if (!hasCal && hasAll) {
//         product_name_y = 40;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         line2_top = LINE2;
//     } else if (hasDesc) {
//         // name + description only
//         product_name_y = 40;
//         product_desc_y = 100;
//     } else {
//         // ★ name only — everything else empty → center
//         product_name_y = CENTER_Y;
//     }
//
//     return { product_name_y, product_desc_y, calories_top, line1_top, line2_top };
// }
//
// /* ---------- allergens: max 5, single row, CONTAINS if < 5 ---------- */
//
// async function drawAllergenRow352(ctx, allergens, line2Top) {
//     const BLE_WIDTH = 360;
//     const list = (allergens || []).slice(0, 6);
//     if (!list.length) return;
//
//     const ICON_W = 48;
//     const ICON_H = 48;
//     const SPACING = 8;
//     const LABEL_GAP = 2;
//
//     // ★ Fixed Y — never depends on remaining height
//     const iconY = (line2Top || 168) + 8;
//
//     const showContains = list.length < 6;
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = '11px Arial';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//         ctx.fillText('CONTAINS', 4, iconY + ICON_H / 2);
//     }
//
//     const shortName = (n) => {
//         const s = String(n || '').toUpperCase();
//         return s.length > 8 ? s.slice(0, 7) + '…' : s;
//     };
//
//     const totalW =
//         list.length * ICON_W + Math.max(0, list.length - 1) * SPACING;
//     let x = Math.floor((BLE_WIDTH - totalW) / 2);
//     if (showContains) x = Math.max(x, 72);
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             ctx.drawImage(iconToRed(icon), x, iconY, ICON_W, ICON_H);
//         }
//         ctx.fillStyle = '#FF0000';
//         // ctx.font = '12px Arial';
//         ctx.font = '700 12px Arial';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(
//             shortName(name),
//             x + ICON_W / 2,
//             iconY + ICON_H + LABEL_GAP,
//             ICON_W + 6
//         );
//         x += ICON_W + SPACING;
//     }
// }
//
// async function drawAllergenRow29(ctx, allergens) {
//     const width = 296;
//     const list = (allergens || []).slice(0, 5);
//     if (!list.length) return;
//
//     const showLabel = list.length < 5;
//     if (showLabel) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 11px Arial';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'alphabetic';
//         ctx.fillText('CONTAINS', 6, 90);
//     }
//
//     const iconW = 32;
//     const iconH = 32;
//     const spacing = 10;
//     const areaStart = showLabel ? 68 : 6;
//     const areaW = width - areaStart - 4;
//     const totalW = list.length * iconW + Math.max(0, list.length - 1) * spacing;
//     let startX = areaStart + Math.max(0, Math.floor((areaW - totalW) / 2));
//     const iconY = 72;
//
//     const shortName = (name) => {
//         const s = String(name || '').toUpperCase();
//         return s.length > 7 ? s.slice(0, 6) + '…' : s;
//     };
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             const redIcon = iconToRed(icon);
//             ctx.drawImage(redIcon, startX, iconY, iconW, iconH);
//         }
//         ctx.fillStyle = '#FF0000';
//         ctx.font = '8px Arial';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(shortName(name), startX + iconW / 2, iconY + iconH + 1, iconW + 6);
//         startX += iconW + spacing;
//     }
// }
//
// /* ---------- draw canvas ---------- */
//
// async function drawProductCanvas(product, displaySize, options = {}) {
//     const sizeKey = displaySize === '2.9' ? '2.9' : '3.52';
//     const { width, height } = SIZES[sizeKey];
//     const canvas = document.createElement('canvas');
//     canvas.width = width;
//     canvas.height = height;
//     const ctx = canvas.getContext('2d', { willReadFrequently: true });
//
//     ctx.fillStyle = '#FFFFFF';
//     ctx.fillRect(0, 0, width, height);
//
//     const name = product.name || product.itemName || '';
//     const desc = product.description || '';
//     const calRaw = product.calories ? String(product.calories).trim() : '';
//     const unit = product.calories_unit || '/100kcal';
//     const allergens = product.allergens || [];
//
//     const hasDesc = !!String(desc).trim();
//     const hasCal = !!calRaw;
//     const hasAll = allergens.length > 0;
//     const cx = width / 2;
//
//     // Name fit (caps rules + wrap max 2 lines)
//     const nameMaxW = width - 16;
//     const nameMaxH = height * 0.28;
//     const nameFit = fitNameText(ctx, name, nameMaxW, nameMaxH);
//
//     // Desc fit
//     let descFit = { fontSize: 18, lines: [] };
//     if (hasDesc) {
//         const descMaxW = width - 16;
//         const descMaxH = height * 0.3;
//         descFit = fitDescText(ctx, desc, descMaxW, descMaxH);
//     }
//
//     if (sizeKey === '3.52') {
//         const pos = layoutPositions352({
//             hasDesc,
//             hasCal,
//             hasAll,
//             nameLines: nameFit.lines.length,
//             descLines: descFit.lines.length,
//         });
//
//         // Name — black, multi-line
//         ctx.fillStyle = '#000000';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'middle';
//         ctx.font = `bold ${nameFit.fontSize}px Arial`;
//         drawCenteredLines(
//             ctx,
//             nameFit.lines,
//             cx,
//             pos.product_name_y,
//             nameFit.fontSize,
//             1.15
//         );
//
//         // Description — black, max 2 lines
//         if (hasDesc && descFit.lines.length) {
//             ctx.fillStyle = '#000000';
//             ctx.font = `${descFit.fontSize}px Arial`;
//             drawCenteredLines(
//                 ctx,
//                 descFit.lines,
//                 cx,
//                 pos.product_desc_y,
//                 descFit.fontSize,
//                 1.2
//             );
//         }
//
//         if (hasCal && pos.calories_top) {
//             const amount = String(calRaw).replace(/[^\d.]/g, '').trim() || String(calRaw).trim();
//             const u = String(product.calories_unit || unit || 'gm').toLowerCase();
//             const per = u === 'ml' ? 'ml' : 'gm';
//
//             // Always include kcal, e.g. 250kcal/100gm
//             let calText;
//             if (/kcal/i.test(String(calRaw)) && /(gm|ml)/i.test(String(calRaw))) {
//                 calText = String(calRaw).trim(); // already full
//             } else {
//                 calText = `${amount}kcal/100${per}`;
//             }
//
//             ctx.fillStyle = '#FF0000';
//             ctx.textAlign = 'center';
//             ctx.textBaseline = 'middle';
//             ctx.font = `bold ${options.calSize || 26}px Arial`;
//             ctx.fillText(calText, cx, pos.calories_top, width - 24);
//         }
//
//         ctx.strokeStyle = '#000000';
//         ctx.lineWidth = 1;
//         if (pos.line1_top) {
//             ctx.beginPath();
//             ctx.moveTo(10, pos.line1_top);
//             ctx.lineTo(width - 10, pos.line1_top);
//             ctx.stroke();
//         }
//         if (pos.line2_top) {
//             ctx.beginPath();
//             ctx.moveTo(10, pos.line2_top);
//             ctx.lineTo(width - 10, pos.line2_top);
//             ctx.stroke();
//         }
//
//         if (hasAll) {
//             await drawAllergenRow352(ctx, allergens, pos.line2_top || 168);
//         }
//     } else {
//         // 2.9"
//         const nameFit29 = fitNameText(ctx, name, width - 14, 40);
//         ctx.fillStyle = '#000000';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'middle';
//         ctx.font = `bold ${nameFit29.fontSize}px Arial`;
//         drawCenteredLines(ctx, nameFit29.lines, cx, 22, nameFit29.fontSize, 1.1);
//
//         if (hasCal) {
//             const calText = /kcal|cal|gm|ml/i.test(calRaw)
//                 ? calRaw
//                 : `${calRaw} ${unit}`;
//             ctx.fillStyle = '#FF0000';
//             ctx.font = `bold ${Math.min(options.calSize || 18, 18)}px Arial`;
//             ctx.fillText(calText, cx, 58, 220);
//         }
//         if (hasAll) await drawAllergenRow29(ctx, allergens);
//     }
//
//     return canvas;
// }
//
// function rotate90AndMirror(source) {
//     const w = source.width;
//     const h = source.height;
//     const out = document.createElement('canvas');
//     out.width = h;
//     out.height = w;
//     const ctx = out.getContext('2d', { willReadFrequently: true });
//     ctx.translate(out.width / 2, out.height / 2);
//     ctx.rotate((90 * Math.PI) / 180);
//     ctx.scale(-1, 1);
//     ctx.drawImage(source, -w / 2, -h / 2);
//     return out;
// }
//
// // Hard thresholds — three colors only, no dither
// const RED_R_MIN = 140;
// const RED_G_MAX = 120;
// const RED_B_MAX = 120;
// const BLACK_GRAY_MAX = 140; // darker than this → black
//
// /** Pure 3-level quantize: white | black | red */
// function quantizePixel(r, g, b, a) {
//     if (a < 20) return 'white';
//
//     // Red first (calories + allergen icons)
//     const isRed =
//         r >= RED_R_MIN &&
//         g <= RED_G_MAX &&
//         b <= RED_B_MAX &&
//         r > g + 25 &&
//         r > b + 25;
//
//     if (isRed) return 'red';
//
//     const gray = 0.299 * r + 0.587 * g + 0.114 * b;
//     if (gray < BLACK_GRAY_MAX) return 'black';
//
//     return 'white';
// }
//
// function bitmapToHexThreeColor(canvas) {
//     const ctx = canvas.getContext('2d', { willReadFrequently: true });
//     const w = canvas.width;
//     const h = canvas.height;
//     const { data } = ctx.getImageData(0, 0, w, h);
//
//     let layerBlack = '';
//     let layerRed = '';
//
//     for (let y = 0; y < h; y++) {
//         for (let x = 0; x < w; x += 8) {
//             let bBlack = 0;
//             let bRed = 0;
//
//             for (let bit = 0; bit < 8; bit++) {
//                 if (x + bit >= w) continue;
//
//                 const i = (y * w + (x + bit)) * 4;
//                 const level = quantizePixel(
//                     data[i],
//                     data[i + 1],
//                     data[i + 2],
//                     data[i + 3]
//                 );
//
//                 if (level === 'red') {
//                     bRed |= 1 << (7 - bit);
//                 } else if (level === 'black') {
//                     bBlack |= 1 << (7 - bit);
//                 }
//                 // white → leave both bits 0 (before invert)
//             }
//
//             // panel polarity: 0 = ink, 1 = white (common threeColor)
//             bBlack ^= 0xff;
//             bRed ^= 0xff;
//
//             layerBlack += bBlack.toString(16).toUpperCase().padStart(2, '0');
//             layerRed += bRed.toString(16).toUpperCase().padStart(2, '0');
//         }
//     }
//
//     return `start#${layerBlack}2A${layerRed}#end`;
// }
//
// export async function generateImageAndHex(product, options = {}) {
//     const displaySize =
//         options.displaySize === '2.9' || options.displaySize === 2.9
//             ? '2.9'
//             : '3.52';
//
//     const canvas = await drawProductCanvas(product, displaySize, options);
//     const dataUrl = canvas.toDataURL('image/png');
//     const rotated = rotate90AndMirror(canvas);
//     const hex = bitmapToHexThreeColor(rotated);
//
//     if (displaySize === '3.52' && hex.length !== 43212) {
//         console.warn('[imageHex] length', hex.length, 'expected 43212');
//     }
//
//     return {
//         dataUrl,
//         hex,
//         width: canvas.width,
//         height: canvas.height,
//         length: hex.length,
//         mode: 'threeColor',
//     };
// }
//
// export default generateImageAndHex;


// import { loadAllergenImage } from './allergenAssets';
// import { loadAppFonts } from '../fonts'; // path: adjust if fonts.js is elsewhere
//
// const SIZES = {
//     '2.9': { width: 296, height: 128 },
//     '3.52': { width: 360, height: 240 },
// };
//
//
// /* ---------- text helpers (same idea as Android) ---------- */
//
// function isAllCaps(str) {
//     const s = String(str || '').trim();
//     if (!s) return false;
//     const letters = s.replace(/[^A-Za-z]/g, '');
//     if (!letters) return false;
//     return letters === letters.toUpperCase();
// }
//
// function isMixedCaps(str) {
//     const s = String(str || '').trim();
//     if (!s || isAllCaps(s)) return false;
//     const letters = s.replace(/[^A-Za-z]/g, '');
//     if (!letters) return false;
//     const hasUpper = /[A-Z]/.test(letters);
//     const hasLower = /[a-z]/.test(letters);
//     return hasUpper && hasLower;
// }
//
// /** Word-wrap like autoSplitText */
// function autoSplitText(text, ctx, maxWidth) {
//     const raw = String(text || '').replace(/\s+/g, ' ').trim();
//     if (!raw) return [];
//
//     const words = raw.split(' ');
//     const lines = [];
//     let current = '';
//
//     for (const word of words) {
//         const test = current ? `${current} ${word}` : word;
//         if (ctx.measureText(test).width <= maxWidth) {
//             current = test;
//         } else {
//             if (current) lines.push(current);
//             // very long single word: hard-split
//             if (ctx.measureText(word).width > maxWidth) {
//                 let chunk = '';
//                 for (const ch of word) {
//                     const t2 = chunk + ch;
//                     if (ctx.measureText(t2).width <= maxWidth) {
//                         chunk = t2;
//                     } else {
//                         if (chunk) lines.push(chunk);
//                         chunk = ch;
//                     }
//                 }
//                 current = chunk;
//             } else {
//                 current = word;
//             }
//         }
//     }
//     if (current) lines.push(current);
//     return lines;
// }
//
// function getWidestLine(lines, ctx) {
//     let max = 0;
//     for (const line of lines) {
//         max = Math.max(max, ctx.measureText(line).width);
//     }
//     return max;
// }
//
// //make format font
// function fitNameText(ctx, productName, maxWidth, maxHeight, fontFamily = 'Arial') {
//     const name = String(productName || '').trim();
//     if (!name) return { fontSize: 24, lines: [] };
//
//     // length counts letters + spaces
//     const len = name.length; // e.g. "Chicken Tikka Masala" → includes spaces
//
//     let nameBaseFontSize;
//     let nameMinFontSize;
//
//     // Scale by length (spaces included). Tune numbers if needed.
//     if (len <= 12) {
//         nameBaseFontSize = 40;
//         nameMinFontSize = 26;
//     } else if (len <= 20) {
//         nameBaseFontSize = 36;
//         nameMinFontSize = 24;
//     } else if (len <= 32) {
//         nameBaseFontSize = 32;
//         nameMinFontSize = 22;
//     } else if (len <= 42) {
//         nameBaseFontSize = 28;
//         nameMinFontSize = 20;
//     } else if (len <= 52) {
//         // up to 52 chars (with spaces)
//         nameBaseFontSize = 24;
//         nameMinFontSize = 18;
//     } else {
//         // longer than 52 → smaller start
//         nameBaseFontSize = 22;
//         nameMinFontSize = 16;
//     }
//
//     // Optional: all-caps a bit smaller (wider glyphs)
//     if (isAllCaps(name)) {
//         nameBaseFontSize = Math.max(nameMinFontSize, nameBaseFontSize - 4);
//     }
//
//     let computed = nameBaseFontSize;
//     let productNameLines = [name];
//     const ff = `"${fontFamily}", Arial, sans-serif`;
//
//     while (computed >= nameMinFontSize) {
//         ctx.font = `bold ${computed}px ${ff}`;
//         let lines = autoSplitText(name, ctx, maxWidth);
//         if (lines.length > 2) lines = lines.slice(0, 2);
//
//         const lineHeight = computed * 1.15;
//         const blockHeight = lines.length * lineHeight;
//         const widest = getWidestLine(lines, ctx);
//
//         if (blockHeight <= maxHeight && widest <= maxWidth) {
//             productNameLines = lines;
//             break;
//         }
//         computed -= 1;
//     }
//
//     // if still too long after min size, keep 2 lines at min size
//     if (computed < nameMinFontSize) {
//         computed = nameMinFontSize;
//         ctx.font = `bold ${computed}px ${ff}`;
//         productNameLines = autoSplitText(name, ctx, maxWidth).slice(0, 2);
//     }
//
//     ctx.font = `bold ${computed}px ${ff}`;
//     return { fontSize: computed, lines: productNameLines };
// }
//
//
// function fitDescText(ctx, productDesc, maxWidth, maxHeight, fontFamily = 'Arial') {
//     const desc = String(productDesc || '').trim();
//     if (!desc) return { fontSize: 18, lines: [] };
//
//     let computed = 18;
//     let productDescLines = [desc];
//     const ff = `"${fontFamily}", Arial, sans-serif`;
//
//     while (computed >= 18) {
//         ctx.font = `${computed}px ${ff}`; // was: Arial
//         let lines = autoSplitText(desc, ctx, maxWidth);
//         if (lines.length > 2) lines = lines.slice(0, 2);
//
//         const lineHeight = computed * 1.2;
//         const blockHeight = lines.length * lineHeight;
//         const widest = getWidestLine(lines, ctx);
//
//         if (blockHeight <= maxHeight && widest <= maxWidth) {
//             productDescLines = lines;
//             break;
//         }
//         computed -= 1;
//     }
//
//     ctx.font = `${computed}px ${ff}`;
//     return { fontSize: computed, lines: productDescLines };
// }
//
// function drawCenteredLines(ctx, lines, cx, startY, fontSize, lineHeightFactor = 1.15) {
//     const lineHeight = fontSize * lineHeightFactor;
//     const totalH = lines.length * lineHeight;
//     let y = startY - totalH / 2 + lineHeight / 2;
//     for (const line of lines) {
//         ctx.fillText(line, cx, y);
//         y += lineHeight;
//     }
//     return totalH;
// }
//
// /* ---------- red icon ---------- */
//
// function iconToRed(img) {
//     const c = document.createElement('canvas');
//     c.width = img.width || img.naturalWidth;
//     c.height = img.height || img.naturalHeight;
//     const ctx = c.getContext('2d', { willReadFrequently: true });
//     ctx.drawImage(img, 0, 0);
//     const imageData = ctx.getImageData(0, 0, c.width, c.height);
//     const d = imageData.data;
//     for (let i = 0; i < d.length; i += 4) {
//         if (d[i + 3] < 20) continue;
//         const gray = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
//         if (gray < 200) {
//             d[i] = 255;
//             d[i + 1] = 0;
//             d[i + 2] = 0;
//         }
//     }
//     ctx.putImageData(imageData, 0, 0);
//     return c;
// }
//
// function layoutPositions352({ hasDesc, hasCal, hasAll }) {
//     const LINE1 = 125;
//     const CAL_Y = 145;
//     const LINE2 = 168;
//     const CENTER_Y = 120; // 3.52" height 240 → middle
//
//     let product_name_y = 40;
//     let product_desc_y = 0;
//     let calories_top = 0;
//     let line1_top = 0;
//     let line2_top = 0;
//
//     if (hasCal && hasAll) {
//         product_name_y = 50;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//         line2_top = LINE2;
//     } else if (hasCal && !hasAll) {
//         product_name_y = 40;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//         line2_top = LINE2;
//     } else if (!hasCal && hasAll) {
//         product_name_y = 40;
//         product_desc_y = hasDesc ? 100 : 0;
//         line1_top = LINE1;
//         line2_top = LINE2;
//     } else if (hasDesc) {
//         // name + description only
//         product_name_y = 40;
//         product_desc_y = 100;
//     } else {
//         // ★ name only — everything else empty → center
//         product_name_y = CENTER_Y;
//     }
//
//     return { product_name_y, product_desc_y, calories_top, line1_top, line2_top };
// }
//
// /* ---------- allergens: max 5, single row, CONTAINS if < 5 ---------- */
//
// async function drawAllergenRow352(ctx, allergens, line2Top) {
//     const BLE_WIDTH = 360;
//     const list = (allergens || []).slice(0, 6);
//     if (!list.length) return;
//
//     const ICON_W = 48;
//     const ICON_H = 48;
//     const SPACING = 8;
//     const LABEL_GAP = 2;
//
//     // ★ Fixed Y — never depends on remaining height
//     const iconY = (line2Top || 168) + 8;
//
//     const showContains = list.length < 6;
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 10px Verdana';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//         ctx.fillText('CONTAINS', 4, iconY + ICON_H / 2);
//     }
//
//     const shortName = (n) => {
//         const s = String(n || '').toUpperCase();
//         return s.length > 8 ? s.slice(0, 7) + '…' : s;
//     };
//
//     const totalW =
//         list.length * ICON_W + Math.max(0, list.length - 1) * SPACING;
//     let x = Math.floor((BLE_WIDTH - totalW) / 2);
//     if (showContains) x = Math.max(x, 72);
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             ctx.drawImage(iconToRed(icon), x, iconY, ICON_W, ICON_H);
//         }
//         ctx.fillStyle = '#FF0000';
//         // ctx.font = '12px Arial';
//         // ctx.font = '700 12px Arial';
//         ctx.font = 'bold 12px Verdana';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(
//             shortName(name),
//             x + ICON_W / 2,
//             iconY + ICON_H + LABEL_GAP,
//             ICON_W + 6
//         );
//         x += ICON_W + SPACING;
//     }
// }
//
// async function drawAllergenRow29(ctx, allergens) {
//     const width = 296;
//     const list = (allergens || []).slice(0, 5);
//     if (!list.length) return;
//
//     const showLabel = list.length < 5;
//     if (showLabel) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 11px Arial';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'alphabetic';
//         ctx.fillText('CONTAINS', 6, 90);
//     }
//
//     const iconW = 32;
//     const iconH = 32;
//     const spacing = 10;
//     const areaStart = showLabel ? 68 : 6;
//     const areaW = width - areaStart - 4;
//     const totalW = list.length * iconW + Math.max(0, list.length - 1) * spacing;
//     let startX = areaStart + Math.max(0, Math.floor((areaW - totalW) / 2));
//     const iconY = 72;
//
//     const shortName = (name) => {
//         const s = String(name || '').toUpperCase();
//         return s.length > 7 ? s.slice(0, 6) + '…' : s;
//     };
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             const redIcon = iconToRed(icon);
//             ctx.drawImage(redIcon, startX, iconY, iconW, iconH);
//         }
//         ctx.fillStyle = '#FF0000';
//         ctx.font = '8px Arial';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(shortName(name), startX + iconW / 2, iconY + iconH + 1, iconW + 6);
//         startX += iconW + spacing;
//     }
// }
//
// /* ---------- draw canvas ---------- */
// async function drawProductCanvas(product, displaySize, options = {}) {
//     const sizeKey = displaySize === '2.9' ? '2.9' : '3.52';
//     const { width, height } = SIZES[sizeKey];
//     const canvas = document.createElement('canvas');
//     canvas.width = width;
//     canvas.height = height;
//     const ctx = canvas.getContext('2d', { willReadFrequently: true });
//
//     ctx.fillStyle = '#FFFFFF';
//     ctx.fillRect(0, 0, width, height);
//
//     const name = product.name || product.itemName || '';
//     const desc = product.description || '';
//     const calRaw = product.calories ? String(product.calories).trim() : '';
//     const unit = product.calories_unit || '/100kcal';
//     const allergens = product.allergens || [];
//
//     // ★ fonts from format settings
//     const nameFont = options.name_font || 'Arial';
//     const descFont = options.desc_font || 'Arial';
//     const calFont = options.calories_font || 'Arial';
//
//     const hasDesc = !!String(desc).trim();
//     const hasCal = !!calRaw;
//     const hasAll = allergens.length > 0;
//     const cx = width / 2;
//
//     const nameMaxW = width - 16;
//     const nameMaxH = height * 0.28;
//     const nameFit = fitNameText(ctx, name, nameMaxW, nameMaxH, nameFont);
//
//     let descFit = { fontSize: 18, lines: [] };
//     if (hasDesc) {
//         const descMaxW = width - 16;
//         const descMaxH = height * 0.3;
//         descFit = fitDescText(ctx, desc, descMaxW, descMaxH, descFont);
//     }
//
//     if (sizeKey === '3.52') {
//         const pos = layoutPositions352({
//             hasDesc,
//             hasCal,
//             hasAll,
//             nameLines: nameFit.lines.length,
//             descLines: descFit.lines.length,
//         });
//
//         // Name
//         ctx.fillStyle = '#000000';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'middle';
//         ctx.font = `bold ${nameFit.fontSize}px "${nameFont}", Arial, sans-serif`;
//         drawCenteredLines(
//             ctx,
//             nameFit.lines,
//             cx,
//             pos.product_name_y,
//             nameFit.fontSize,
//             1.15
//         );
//
//         // Description
//         if (hasDesc && descFit.lines.length) {
//             ctx.fillStyle = '#000000';
//             ctx.font = `${descFit.fontSize}px "${descFont}", Arial, sans-serif`;
//             drawCenteredLines(
//                 ctx,
//                 descFit.lines,
//                 cx,
//                 pos.product_desc_y,
//                 descFit.fontSize,
//                 1.2
//             );
//         }
//
//         // Calories
//         if (hasCal && pos.calories_top) {
//             const amount =
//                 String(calRaw).replace(/[^\d.]/g, '').trim() || String(calRaw).trim();
//             const u = String(product.calories_unit || unit || 'gm').toLowerCase();
//             const per = u === 'ml' ? 'ml' : 'gm';
//
//             let calText;
//             if (/kcal/i.test(String(calRaw)) && /(gm|ml)/i.test(String(calRaw))) {
//                 calText = String(calRaw).trim();
//             } else {
//                 calText = `${amount}kcal/100${per}`;
//             }
//
//             ctx.fillStyle = '#FF0000';
//             ctx.textAlign = 'center';
//             ctx.textBaseline = 'middle';
//             ctx.font = `bold ${options.calSize || 26}px "${calFont}", Arial, sans-serif`;
//             ctx.fillText(calText, cx, pos.calories_top, width - 24);
//         }
//
//         ctx.strokeStyle = '#000000';
//         ctx.lineWidth = 1;
//         if (pos.line1_top) {
//             ctx.beginPath();
//             ctx.moveTo(10, pos.line1_top);
//             ctx.lineTo(width - 10, pos.line1_top);
//             ctx.stroke();
//         }
//         if (pos.line2_top) {
//             ctx.beginPath();
//             ctx.moveTo(10, pos.line2_top);
//             ctx.lineTo(width - 10, pos.line2_top);
//             ctx.stroke();
//         }
//
//         if (hasAll) {
//             await drawAllergenRow352(ctx, allergens, pos.line2_top || 168);
//         }
//     } else {
//         // 2.9"
//         const nameFit29 = fitNameText(ctx, name, width - 14, 40, nameFont);
//         ctx.fillStyle = '#000000';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'middle';
//         ctx.font = `bold ${nameFit29.fontSize}px "${nameFont}", Arial, sans-serif`;
//         drawCenteredLines(ctx, nameFit29.lines, cx, 22, nameFit29.fontSize, 1.1);
//
//         if (hasCal) {
//             const calText = /kcal|cal|gm|ml/i.test(calRaw)
//                 ? calRaw
//                 : `${calRaw} ${unit}`;
//             ctx.fillStyle = '#FF0000';
//             ctx.font = `bold ${Math.min(options.calSize || 18, 18)}px "${calFont}", Arial, sans-serif`;
//             ctx.fillText(calText, cx, 58, 220);
//         }
//         if (hasAll) await drawAllergenRow29(ctx, allergens);
//     }
//
//     return canvas;
// }
//
// function rotate90AndMirror(source) {
//     const w = source.width;
//     const h = source.height;
//     const out = document.createElement('canvas');
//     out.width = h;
//     out.height = w;
//     const ctx = out.getContext('2d', { willReadFrequently: true });
//     ctx.translate(out.width / 2, out.height / 2);
//     ctx.rotate((90 * Math.PI) / 180);
//     ctx.scale(-1, 1);
//     ctx.drawImage(source, -w / 2, -h / 2);
//     return out;
// }
//
// // Hard thresholds — three colors only, no dither
// const RED_R_MIN = 140;
// const RED_G_MAX = 120;
// const RED_B_MAX = 120;
// const BLACK_GRAY_MAX = 140; // darker than this → black
//
// /** Pure 3-level quantize: white | black | red */
// function quantizePixel(r, g, b, a) {
//     if (a < 20) return 'white';
//
//     // Red first (calories + allergen icons)
//     const isRed =
//         r >= RED_R_MIN &&
//         g <= RED_G_MAX &&
//         b <= RED_B_MAX &&
//         r > g + 25 &&
//         r > b + 25;
//
//     if (isRed) return 'red';
//
//     const gray = 0.299 * r + 0.587 * g + 0.114 * b;
//     if (gray < BLACK_GRAY_MAX) return 'black';
//
//     return 'white';
// }
//
// function bitmapToHexThreeColor(canvas) {
//     const ctx = canvas.getContext('2d', { willReadFrequently: true });
//     const w = canvas.width;
//     const h = canvas.height;
//     const { data } = ctx.getImageData(0, 0, w, h);
//
//     let layerBlack = '';
//     let layerRed = '';
//
//     for (let y = 0; y < h; y++) {
//         for (let x = 0; x < w; x += 8) {
//             let bBlack = 0;
//             let bRed = 0;
//
//             for (let bit = 0; bit < 8; bit++) {
//                 if (x + bit >= w) continue;
//
//                 const i = (y * w + (x + bit)) * 4;
//                 const level = quantizePixel(
//                     data[i],
//                     data[i + 1],
//                     data[i + 2],
//                     data[i + 3]
//                 );
//
//                 if (level === 'red') {
//                     bRed |= 1 << (7 - bit);
//                 } else if (level === 'black') {
//                     bBlack |= 1 << (7 - bit);
//                 }
//                 // white → leave both bits 0 (before invert)
//             }
//
//             // panel polarity: 0 = ink, 1 = white (common threeColor)
//             bBlack ^= 0xff;
//             bRed ^= 0xff;
//
//             layerBlack += bBlack.toString(16).toUpperCase().padStart(2, '0');
//             layerRed += bRed.toString(16).toUpperCase().padStart(2, '0');
//         }
//     }
//
//     return `start#${layerBlack}2A${layerRed}#end`;
// }
//
// export async function generateImageAndHex(product, options = {}) {
//     await loadAppFonts();
//     const displaySize =
//         options.displaySize === '2.9' || options.displaySize === 2.9
//             ? '2.9'
//             : '3.52';
//
//     const canvas = await drawProductCanvas(product, displaySize, options);
//     const dataUrl = canvas.toDataURL('image/png');
//     const rotated = rotate90AndMirror(canvas);
//     const hex = bitmapToHexThreeColor(rotated);
//
//     if (displaySize === '3.52' && hex.length !== 43212) {
//         console.warn('[imageHex] length', hex.length, 'expected 43212');
//     }
//
//     return {
//         dataUrl,
//         hex,
//         width: canvas.width,
//         height: canvas.height,
//         length: hex.length,
//         mode: 'threeColor',
//     };
// }
//
// export default generateImageAndHex;


import { loadAllergenImage } from './allergenAssets';
import { loadAppFonts } from '../fonts'; // path: adjust if fonts.js is elsewhere

const SIZES = {
    '2.9': { width: 296, height: 128 },
    '3.52': { width: 360, height: 240 },
};


/* ---------- text helpers (same idea as Android) ---------- */

function isAllCaps(str) {
    const s = String(str || '').trim();
    if (!s) return false;
    const letters = s.replace(/[^A-Za-z]/g, '');
    if (!letters) return false;
    return letters === letters.toUpperCase();
}

function isMixedCaps(str) {
    const s = String(str || '').trim();
    if (!s || isAllCaps(s)) return false;
    const letters = s.replace(/[^A-Za-z]/g, '');
    if (!letters) return false;
    const hasUpper = /[A-Z]/.test(letters);
    const hasLower = /[a-z]/.test(letters);
    return hasUpper && hasLower;
}

/** Word-wrap like autoSplitText */
function autoSplitText(text, ctx, maxWidth) {
    const raw = String(text || '').replace(/\s+/g, ' ').trim();
    if (!raw) return [];

    const words = raw.split(' ');
    const lines = [];
    let current = '';

    for (const word of words) {
        const test = current ? `${current} ${word}` : word;
        if (ctx.measureText(test).width <= maxWidth) {
            current = test;
        } else {
            if (current) lines.push(current);
            // very long single word: hard-split
            if (ctx.measureText(word).width > maxWidth) {
                let chunk = '';
                for (const ch of word) {
                    const t2 = chunk + ch;
                    if (ctx.measureText(t2).width <= maxWidth) {
                        chunk = t2;
                    } else {
                        if (chunk) lines.push(chunk);
                        chunk = ch;
                    }
                }
                current = chunk;
            } else {
                current = word;
            }
        }
    }
    if (current) lines.push(current);
    return lines;
}

function getWidestLine(lines, ctx) {
    let max = 0;
    for (const line of lines) {
        max = Math.max(max, ctx.measureText(line).width);
    }
    return max;
}

//make format font
function fitNameText(ctx, productName, maxWidth, maxHeight, fontFamily = 'Arial') {
    const name = String(productName || '').trim();
    if (!name) return { fontSize: 24, lines: [] };

    // length counts letters + spaces
    const len = name.length; // e.g. "Chicken Tikka Masala" → includes spaces

    let nameBaseFontSize;
    let nameMinFontSize;

    // Scale by length (spaces included). Tune numbers if needed.
    if (len <= 12) {
        nameBaseFontSize = 40;
        nameMinFontSize = 26;
    } else if (len <= 20) {
        nameBaseFontSize = 36;
        nameMinFontSize = 24;
    } else if (len <= 32) {
        nameBaseFontSize = 32;
        nameMinFontSize = 22;
    } else if (len <= 42) {
        nameBaseFontSize = 28;
        nameMinFontSize = 20;
    } else if (len <= 52) {
        // up to 52 chars (with spaces)
        nameBaseFontSize = 24;
        nameMinFontSize = 18;
    } else {
        // longer than 52 → smaller start
        nameBaseFontSize = 22;
        nameMinFontSize = 16;
    }

    // Optional: all-caps a bit smaller (wider glyphs)
    if (isAllCaps(name)) {
        nameBaseFontSize = Math.max(nameMinFontSize, nameBaseFontSize - 4);
    }

    let computed = nameBaseFontSize;
    let productNameLines = [name];
    const ff = `"${fontFamily}", Arial, sans-serif`;

    while (computed >= nameMinFontSize) {
        ctx.font = `bold ${computed}px ${ff}`;
        let lines = autoSplitText(name, ctx, maxWidth);
        if (lines.length > 2) lines = lines.slice(0, 2);

        const lineHeight = computed * 1.15;
        const blockHeight = lines.length * lineHeight;
        const widest = getWidestLine(lines, ctx);

        if (blockHeight <= maxHeight && widest <= maxWidth) {
            productNameLines = lines;
            break;
        }
        computed -= 1;
    }

    // if still too long after min size, keep 2 lines at min size
    if (computed < nameMinFontSize) {
        computed = nameMinFontSize;
        ctx.font = `bold ${computed}px ${ff}`;
        productNameLines = autoSplitText(name, ctx, maxWidth).slice(0, 2);
    }

    ctx.font = `bold ${computed}px ${ff}`;
    return { fontSize: computed, lines: productNameLines };
}


function fitDescText(ctx, productDesc, maxWidth, maxHeight, fontFamily = 'Arial') {
    const desc = String(productDesc || '').trim();
    if (!desc) return { fontSize: 18, lines: [] };

    let computed = 18;
    let productDescLines = [desc];
    const ff = `"${fontFamily}", Arial, sans-serif`;

    while (computed >= 18) {
        ctx.font = `${computed}px ${ff}`; // was: Arial
        let lines = autoSplitText(desc, ctx, maxWidth);
        if (lines.length > 2) lines = lines.slice(0, 2);

        const lineHeight = computed * 1.2;
        const blockHeight = lines.length * lineHeight;
        const widest = getWidestLine(lines, ctx);

        if (blockHeight <= maxHeight && widest <= maxWidth) {
            productDescLines = lines;
            break;
        }
        computed -= 1;
    }

    ctx.font = `${computed}px ${ff}`;
    return { fontSize: computed, lines: productDescLines };
}

function drawCenteredLines(ctx, lines, cx, startY, fontSize, lineHeightFactor = 1.15) {
    const lineHeight = fontSize * lineHeightFactor;
    const totalH = lines.length * lineHeight;
    let y = startY - totalH / 2 + lineHeight / 2;
    for (const line of lines) {
        ctx.fillText(line, cx, y);
        y += lineHeight;
    }
    return totalH;
}

/* ---------- red icon ---------- */

function iconToRed(img) {
    const c = document.createElement('canvas');
    c.width = img.width || img.naturalWidth;
    c.height = img.height || img.naturalHeight;
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0);
    const imageData = ctx.getImageData(0, 0, c.width, c.height);
    const d = imageData.data;
    for (let i = 0; i < d.length; i += 4) {
        if (d[i + 3] < 20) continue;
        const gray = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
        if (gray < 200) {
            d[i] = 255;
            d[i + 1] = 0;
            d[i + 2] = 0;
        }
    }
    ctx.putImageData(imageData, 0, 0);
    return c;
}

function layoutPositions352({ hasDesc, hasCal, hasAll }) {
    const LINE1 = 125;
    const CAL_Y = 145;
    const LINE2 = 168;
    const CENTER_Y = 120; // 3.52" height 240 → middle

    let product_name_y = 40;
    let product_desc_y = 0;
    let calories_top = 0;
    let line1_top = 0;
    let line2_top = 0;

    if (hasCal && hasAll) {
        product_name_y = 50;
        product_desc_y = hasDesc ? 100 : 0;
        line1_top = LINE1;
        calories_top = CAL_Y;
        line2_top = LINE2;
    } else if (hasCal && !hasAll) {
        product_name_y = 40;
        product_desc_y = hasDesc ? 100 : 0;
        line1_top = LINE1;
        calories_top = CAL_Y;
        line2_top = LINE2;
    } else if (!hasCal && hasAll) {
        product_name_y = 40;
        product_desc_y = hasDesc ? 100 : 0;
        line1_top = LINE1;
        line2_top = LINE2;
    } else if (hasDesc) {
        // name + description only
        product_name_y = 40;
        product_desc_y = 100;
    } else {
        // ★ name only — everything else empty → center
        product_name_y = CENTER_Y;
    }

    return { product_name_y, product_desc_y, calories_top, line1_top, line2_top };
}

function layoutPositions29({ hasCal, hasAll }) {
    const LINE1 = 60;
    const CAL_Y = 74;
    const LINE2 = 85;
    const CENTER_Y = 64;

    let product_name_y = 28;
    let calories_top = 0;
    let line1_top = 0;
    let line2_top = 0;

    if (hasCal && hasAll) {
        product_name_y = 30;
        line1_top = LINE1;
        calories_top = CAL_Y;
        line2_top = LINE2;
    } else if (hasCal && !hasAll) {
        product_name_y = 28;
        line1_top = LINE1;
        calories_top = CAL_Y;
    } else if (!hasCal && hasAll) {
        product_name_y = 28;
        line1_top = LINE1;
        line2_top = LINE2;
    } else {
        // name only
        product_name_y = CENTER_Y;
    }

    return { product_name_y, calories_top, line1_top, line2_top };
}

/* ---------- allergens: max 5, single row, CONTAINS if < 5 ---------- */

// async function drawAllergenRow352(ctx, allergens, line2Top) {
//     const BLE_WIDTH = 360;
//     const list = (allergens || []).slice(0, 6);
//     if (!list.length) return;
//
//     const ICON_W = 48;
//     const ICON_H = 48;
//     const SPACING = 8;
//     const LABEL_GAP = 2;
//
//     // ★ Fixed Y — never depends on remaining height
//     const iconY = (line2Top || 168) + 8;
//
//     const showContains = list.length < 6;
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 10px Verdana';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//         ctx.fillText('CONTAINS', 4, iconY + ICON_H / 2);
//     }
//
//     const shortName = (n) => {
//         const s = String(n || '').toUpperCase();
//         return s.length > 8 ? s.slice(0, 7) + '…' : s;
//     };
//
//     const totalW =
//         list.length * ICON_W + Math.max(0, list.length - 1) * SPACING;
//     let x = Math.floor((BLE_WIDTH - totalW) / 2);
//     if (showContains) x = Math.max(x, 72);
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             ctx.drawImage(iconToRed(icon), x, iconY, ICON_W, ICON_H);
//         }
//         ctx.fillStyle = '#FF0000';
//         // ctx.font = '12px Arial';
//         // ctx.font = '700 12px Arial';
//         ctx.font = 'bold 12px Verdana';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(
//             shortName(name),
//             x + ICON_W / 2,
//             iconY + ICON_H + LABEL_GAP,
//             ICON_W + 6
//         );
//         x += ICON_W + SPACING;
//     }
// }


async function drawAllergenRow352(ctx, allergens, line2Top) {
    const width = 360;

    // ==========================================
    // CLEAN ALLERGEN LIST
    // ==========================================

    let list = (allergens || [])
        .map((a) => String(a).trim().toUpperCase())
        .filter(Boolean);

    if (!list.length) return;

    // ==========================================
    // CHECK SPECIAL ALLERGEN TYPES
    // ==========================================

    const hasCrustacean = list.some(
        (n) =>
            n === 'CRUSTACEAN' ||
            n === 'CRUSTACEANS' ||
            n.includes('CRUSTACEAN')
    );

    const hasAllergenFree = list.some(
        (n) =>
            n === 'ALLERGENFREE' ||
            n === 'ALLERGEN FREE'
    );

    // ==========================================
    // MAXIMUM ICONS
    //
    // Normal                    → 6
    // CRUSTACEAN                → 4
    // ALLERGENFREE              → 4
    // CRUSTACEAN + ALLERGENFREE → 5
    // ==========================================

    let maxIcons;

    if (hasCrustacean && hasAllergenFree) {
        maxIcons = 5;
    } else if (hasCrustacean || hasAllergenFree) {
        maxIcons = 4;
    } else {
        maxIcons = 6;
    }

    list = list.slice(0, maxIcons);

    if (!list.length) return;

    // ==========================================
    // ICON SETTINGS
    // ==========================================

    const ICON_W = 48;
    const ICON_H = 48;

    const LABEL_GAP = 2;

    // Small gap between items.
    // We automatically reduce it if necessary.
    let ITEM_GAP = 6;

    const SIDE_MARGIN = 4;

    // Fixed Y
    const iconY = (line2Top || 168) + 8;

    // ==========================================
    // CONTAINS
    // ==========================================

    const showContains =
        !hasCrustacean && list.length < 6;

    if (showContains) {
        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 10px Verdana';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';

        ctx.fillText(
            'CONTAINS',
            4,
            iconY + ICON_H / 2
        );
    }

    // ==========================================
    // LABEL FITTING
    // ==========================================

    const MAX_FONT_SIZE = 12;
    const MIN_FONT_SIZE = 7;

    let fontSize = MAX_FONT_SIZE;
    let totalWidth = 0;
    let itemWidths = [];

    // ==========================================
    // CALCULATE TOTAL WIDTH
    // ==========================================

    const calculateWidths = () => {
        ctx.font = `bold ${fontSize}px Verdana`;

        itemWidths = list.map((name) => {
            const labelWidth =
                ctx.measureText(name).width;

            return Math.max(
                ICON_W,
                labelWidth
            );
        });

        totalWidth =
            itemWidths.reduce(
                (sum, value) => sum + value,
                0
            ) +
            Math.max(0, list.length - 1) *
            ITEM_GAP;
    };

    calculateWidths();

    // ==========================================
    // REDUCE FONT UNTIL EVERYTHING FITS
    // ==========================================

    while (
        totalWidth >
        width - SIDE_MARGIN * 2 &&
        fontSize > MIN_FONT_SIZE
        ) {
        fontSize--;

        calculateWidths();
    }

    // ==========================================
    // IF STILL TOO WIDE
    // REDUCE ITEM GAP
    // ==========================================

    while (
        totalWidth >
        width - SIDE_MARGIN * 2 &&
        ITEM_GAP > 0
        ) {
        ITEM_GAP--;

        calculateWidths();
    }

    // ==========================================
    // FINAL WIDTH CHECK
    // ==========================================

    if (totalWidth > width - SIDE_MARGIN * 2) {
        // At this point even the smallest font
        // and zero gap are not enough.
        //
        // Scale the entire layout slightly.
        const availableWidth =
            width - SIDE_MARGIN * 2;

        const scale =
            availableWidth / totalWidth;

        itemWidths = itemWidths.map(
            (value) => value * scale
        );

        totalWidth = availableWidth;
    }

    // ==========================================
    // CENTER THE WHOLE ROW
    // ==========================================

    let currentLeft =
        (width - totalWidth) / 2;

    // Never allow left overflow
    currentLeft = Math.max(
        SIDE_MARGIN,
        currentLeft
    );

    // ==========================================
    // CONTAINS SAFETY
    // ==========================================

    if (showContains) {
        const containsRight = 68;

        if (currentLeft < containsRight) {
            currentLeft = containsRight;
        }
    }

    // ==========================================
    // DRAW RIGHT → LEFT
    //
    // IMPORTANT:
    // First item in array is RIGHTMOST.
    //
    // Example:
    //
    // list:
    // [
    //   CRUSTACEAN,
    //   BEEF,
    //   CHILLI
    // ]
    //
    // Display:
    //
    // CHILLI   BEEF   CRUSTACEAN
    //  LEFT             RIGHT
    // ==========================================

    // Build positions from LEFT → RIGHT first
    const positions = [];

    let left = currentLeft;

    for (let i = list.length - 1; i >= 0; i--) {
        const itemWidth = itemWidths[i];

        const centerX =
            left + itemWidth / 2;

        positions[i] = {
            centerX,
            itemWidth
        };

        left += itemWidth + ITEM_GAP;
    }

    // ==========================================
    // DRAW USING ORIGINAL ARRAY ORDER
    // RIGHT → LEFT
    // ==========================================

    for (let i = 0; i < list.length; i++) {
        const name = list[i];

        const position = positions[i];

        const centerX = position.centerX;

        const iconX =
            centerX - ICON_W / 2;

        // ======================================
        // LOAD ICON
        // ======================================

        const icon =
            await loadAllergenImage(name);

        if (icon) {
            ctx.drawImage(
                iconToRed(icon),
                iconX,
                iconY,
                ICON_W,
                ICON_H
            );
        }

        // ======================================
        // FULL LABEL
        // ======================================

        ctx.fillStyle = '#FF0000';

        ctx.font =
            `bold ${fontSize}px Verdana`;

        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';

        ctx.fillText(
            name,
            centerX,
            iconY + ICON_H + LABEL_GAP
        );
    }
}

// async function drawAllergenRow29(ctx, allergens, line2Top) {
//     const width = 296;
//     const list = (allergens || []).slice(0, 5); // 2.9: max 5
//     if (!list.length) return;
//
//     const ICON_W = 28;
//     const ICON_H = 28;
//     const SPACING = 25;
//     const LABEL_GAP = 1;
//     const iconY = (line2Top || 94) + 2;
//
//     const showContains = list.length < 8;
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 9px Verdana';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//         ctx.fillText('CONTAINS', 3, iconY + ICON_H / 2);
//     }
//
//     const shortName = (n) => {
//         const s = String(n || '').toUpperCase();
//         return s.length > 6 ? s.slice(0, 5) + '…' : s;
//     };
//
//     const totalW = list.length * ICON_W + Math.max(0, list.length - 1) * SPACING;
//     let x = Math.floor((width - totalW) / 2);
//     if (showContains) x = Math.max(x, 58);
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//         if (icon) {
//             ctx.drawImage(iconToRed(icon), x, iconY, ICON_W, ICON_H);
//         }
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 8px Verdana';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//         ctx.fillText(
//             shortName(name),
//             x + ICON_W / 2,
//             iconY + ICON_H + LABEL_GAP,
//             ICON_W + 4
//         );
//         x += ICON_W + SPACING;
//     }
// }

// async function drawAllergenRow29(ctx, allergens, line2Top) {
//     const width = 296;
//
//     let list = (allergens || [])
//         .map((a) => String(a).trim().toUpperCase())
//         .filter(Boolean);
//
//     // Check CRUSTACEAN
//     const hasCrustacean = list.some(
//         (n) =>
//             n === 'CRUSTACEAN' ||
//             n === 'CRUSTACEANS' ||
//             n.includes('CRUSTACEAN')
//     );
//
//     // Check ALLERGENFREE
//     const hasAllergenFree = list.some(
//         (n) =>
//             n === 'ALLERGENFREE' ||
//             n === 'ALLERGEN FREE'
//     );
//
//     // CRUSTACEAN or ALLERGENFREE → max 3
//     const isThreeIconMode =
//         hasCrustacean || hasAllergenFree;
//
//     const maxIcons = isThreeIconMode ? 4 : 6;
//
//     list = list.slice(0, maxIcons);
//
//     if (!list.length) return;
//
//     const ICON_W = 28;
//     const ICON_H = 28;
//
//     // Larger gap for 3 icons
//     const SPACING = isThreeIconMode ? 45 : 23;
//
//     const LABEL_GAP = 1;
//     const iconY = (line2Top || 94) + 2;
//
//     // Hide CONTAINS when CRUSTACEAN
//     const showContains =
//         !hasCrustacean && list.length < 5;
//
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 9px Verdana';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//
//         ctx.fillText(
//             'CONTAINS',
//             3,
//             iconY + ICON_H / 2
//         );
//     }
//
//     // ==========================================
//     // RIGHT-TO-LEFT POSITIONING
//     // ==========================================
//
//     const RIGHT_MARGIN = 6;
//
//     // First selected allergen starts on RIGHT
//     let x = width - RIGHT_MARGIN - ICON_W;
//
//     // ==========================================
//     // DRAW ALLERGENS
//     // ==========================================
//
//     for (const name of list) {
//         const icon = await loadAllergenImage(name);
//
//         if (icon) {
//             ctx.drawImage(
//                 iconToRed(icon),
//                 x,
//                 iconY,
//                 ICON_W,
//                 ICON_H
//             );
//         }
//
//         // Full allergen name
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 8px Verdana';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//
//         ctx.fillText(
//             name,
//             x + ICON_W / 2,
//             iconY + ICON_H + LABEL_GAP
//         );
//
//         // Move RIGHT → LEFT
//         x -= ICON_W + SPACING;
//     }
// }


async function drawAllergenRow29(ctx, allergens, line2Top) {
    const width = 296;

    let list = (allergens || [])
        .map((a) => String(a).trim().toUpperCase())
        .filter(Boolean);

    // ==========================================
    // CHECK SPECIAL ALLERGEN TYPES
    // ==========================================

    const hasCrustacean = list.some(
        (n) =>
            n === 'CRUSTACEAN' ||
            n === 'CRUSTACEANS' ||
            n.includes('CRUSTACEAN')
    );

    const hasAllergenFree = list.some(
        (n) =>
            n === 'ALLERGENFREE' ||
            n === 'ALLERGEN FREE'
    );

    // CRUSTACEAN or ALLERGENFREE → maximum 4 icons
    const isFourIconMode =
        hasCrustacean || hasAllergenFree;

    const maxIcons = isFourIconMode ? 4 : 6;

    list = list.slice(0, maxIcons);

    if (!list.length) return;

    // ==========================================
    // ICON SETTINGS
    // ==========================================

    const ICON_W = 28;
    const ICON_H = 28;

    // Larger gap for CRUSTACEAN / ALLERGENFREE
    const SPACING = isFourIconMode ? 45 : 23;

    const LABEL_GAP = 1;
    const RIGHT_MARGIN = 6;

    const iconY = (line2Top || 94) + 2;

    // ==========================================
    // CONTAINS
    // ==========================================

    const showContains =
        !hasCrustacean && list.length < 5;

    if (showContains) {
        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 9px Verdana';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';

        ctx.fillText(
            'CONTAINS',
            3,
            iconY + ICON_H / 2
        );
    }

    // ==========================================
    // FULL LABEL FONT
    // ==========================================

    ctx.font = 'bold 8px Verdana';

    // Measure every full label
    const labelWidths = list.map((name) =>
        ctx.measureText(name).width
    );

    // ==========================================
    // RIGHT-TO-LEFT POSITIONING
    // ==========================================

    /*
     * First item in the array must be on RIGHT.
     *
     * Example:
     *
     * list = [CRUSTACEAN, BEEF, CHILLI]
     *
     *             CHILLI   BEEF   CRUSTACEAN
     *               3rd     2nd      1st
     *               LEFT             RIGHT
     */

    const totalIconW =
        list.length * ICON_W +
        Math.max(0, list.length - 1) * SPACING;

    // Rightmost label must stay inside canvas
    const firstLabelWidth = labelWidths[0];

    const rightLimit =
        width -
        RIGHT_MARGIN -
        firstLabelWidth / 2;

    // Rightmost icon center
    let rightCenter = Math.min(
        width - RIGHT_MARGIN - ICON_W / 2,
        rightLimit
    );

    // ==========================================
    // CHECK LEFT SIDE
    // ==========================================

    const leftmostCenter =
        rightCenter -
        (list.length - 1) * (ICON_W + SPACING);

    const lastLabelWidth =
        labelWidths[labelWidths.length - 1];

    const leftLimit =
        lastLabelWidth / 2 + 2;

    // If left side goes outside, shift entire row right/left
    if (leftmostCenter < leftLimit) {
        rightCenter += leftLimit - leftmostCenter;
    }

    // ==========================================
    // IF CONTAINS IS SHOWN
    // KEEP FIRST ICON GROUP AWAY FROM CONTAINS
    // ==========================================

    if (showContains) {
        const containsRight = 55;

        const currentLeft =
            rightCenter -
            (list.length - 1) * (ICON_W + SPACING);

        if (currentLeft < containsRight) {
            rightCenter += containsRight - currentLeft;
        }
    }

    // ==========================================
    // FINAL SAFETY CHECK
    // ==========================================

    // Make sure rightmost label does not overflow
    const maxRightCenter =
        width -
        RIGHT_MARGIN -
        firstLabelWidth / 2;

    if (rightCenter > maxRightCenter) {
        rightCenter = maxRightCenter;
    }

    // Start with FIRST allergen on RIGHT
    let x = rightCenter - ICON_W / 2;

    // ==========================================
    // DRAW RIGHT → LEFT
    // ==========================================

    for (let i = 0; i < list.length; i++) {
        const name = list[i];

        const icon = await loadAllergenImage(name);

        if (icon) {
            ctx.drawImage(
                iconToRed(icon),
                x,
                iconY,
                ICON_W,
                ICON_H
            );
        }

        // ======================================
        // FULL LABEL — NO TRUNCATION
        // ======================================

        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 8px Verdana';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';

        ctx.fillText(
            name,
            x + ICON_W / 2,
            iconY + ICON_H + LABEL_GAP
        );

        // Move RIGHT → LEFT
        x -= ICON_W + SPACING;
    }
}

/* ---------- draw canvas ---------- */
async function drawProductCanvas(product, displaySize, options = {}) {
    const sizeKey = displaySize === '2.9' ? '2.9' : '3.52';
    const { width, height } = SIZES[sizeKey];
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });

    ctx.fillStyle = '#ff0000';
    ctx.fillRect(0, 0, width, height);

    const name = product.name || product.itemName || '';
    const desc = product.description || '';
    const calRaw = product.calories ? String(product.calories).trim() : '';
    const unit = product.calories_unit || '/100kcal';
    const allergens = product.allergens || [];

    // ★ fonts from format settings
    const nameFont = options.name_font || 'Arial';
    const descFont = options.desc_font || 'Arial';
    const calFont = options.calories_font || 'Arial';

    const hasDesc = !!String(desc).trim();
    const hasCal = !!calRaw;
    const hasAll = allergens.length > 0;
    const cx = width / 2;

    const nameMaxW = width - 16;
    const nameMaxH = height * 0.28;
    const nameFit = fitNameText(ctx, name, nameMaxW, nameMaxH, nameFont);

    let descFit = { fontSize: 18, lines: [] };
    if (hasDesc) {
        const descMaxW = width - 16;
        const descMaxH = height * 0.3;
        descFit = fitDescText(ctx, desc, descMaxW, descMaxH, descFont);
    }

    if (sizeKey === '3.52') {
        const pos = layoutPositions352({
            hasDesc,
            hasCal,
            hasAll,
            nameLines: nameFit.lines.length,
            descLines: descFit.lines.length,
        });

        // Name
        ctx.fillStyle = '#000000';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = `bold ${nameFit.fontSize}px "${nameFont}", Arial, sans-serif`;
        drawCenteredLines(
            ctx,
            nameFit.lines,
            cx,
            pos.product_name_y,
            nameFit.fontSize,
            1.15
        );

        // Description
        if (hasDesc && descFit.lines.length) {
            ctx.fillStyle = '#000000';
            ctx.font = `${descFit.fontSize}px "${descFont}", Arial, sans-serif`;
            drawCenteredLines(
                ctx,
                descFit.lines,
                cx,
                pos.product_desc_y,
                descFit.fontSize,
                1.2
            );
        }

        // Calories
        if (hasCal && pos.calories_top) {
            const amount =
                String(calRaw).replace(/[^\d.]/g, '').trim() || String(calRaw).trim();
            const u = String(product.calories_unit || unit || 'gm').toLowerCase();
            const per = u === 'ml' ? 'ml' : 'gm';

            let calText;
            if (/kcal/i.test(String(calRaw)) && /(gm|ml)/i.test(String(calRaw))) {
                calText = String(calRaw).trim();
            } else {
                calText = `${amount}kcal/100${per}`;
            }

            ctx.fillStyle = '#FF0000';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = `bold ${options.calSize || 26}px "${calFont}", Arial, sans-serif`;
            ctx.fillText(calText, cx, pos.calories_top, width - 24);
        }

        ctx.strokeStyle = '#000000';
        ctx.lineWidth = 1;
        if (pos.line1_top) {
            ctx.beginPath();
            ctx.moveTo(10, pos.line1_top);
            ctx.lineTo(width - 10, pos.line1_top);
            ctx.stroke();
        }
        if (pos.line2_top) {
            ctx.beginPath();
            ctx.moveTo(10, pos.line2_top);
            ctx.lineTo(width - 10, pos.line2_top);
            ctx.stroke();
        }

        if (hasAll) {
            await drawAllergenRow352(ctx, allergens, pos.line2_top || 168);
        }
    } else {
        // 2.9" — no description
        const pos = layoutPositions29({ hasCal, hasAll });

        const nameFit29 = fitNameText(ctx, name, width - 12, height * 0.4, nameFont);

        ctx.fillStyle = '#000000';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = `bold ${nameFit29.fontSize}px "${nameFont}", Arial, sans-serif`;
        drawCenteredLines(
            ctx,
            nameFit29.lines,
            cx,
            pos.product_name_y,
            nameFit29.fontSize,
            1.1
        );

        if (hasCal && pos.calories_top) {
            const amount =
                String(calRaw).replace(/[^\d.]/g, '').trim() || String(calRaw).trim();
            const u = String(product.calories_unit || unit || 'gm').toLowerCase();
            const per = u === 'ml' ? 'ml' : 'gm';

            let calText;
            if (/kcal/i.test(String(calRaw)) && /(gm|ml)/i.test(String(calRaw))) {
                calText = String(calRaw).trim();
            } else {
                calText = `${amount}kcal/100${per}`;
            }

            ctx.fillStyle = '#FF0000';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = `bold ${Math.min(options.calSize || 16, 16)}px "${calFont}", Arial, sans-serif`;
            ctx.fillText(calText, cx, pos.calories_top, width - 16);
        }

        ctx.strokeStyle = '#000000';
        ctx.lineWidth = 1;
        if (pos.line1_top) {
            ctx.beginPath();
            ctx.moveTo(6, pos.line1_top);
            ctx.lineTo(width - 6, pos.line1_top);
            ctx.stroke();
        }
        if (pos.line2_top) {
            ctx.beginPath();
            ctx.moveTo(6, pos.line2_top);
            ctx.lineTo(width - 6, pos.line2_top);
            ctx.stroke();
        }

        if (hasAll) {
            await drawAllergenRow29(ctx, allergens, pos.line2_top || 94);
        }
    }

    return canvas;
}

function rotate90AndMirror(source) {
    const w = source.width;
    const h = source.height;
    const out = document.createElement('canvas');
    out.width = h;
    out.height = w;
    const ctx = out.getContext('2d', { willReadFrequently: true });
    ctx.translate(out.width / 2, out.height / 2);
    ctx.rotate((90 * Math.PI) / 180);
    ctx.scale(-1, 1);
    ctx.drawImage(source, -w / 2, -h / 2);
    return out;
}

// Hard thresholds — three colors only, no dither
const RED_R_MIN = 140;
const RED_G_MAX = 120;
const RED_B_MAX = 120;
const BLACK_GRAY_MAX = 140; // darker than this → black

/** Pure 3-level quantize: white | black | red */
function quantizePixel(r, g, b, a) {
    if (a < 20) return 'white';

    // Red first (calories + allergen icons)
    const isRed =
        r >= RED_R_MIN &&
        g <= RED_G_MAX &&
        b <= RED_B_MAX &&
        r > g + 25 &&
        r > b + 25;

    if (isRed) return 'red';

    const gray = 0.299 * r + 0.587 * g + 0.114 * b;
    if (gray < BLACK_GRAY_MAX) return 'black';

    return 'white';
}

function bitmapToHexThreeColor(canvas) {
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    const w = canvas.width;
    const h = canvas.height;
    const { data } = ctx.getImageData(0, 0, w, h);

    let layerBlack = '';
    let layerRed = '';

    for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x += 8) {
            let bBlack = 0;
            let bRed = 0;

            for (let bit = 0; bit < 8; bit++) {
                if (x + bit >= w) continue;

                const i = (y * w + (x + bit)) * 4;
                const level = quantizePixel(
                    data[i],
                    data[i + 1],
                    data[i + 2],
                    data[i + 3]
                );

                if (level === 'red') {
                    bRed |= 1 << (7 - bit);
                } else if (level === 'black') {
                    bBlack |= 1 << (7 - bit);
                }
                // white → leave both bits 0 (before invert)
            }

            // panel polarity: 0 = ink, 1 = white (common threeColor)
            bBlack ^= 0xff;
            bRed ^= 0xff;

            layerBlack += bBlack.toString(16).toUpperCase().padStart(2, '0');
            layerRed += bRed.toString(16).toUpperCase().padStart(2, '0');
        }
    }

    return `start#${layerBlack}2A${layerRed}#end`;
}

export async function generateImageAndHex(product, options = {}) {
    await loadAppFonts();
    const displaySize =
        options.displaySize === '2.9' || options.displaySize === 2.9
            ? '2.9'
            : '3.52';

    const canvas = await drawProductCanvas(product, displaySize, options);
    const dataUrl = canvas.toDataURL('image/png');
    const rotated = rotate90AndMirror(canvas);
    const hex = bitmapToHexThreeColor(rotated);

    if (displaySize === '3.52' && hex.length !== 43212) {
        console.warn('[imageHex] length', hex.length, 'expected 43212');
    }

    return {
        dataUrl,
        hex,
        width: canvas.width,
        height: canvas.height,
        length: hex.length,
        mode: 'threeColor',
    };
}

export default generateImageAndHex;