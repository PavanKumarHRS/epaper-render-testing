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
// function layoutPositions29({ hasCal, hasAll }) {
//     const LINE1 = 60;
//     const CAL_Y = 74;
//     const LINE2 = 85;
//     const CENTER_Y = 64;
//
//     let product_name_y = 28;
//     let calories_top = 0;
//     let line1_top = 0;
//     let line2_top = 0;
//
//     if (hasCal && hasAll) {
//         product_name_y = 30;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//         line2_top = LINE2;
//     } else if (hasCal && !hasAll) {
//         product_name_y = 28;
//         line1_top = LINE1;
//         calories_top = CAL_Y;
//     } else if (!hasCal && hasAll) {
//         product_name_y = 28;
//         line1_top = LINE1;
//         line2_top = LINE2;
//     } else {
//         // name only
//         product_name_y = CENTER_Y;
//     }
//
//     return { product_name_y, calories_top, line1_top, line2_top };
// }
//
// async function drawAllergenRow352(ctx, allergens, line2Top) {
//     const width = 360;
//
//     // ==========================================
//     // CLEAN ALLERGEN LIST
//     // ==========================================
//
//     let list = (allergens || [])
//         .map((a) => String(a).trim().toUpperCase())
//         .filter(Boolean);
//
//     if (!list.length) return;
//
//     // ==========================================
//     // CHECK SPECIAL ALLERGEN TYPES
//     // ==========================================
//
//     const hasCrustacean = list.some(
//         (n) =>
//             n === 'CRUSTACEAN' ||
//             n === 'CRUSTACEANS' ||
//             n.includes('CRUSTACEAN')
//     );
//
//     const hasAllergenFree = list.some(
//         (n) =>
//             n === 'ALLERGENFREE' ||
//             n === 'ALLERGEN FREE'
//     );
//
//     // ==========================================
//     // MAXIMUM ICONS
//     //
//     // Normal                    → 6
//     // CRUSTACEAN                → 4
//     // ALLERGENFREE              → 4
//     // CRUSTACEAN + ALLERGENFREE → 5
//     // ==========================================
//
//     let maxIcons;
//
//     if (hasCrustacean && hasAllergenFree) {
//         maxIcons = 5;
//     } else if (hasCrustacean || hasAllergenFree) {
//         maxIcons = 4;
//     } else {
//         maxIcons = 6;
//     }
//
//     list = list.slice(0, maxIcons);
//
//     if (!list.length) return;
//
//     // ==========================================
//     // ICON SETTINGS
//     // ==========================================
//
//     const ICON_W = 48;
//     const ICON_H = 48;
//
//     const LABEL_GAP = 2;
//
//     // Small gap between items.
//     // We automatically reduce it if necessary.
//     let ITEM_GAP = 6;
//
//     const SIDE_MARGIN = 4;
//
//     // Fixed Y
//     const iconY = (line2Top || 168) + 8;
//
//     // ==========================================
//     // CONTAINS
//     // ==========================================
//
//     const showContains =
//         !hasCrustacean && list.length < 6;
//
//     if (showContains) {
//         ctx.fillStyle = '#FF0000';
//         ctx.font = 'bold 10px Verdana';
//         ctx.textAlign = 'left';
//         ctx.textBaseline = 'middle';
//
//         ctx.fillText(
//             'CONTAINS',
//             4,
//             iconY + ICON_H / 2
//         );
//     }
//
//     // ==========================================
//     // LABEL FITTING
//     // ==========================================
//
//     const MAX_FONT_SIZE = 12;
//     const MIN_FONT_SIZE = 7;
//
//     let fontSize = MAX_FONT_SIZE;
//     let totalWidth = 0;
//     let itemWidths = [];
//
//     // ==========================================
//     // CALCULATE TOTAL WIDTH
//     // ==========================================
//
//     const calculateWidths = () => {
//         ctx.font = `bold ${fontSize}px Verdana`;
//
//         itemWidths = list.map((name) => {
//             const labelWidth =
//                 ctx.measureText(name).width;
//
//             return Math.max(
//                 ICON_W,
//                 labelWidth
//             );
//         });
//
//         totalWidth =
//             itemWidths.reduce(
//                 (sum, value) => sum + value,
//                 0
//             ) +
//             Math.max(0, list.length - 1) *
//             ITEM_GAP;
//     };
//
//     calculateWidths();
//
//     // ==========================================
//     // REDUCE FONT UNTIL EVERYTHING FITS
//     // ==========================================
//
//     while (
//         totalWidth >
//         width - SIDE_MARGIN * 2 &&
//         fontSize > MIN_FONT_SIZE
//         ) {
//         fontSize--;
//
//         calculateWidths();
//     }
//
//     // ==========================================
//     // IF STILL TOO WIDE
//     // REDUCE ITEM GAP
//     // ==========================================
//
//     while (
//         totalWidth >
//         width - SIDE_MARGIN * 2 &&
//         ITEM_GAP > 0
//         ) {
//         ITEM_GAP--;
//
//         calculateWidths();
//     }
//
//     // ==========================================
//     // FINAL WIDTH CHECK
//     // ==========================================
//
//     if (totalWidth > width - SIDE_MARGIN * 2) {
//         // At this point even the smallest font
//         // and zero gap are not enough.
//         //
//         // Scale the entire layout slightly.
//         const availableWidth =
//             width - SIDE_MARGIN * 2;
//
//         const scale =
//             availableWidth / totalWidth;
//
//         itemWidths = itemWidths.map(
//             (value) => value * scale
//         );
//
//         totalWidth = availableWidth;
//     }
//
//     // ==========================================
//     // CENTER THE WHOLE ROW
//     // ==========================================
//
//     let currentLeft =
//         (width - totalWidth) / 2;
//
//     // Never allow left overflow
//     currentLeft = Math.max(
//         SIDE_MARGIN,
//         currentLeft
//     );
//
//     // ==========================================
//     // CONTAINS SAFETY
//     // ==========================================
//
//     if (showContains) {
//         const containsRight = 68;
//
//         if (currentLeft < containsRight) {
//             currentLeft = containsRight;
//         }
//     }
//
//
//     // Build positions from LEFT → RIGHT first
//     const positions = [];
//
//     let left = currentLeft;
//
//     for (let i = list.length - 1; i >= 0; i--) {
//         const itemWidth = itemWidths[i];
//
//         const centerX =
//             left + itemWidth / 2;
//
//         positions[i] = {
//             centerX,
//             itemWidth
//         };
//
//         left += itemWidth + ITEM_GAP;
//     }
//
//     // ==========================================
//     // DRAW USING ORIGINAL ARRAY ORDER
//     // RIGHT → LEFT
//     // ==========================================
//
//     for (let i = 0; i < list.length; i++) {
//         const name = list[i];
//
//         const position = positions[i];
//
//         const centerX = position.centerX;
//
//         const iconX =
//             centerX - ICON_W / 2;
//
//         // ======================================
//         // LOAD ICON
//         // ======================================
//
//         const icon =
//             await loadAllergenImage(name);
//
//         if (icon) {
//             ctx.drawImage(
//                 iconToRed(icon),
//                 iconX,
//                 iconY,
//                 ICON_W,
//                 ICON_H
//             );
//         }
//
//         // ======================================
//         // FULL LABEL
//         // ======================================
//
//         ctx.fillStyle = '#FF0000';
//
//         ctx.font =
//             `bold ${fontSize}px Verdana`;
//
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'top';
//
//         ctx.fillText(
//             name,
//             centerX,
//             iconY + ICON_H + LABEL_GAP
//         );
//     }
// }
//
// async function drawAllergenRow29(ctx, allergens, line2Top) {
//     const width = 296;
//
//     let list = (allergens || [])
//         .map((a) => String(a).trim().toUpperCase())
//         .filter(Boolean);
//
//     // ==========================================
//     // CHECK SPECIAL ALLERGEN TYPES
//     // ==========================================
//
//     const hasCrustacean = list.some(
//         (n) =>
//             n === 'CRUSTACEAN' ||
//             n === 'CRUSTACEANS' ||
//             n.includes('CRUSTACEAN')
//     );
//
//     const hasAllergenFree = list.some(
//         (n) =>
//             n === 'ALLERGENFREE' ||
//             n === 'ALLERGEN FREE'
//     );
//
//     // CRUSTACEAN or ALLERGENFREE → maximum 4 icons
//     const isFourIconMode =
//         hasCrustacean || hasAllergenFree;
//
//     const maxIcons = isFourIconMode ? 4 : 6;
//
//     list = list.slice(0, maxIcons);
//
//     if (!list.length) return;
//
//     // ==========================================
//     // ICON SETTINGS
//     // ==========================================
//
//     const ICON_W = 28;
//     const ICON_H = 28;
//
//     // Larger gap for CRUSTACEAN / ALLERGENFREE
//     const SPACING = isFourIconMode ? 45 : 23;
//
//     const LABEL_GAP = 1;
//     const RIGHT_MARGIN = 6;
//
//     const iconY = (line2Top || 94) + 2;
//
//     // ==========================================
//     // CONTAINS
//     // ==========================================
//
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
//     // FULL LABEL FONT
//     // ==========================================
//
//     ctx.font = 'bold 8px Verdana';
//
//     // Measure every full label
//     const labelWidths = list.map((name) =>
//         ctx.measureText(name).width
//     );
//
//     // ==========================================
//     // RIGHT-TO-LEFT POSITIONING
//     // ==========================================
//
//     /*
//      * First item in the array must be on RIGHT.
//      *
//      * Example:
//      *
//      * list = [CRUSTACEAN, BEEF, CHILLI]
//      *
//      *             CHILLI   BEEF   CRUSTACEAN
//      *               3rd     2nd      1st
//      *               LEFT             RIGHT
//      */
//
//     const totalIconW =
//         list.length * ICON_W +
//         Math.max(0, list.length - 1) * SPACING;
//
//     // Rightmost label must stay inside canvas
//     const firstLabelWidth = labelWidths[0];
//
//     const rightLimit =
//         width -
//         RIGHT_MARGIN -
//         firstLabelWidth / 2;
//
//     // Rightmost icon center
//     let rightCenter = Math.min(
//         width - RIGHT_MARGIN - ICON_W / 2,
//         rightLimit
//     );
//
//     // ==========================================
//     // CHECK LEFT SIDE
//     // ==========================================
//
//     const leftmostCenter =
//         rightCenter -
//         (list.length - 1) * (ICON_W + SPACING);
//
//     const lastLabelWidth =
//         labelWidths[labelWidths.length - 1];
//
//     const leftLimit =
//         lastLabelWidth / 2 + 2;
//
//     // If left side goes outside, shift entire row right/left
//     if (leftmostCenter < leftLimit) {
//         rightCenter += leftLimit - leftmostCenter;
//     }
//
//     // ==========================================
//     // IF CONTAINS IS SHOWN
//     // KEEP FIRST ICON GROUP AWAY FROM CONTAINS
//     // ==========================================
//
//     if (showContains) {
//         const containsRight = 55;
//
//         const currentLeft =
//             rightCenter -
//             (list.length - 1) * (ICON_W + SPACING);
//
//         if (currentLeft < containsRight) {
//             rightCenter += containsRight - currentLeft;
//         }
//     }
//
//     // ==========================================
//     // FINAL SAFETY CHECK
//     // ==========================================
//
//     // Make sure rightmost label does not overflow
//     const maxRightCenter =
//         width -
//         RIGHT_MARGIN -
//         firstLabelWidth / 2;
//
//     if (rightCenter > maxRightCenter) {
//         rightCenter = maxRightCenter;
//     }
//
//     // Start with FIRST allergen on RIGHT
//     let x = rightCenter - ICON_W / 2;
//
//     // ==========================================
//     // DRAW RIGHT → LEFT
//     // ==========================================
//
//     for (let i = 0; i < list.length; i++) {
//         const name = list[i];
//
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
//         // ======================================
//         // FULL LABEL — NO TRUNCATION
//         // ======================================
//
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
//     ctx.fillStyle = '#ffffff';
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
//         // 2.9" — no description
//         const pos = layoutPositions29({ hasCal, hasAll });
//
//         const nameFit29 = fitNameText(ctx, name, width - 12, height * 0.4, nameFont);
//
//         ctx.fillStyle = '#000000';
//         ctx.textAlign = 'center';
//         ctx.textBaseline = 'middle';
//         ctx.font = `bold ${nameFit29.fontSize}px "${nameFont}", Arial, sans-serif`;
//         drawCenteredLines(
//             ctx,
//             nameFit29.lines,
//             cx,
//             pos.product_name_y,
//             nameFit29.fontSize,
//             1.1
//         );
//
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
//             ctx.font = `bold ${Math.min(options.calSize || 16, 16)}px "${calFont}", Arial, sans-serif`;
//             ctx.fillText(calText, cx, pos.calories_top, width - 16);
//         }
//
//         ctx.strokeStyle = '#000000';
//         ctx.lineWidth = 1;
//         if (pos.line1_top) {
//             ctx.beginPath();
//             ctx.moveTo(6, pos.line1_top);
//             ctx.lineTo(width - 6, pos.line1_top);
//             ctx.stroke();
//         }
//         if (pos.line2_top) {
//             ctx.beginPath();
//             ctx.moveTo(6, pos.line2_top);
//             ctx.lineTo(width - 6, pos.line2_top);
//             ctx.stroke();
//         }
//
//         if (hasAll) {
//             await drawAllergenRow29(ctx, allergens, pos.line2_top || 94);
//         }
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
import { loadAppFonts } from '../fonts'; // adjust path if needed

const SIZES = {
    '2.9': { width: 296, height: 128 },
    '3.52': { width: 360, height: 240 },
    '3.68': { width: 768, height: 552 },
};

/* ---------- text helpers ---------- */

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

function fitNameText(ctx, productName, maxWidth, maxHeight, fontFamily = 'Arial') {
    const name = String(productName || '').trim();
    if (!name) return { fontSize: 24, lines: [] };

    const len = name.length;
    let nameBaseFontSize;
    let nameMinFontSize;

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
        nameBaseFontSize = 24;
        nameMinFontSize = 18;
    } else {
        nameBaseFontSize = 22;
        nameMinFontSize = 16;
    }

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
        ctx.font = `${computed}px ${ff}`;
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
    const CENTER_Y = 120;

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
        product_name_y = 40;
        product_desc_y = 100;
    } else {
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
        product_name_y = CENTER_Y;
    }

    return { product_name_y, calories_top, line1_top, line2_top };
}

async function drawAllergenRow352(ctx, allergens, line2Top) {
    const width = 360;

    let list = (allergens || [])
        .map((a) => String(a).trim().toUpperCase())
        .filter(Boolean);

    if (!list.length) return;

    const hasCrustacean = list.some(
        (n) => n === 'CRUSTACEAN' || n === 'CRUSTACEANS' || n.includes('CRUSTACEAN')
    );
    const hasAllergenFree = list.some(
        (n) => n === 'ALLERGENFREE' || n === 'ALLERGEN FREE'
    );

    let maxIcons;
    if (hasCrustacean && hasAllergenFree) maxIcons = 5;
    else if (hasCrustacean || hasAllergenFree) maxIcons = 4;
    else maxIcons = 6;

    list = list.slice(0, maxIcons);
    if (!list.length) return;

    const ICON_W = 48;
    const ICON_H = 48;
    const LABEL_GAP = 2;
    let ITEM_GAP = 6;
    const SIDE_MARGIN = 4;
    const iconY = (line2Top || 168) + 8;

    const showContains = !hasCrustacean && list.length < 6;
    if (showContains) {
        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 10px Verdana';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText('CONTAINS', 4, iconY + ICON_H / 2);
    }

    const MAX_FONT_SIZE = 12;
    const MIN_FONT_SIZE = 7;
    let fontSize = MAX_FONT_SIZE;
    let totalWidth = 0;
    let itemWidths = [];

    const calculateWidths = () => {
        ctx.font = `bold ${fontSize}px Verdana`;
        itemWidths = list.map((name) => Math.max(ICON_W, ctx.measureText(name).width));
        totalWidth =
            itemWidths.reduce((sum, value) => sum + value, 0) +
            Math.max(0, list.length - 1) * ITEM_GAP;
    };

    calculateWidths();

    while (totalWidth > width - SIDE_MARGIN * 2 && fontSize > MIN_FONT_SIZE) {
        fontSize--;
        calculateWidths();
    }

    while (totalWidth > width - SIDE_MARGIN * 2 && ITEM_GAP > 0) {
        ITEM_GAP--;
        calculateWidths();
    }

    if (totalWidth > width - SIDE_MARGIN * 2) {
        const availableWidth = width - SIDE_MARGIN * 2;
        const scale = availableWidth / totalWidth;
        itemWidths = itemWidths.map((value) => value * scale);
        totalWidth = availableWidth;
    }

    let currentLeft = (width - totalWidth) / 2;
    currentLeft = Math.max(SIDE_MARGIN, currentLeft);

    if (showContains) {
        const containsRight = 68;
        if (currentLeft < containsRight) currentLeft = containsRight;
    }

    const positions = [];
    let left = currentLeft;
    for (let i = list.length - 1; i >= 0; i--) {
        const itemWidth = itemWidths[i];
        positions[i] = { centerX: left + itemWidth / 2, itemWidth };
        left += itemWidth + ITEM_GAP;
    }

    for (let i = 0; i < list.length; i++) {
        const name = list[i];
        const centerX = positions[i].centerX;
        const iconX = centerX - ICON_W / 2;
        const icon = await loadAllergenImage(name);
        if (icon) {
            ctx.drawImage(iconToRed(icon), iconX, iconY, ICON_W, ICON_H);
        }
        ctx.fillStyle = '#FF0000';
        ctx.font = `bold ${fontSize}px Verdana`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        ctx.fillText(name, centerX, iconY + ICON_H + LABEL_GAP);
    }
}

async function drawAllergenRow29(ctx, allergens, line2Top) {
    const width = 296;

    let list = (allergens || [])
        .map((a) => String(a).trim().toUpperCase())
        .filter(Boolean);

    const hasCrustacean = list.some(
        (n) => n === 'CRUSTACEAN' || n === 'CRUSTACEANS' || n.includes('CRUSTACEAN')
    );
    const hasAllergenFree = list.some(
        (n) => n === 'ALLERGENFREE' || n === 'ALLERGEN FREE'
    );

    const isFourIconMode = hasCrustacean || hasAllergenFree;
    const maxIcons = isFourIconMode ? 4 : 6;
    list = list.slice(0, maxIcons);
    if (!list.length) return;

    const ICON_W = 28;
    const ICON_H = 28;
    const SPACING = isFourIconMode ? 45 : 23;
    const LABEL_GAP = 1;
    const RIGHT_MARGIN = 6;
    const iconY = (line2Top || 94) + 2;

    const showContains = !hasCrustacean && list.length < 5;
    if (showContains) {
        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 9px Verdana';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText('CONTAINS', 3, iconY + ICON_H / 2);
    }

    ctx.font = 'bold 8px Verdana';
    const labelWidths = list.map((name) => ctx.measureText(name).width);

    const firstLabelWidth = labelWidths[0];
    let rightCenter = Math.min(
        width - RIGHT_MARGIN - ICON_W / 2,
        width - RIGHT_MARGIN - firstLabelWidth / 2
    );

    const leftmostCenter =
        rightCenter - (list.length - 1) * (ICON_W + SPACING);
    const lastLabelWidth = labelWidths[labelWidths.length - 1];
    const leftLimit = lastLabelWidth / 2 + 2;

    if (leftmostCenter < leftLimit) {
        rightCenter += leftLimit - leftmostCenter;
    }

    if (showContains) {
        const containsRight = 55;
        const currentLeft =
            rightCenter - (list.length - 1) * (ICON_W + SPACING);
        if (currentLeft < containsRight) {
            rightCenter += containsRight - currentLeft;
        }
    }

    const maxRightCenter = width - RIGHT_MARGIN - firstLabelWidth / 2;
    if (rightCenter > maxRightCenter) rightCenter = maxRightCenter;

    let x = rightCenter - ICON_W / 2;

    for (let i = 0; i < list.length; i++) {
        const name = list[i];
        const icon = await loadAllergenImage(name);
        if (icon) {
            ctx.drawImage(iconToRed(icon), x, iconY, ICON_W, ICON_H);
        }
        ctx.fillStyle = '#FF0000';
        ctx.font = 'bold 8px Verdana';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        ctx.fillText(name, x + ICON_W / 2, iconY + ICON_H + LABEL_GAP);
        x -= ICON_W + SPACING;
    }
}

function buildCalText(calRaw, unit, product) {
    const amount =
        String(calRaw).replace(/[^\d.]/g, '').trim() || String(calRaw).trim();
    const u = String(product.calories_unit || unit || 'gm').toLowerCase();
    const per = u === 'ml' ? 'ml' : 'gm';
    if (/kcal/i.test(String(calRaw)) && /(gm|ml)/i.test(String(calRaw))) {
        return String(calRaw).trim();
    }
    return `${amount}kcal/100${per}`;
}

/* ---------- draw canvas ---------- */

async function drawProductCanvas(product, displaySize, options = {}) {
    let sizeKey = '3.52';
    if (displaySize === '2.9' || displaySize === 2.9) sizeKey = '2.9';
    if (displaySize === '3.68' || displaySize === 3.68) sizeKey = '3.68';

    const { width, height } = SIZES[sizeKey];
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });

    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, width, height);

    const name = product.name || product.itemName || '';
    const desc = product.description || '';
    const calRaw = product.calories ? String(product.calories).trim() : '';
    const unit = product.calories_unit || '/100kcal';
    const allergens = product.allergens || [];

    const nameFont = options.name_font || 'Arial';
    const descFont = options.desc_font || 'Arial';
    const calFont = options.calories_font || 'Arial';

    const hasDesc = !!String(desc).trim();
    const hasCal = !!calRaw;
    const hasAll = allergens.length > 0;
    const cx = width / 2;

    // Fit text against a logical 3.52 width for shared layout math
    const fitW = sizeKey === '2.9' ? width - 12 : 360 - 16;
    const fitH = sizeKey === '2.9' ? height * 0.4 : 240 * 0.28;

    const nameFit = fitNameText(ctx, name, fitW, fitH, nameFont);

    let descFit = { fontSize: 18, lines: [] };
    if (hasDesc) {
        descFit = fitDescText(ctx, desc, 360 - 16, 240 * 0.3, descFont);
    }

    if (sizeKey === '3.68') {
        const sx = width / 360;
        const sy = height / 240;
        const pos = layoutPositions352({ hasDesc, hasCal, hasAll });

        const nameY = pos.product_name_y * sy;
        const descY = pos.product_desc_y * sy;
        const calY = pos.calories_top * sy;
        const line1 = pos.line1_top * sy;
        const line2 = pos.line2_top * sy;
        const nameFs = Math.round(nameFit.fontSize * sx);
        const descFs = Math.round(descFit.fontSize * sx);

        ctx.fillStyle = '#000000';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.font = `bold ${nameFs}px "${nameFont}", Arial, sans-serif`;
        drawCenteredLines(ctx, nameFit.lines, cx, nameY, nameFs, 1.15);

        if (hasDesc && descFit.lines.length) {
            ctx.fillStyle = '#000000';
            ctx.font = `${descFs}px "${descFont}", Arial, sans-serif`;
            drawCenteredLines(ctx, descFit.lines, cx, descY, descFs, 1.2);
        }

        if (hasCal && pos.calories_top) {
            const calText = buildCalText(calRaw, unit, product);
            ctx.fillStyle = '#FF0000';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = `bold ${Math.round((options.calSize || 26) * sx)}px "${calFont}", Arial, sans-serif`;
            ctx.fillText(calText, cx, calY, width - 24 * sx);
        }

        ctx.strokeStyle = '#000000';
        ctx.lineWidth = Math.max(1, Math.round(sx));
        if (pos.line1_top) {
            ctx.beginPath();
            ctx.moveTo(10 * sx, line1);
            ctx.lineTo(width - 10 * sx, line1);
            ctx.stroke();
        }
        if (pos.line2_top) {
            ctx.beginPath();
            ctx.moveTo(10 * sx, line2);
            ctx.lineTo(width - 10 * sx, line2);
            ctx.stroke();
        }

        if (hasAll) {
            const tmp = document.createElement('canvas');
            tmp.width = 360;
            tmp.height = 240;
            const tctx = tmp.getContext('2d');
            tctx.fillStyle = '#ffffff';
            tctx.fillRect(0, 0, 360, 240);
            await drawAllergenRow352(tctx, allergens, pos.line2_top || 168);
            const stripY = pos.line2_top || 168;
            ctx.drawImage(
                tmp,
                0,
                stripY,
                360,
                240 - stripY,
                0,
                line2,
                width,
                height - line2
            );
        }
    } else if (sizeKey === '3.52') {
        const pos = layoutPositions352({
            hasDesc,
            hasCal,
            hasAll,
            nameLines: nameFit.lines.length,
            descLines: descFit.lines.length,
        });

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

        if (hasCal && pos.calories_top) {
            const calText = buildCalText(calRaw, unit, product);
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
        // 2.9"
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
            const calText = buildCalText(calRaw, unit, product);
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

/* ---------- three-color (3.52 / 2.9) ---------- */

const RED_R_MIN = 140;
const RED_G_MAX = 120;
const RED_B_MAX = 120;
const BLACK_GRAY_MAX = 140;

function quantizePixel(r, g, b, a) {
    if (a < 20) return 'white';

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
            }

            bBlack ^= 0xff;
            bRed ^= 0xff;

            layerBlack += bBlack.toString(16).toUpperCase().padStart(2, '0');
            layerRed += bRed.toString(16).toUpperCase().padStart(2, '0');
        }
    }

    return `start#${layerBlack}2A${layerRed}#end`;
}

/* ---------- six-color (3.68) ---------- */

const COLOR_BLACK = 0x0;
const COLOR_WHITE = 0x1;
const COLOR_YELLOW = 0x2;
const COLOR_RED = 0x3;
const COLOR_BLUE = 0x5;
const COLOR_GREEN = 0x6;

const PALETTE_6 = [
    [0, 0, 0, COLOR_BLACK],
    [255, 255, 255, COLOR_WHITE],
    [0, 255, 0, COLOR_GREEN],
    [0, 0, 255, COLOR_BLUE],
    [255, 0, 0, COLOR_RED],
    [255, 255, 0, COLOR_YELLOW],
];

function nearestColor6(r, g, b) {
    let best = PALETTE_6[1];
    let bestDist = 1e30;
    for (const p of PALETTE_6) {
        const dr = r - p[0];
        const dg = g - p[1];
        const db = b - p[2];
        const dist = dr * dr + dg * dg + db * db;
        if (dist < bestDist) {
            bestDist = dist;
            best = p;
        }
    }
    return best;
}

function rotate180Canvas(source) {
    const out = document.createElement('canvas');
    out.width = source.width;
    out.height = source.height;
    const ctx = out.getContext('2d');
    ctx.translate(out.width, out.height);
    ctx.rotate(Math.PI);
    ctx.drawImage(source, 0, 0);
    return out;
}

function stuckiDitherToColorMap(canvas) {
    const w = canvas.width;
    const h = canvas.height;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    const img = ctx.getImageData(0, 0, w, h);
    const data = img.data;

    const rBuf = new Float32Array(w * h);
    const gBuf = new Float32Array(w * h);
    const bBuf = new Float32Array(w * h);
    for (let i = 0, p = 0; i < data.length; i += 4, p++) {
        rBuf[p] = data[i];
        gBuf[p] = data[i + 1];
        bBuf[p] = data[i + 2];
    }

    const colorMap = new Uint8Array(w * h);
    const errR = new Float32Array(w * h);
    const errG = new Float32Array(w * h);
    const errB = new Float32Array(w * h);

    const diffuse = (y, x, er, eg, eb, weight) => {
        if (y < 0 || y >= h || x < 0 || x >= w) return;
        const f = weight / 42;
        const i = y * w + x;
        errR[i] += er * f;
        errG[i] += eg * f;
        errB[i] += eb * f;
    };

    for (let y = 0; y < h; y++) {
        const leftToRight = y % 2 === 0;
        if (leftToRight) {
            for (let x = 0; x < w; x++) {
                const i = y * w + x;
                const r = rBuf[i] + errR[i];
                const g = gBuf[i] + errG[i];
                const b = bBuf[i] + errB[i];
                const [pr, pg, pb, code] = nearestColor6(r, g, b);
                colorMap[i] = code;
                const er = r - pr;
                const eg = g - pg;
                const eb = b - pb;
                diffuse(y, x + 1, er, eg, eb, 8);
                diffuse(y, x + 2, er, eg, eb, 4);
                diffuse(y + 1, x - 2, er, eg, eb, 2);
                diffuse(y + 1, x - 1, er, eg, eb, 4);
                diffuse(y + 1, x, er, eg, eb, 8);
                diffuse(y + 1, x + 1, er, eg, eb, 4);
                diffuse(y + 1, x + 2, er, eg, eb, 2);
                diffuse(y + 2, x - 2, er, eg, eb, 1);
                diffuse(y + 2, x - 1, er, eg, eb, 2);
                diffuse(y + 2, x, er, eg, eb, 4);
                diffuse(y + 2, x + 1, er, eg, eb, 2);
                diffuse(y + 2, x + 2, er, eg, eb, 1);
            }
        } else {
            for (let x = w - 1; x >= 0; x--) {
                const i = y * w + x;
                const r = rBuf[i] + errR[i];
                const g = gBuf[i] + errG[i];
                const b = bBuf[i] + errB[i];
                const [pr, pg, pb, code] = nearestColor6(r, g, b);
                colorMap[i] = code;
                const er = r - pr;
                const eg = g - pg;
                const eb = b - pb;
                diffuse(y, x - 1, er, eg, eb, 8);
                diffuse(y, x - 2, er, eg, eb, 4);
                diffuse(y + 1, x + 2, er, eg, eb, 2);
                diffuse(y + 1, x + 1, er, eg, eb, 4);
                diffuse(y + 1, x, er, eg, eb, 8);
                diffuse(y + 1, x - 1, er, eg, eb, 4);
                diffuse(y + 1, x - 2, er, eg, eb, 2);
                diffuse(y + 2, x + 2, er, eg, eb, 1);
                diffuse(y + 2, x + 1, er, eg, eb, 2);
                diffuse(y + 2, x, er, eg, eb, 4);
                diffuse(y + 2, x - 1, er, eg, eb, 2);
                diffuse(y + 2, x - 2, er, eg, eb, 1);
            }
        }
    }

    return { colorMap, width: w, height: h };
}

function packColorMapToHex(colorMap, width, height, doubleCopy = true) {
    if (width % 2 !== 0) {
        throw new Error(`six-color width must be even: ${width}`);
    }

    const body = [];
    const copies = doubleCopy ? 2 : 1;

    for (let c = 0; c < copies; c++) {
        for (let y = 0; y < height; y++) {
            const row = y * width;
            for (let x = 0; x < width; x += 2) {
                const c1 = colorMap[row + x] & 0x0f;
                const c2 = colorMap[row + x + 1] & 0x0f;
                body.push((c1 << 4) | c2);
            }
        }
    }

    // Raw binary chars (latin-1 style) for ESP stream decoder
    let out = 'start#';
    for (let i = 0; i < body.length; i++) {
        out += String.fromCharCode(body[i]);
    }
    out += '#end';
    return out;
}

function bitmapToHexSixColor(canvas, doubleCopy = true) {
    const rotated = rotate180Canvas(canvas);
    const { colorMap, width, height } = stuckiDitherToColorMap(rotated);
    return packColorMapToHex(colorMap, width, height, doubleCopy);
}

/* ---------- public API ---------- */

export async function generateImageAndHex(product, options = {}) {
    await loadAppFonts();

    let displaySize = '3.52';
    if (options.displaySize === '2.9' || options.displaySize === 2.9) {
        displaySize = '2.9';
    }
    if (options.displaySize === '3.68' || options.displaySize === 3.68) {
        displaySize = '3.68';
    }

    const canvas = await drawProductCanvas(product, displaySize, options);
    const dataUrl = canvas.toDataURL('image/png');

    let hex;
    let mode;

    if (displaySize === '3.68') {
        hex = bitmapToHexSixColor(canvas, true);
        mode = 'sixColor';
        if (hex.length !== 423946) {
            console.warn('[imageHex] 3.68 length', hex.length, 'expected 423946');
        }
    } else {
        const rotated = rotate90AndMirror(canvas);
        hex = bitmapToHexThreeColor(rotated);
        mode = 'threeColor';
        if (displaySize === '3.52' && hex.length !== 43212) {
            console.warn('[imageHex] length', hex.length, 'expected 43212');
        }
    }

    return {
        dataUrl,
        hex,
        width: canvas.width,
        height: canvas.height,
        length: hex.length,
        mode,
    };
}

export default generateImageAndHex;