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

//calode code for wihth logo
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


// import { loadAllergenImage } from './allergenAssets';
// import { loadAppFonts } from '../fonts'; // path: adjust if fonts.js is elsewhere
// import vegIconUrl from '../assets/veg.jpg';
// import nonvegIconUrl from '../assets/nonveg.jpg';
//
// function loadImageSrc(src) {
//     return new Promise((resolve) => {
//         if (!src) return resolve(null);
//         const img = new Image();
//         img.onload = () => resolve(img);
//         img.onerror = () => resolve(null);
//         img.src = src;
//     });
// }
//
// function drawCover(ctx, img, x, y, w, h) {
//     const iw = img.naturalWidth || img.width;
//     const ih = img.naturalHeight || img.height;
//     const scale = Math.max(w / iw, h / ih);
//     const dw = iw * scale;
//     const dh = ih * scale;
//     ctx.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
// }
//
// function drawContain(ctx, img, x, y, w, h) {
//     const iw = img.naturalWidth || img.width;
//     const ih = img.naturalHeight || img.height;
//     const scale = Math.min(w / iw, h / ih);
//     const dw = iw * scale;
//     const dh = ih * scale;
//     ctx.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
// }
//
// function recolorDark(img, rgb) {
//     const c = document.createElement('canvas');
//     c.width = img.naturalWidth || img.width;
//     c.height = img.naturalHeight || img.height;
//     const cctx = c.getContext('2d', { willReadFrequently: true });
//     cctx.drawImage(img, 0, 0);
//     const imageData = cctx.getImageData(0, 0, c.width, c.height);
//     const d = imageData.data;
//     for (let i = 0; i < d.length; i += 4) {
//         if (d[i + 3] < 20) continue;
//         const gray = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
//         if (gray < 200) {
//             d[i] = rgb[0];
//             d[i + 1] = rgb[1];
//             d[i + 2] = rgb[2];
//         }
//     }
//     cctx.putImageData(imageData, 0, 0);
//     return c;
// }
//
// async function drawFoodIcon(ctx, foodType, x, y, size, sixColor) {
//     const img = await loadImageSrc(foodType === 'veg' ? vegIconUrl : nonvegIconUrl);
//     if (!img) return;
//     let source = img;
//     if (!sixColor) {
//         source = foodType === 'veg' ? recolorDark(img, [0, 0, 0]) : recolorDark(img, [255, 0, 0]);
//     }
//     ctx.drawImage(source, x, y, size, size);
// }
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
//     const is368 = displaySize === '3.68'; // 768x552 panel: 3.52 layout drawn scaled up
//     const sizeKey = displaySize === '2.9' ? '2.9' : '3.52';
//     const { width, height } = SIZES[sizeKey];
//     const canvas = document.createElement('canvas');
//     canvas.width = is368 ? PANEL_368.width : width;
//     canvas.height = is368 ? PANEL_368.height : height;
//     const ctx = canvas.getContext('2d', { willReadFrequently: true });
//
//     const foodType =
//         product.food_type === 'veg' || product.food_type === 'nonveg' ? product.food_type : '';
//     const bgImg = is368 ? await loadImageSrc(options.bg_image) : null;
//     const logoImg = is368 ? await loadImageSrc(options.logo_image) : null;
//
//     if (is368) {
//         ctx.fillStyle = '#ffffff';
//         ctx.fillRect(0, 0, canvas.width, canvas.height);
//         if (bgImg) drawCover(ctx, bgImg, 0, 0, canvas.width, canvas.height);
//         const k = Math.min(canvas.width / width, canvas.height / height);
//         ctx.translate((canvas.width - width * k) / 2, (canvas.height - height * k) / 2);
//         ctx.scale(k, k);
//     }
//
//     if (!bgImg) {
//         ctx.fillStyle = '#ffffff';
//         ctx.fillRect(0, 0, width, height);
//     }
//
//     const iconSize = sizeKey === '2.9' ? 20 : 28;
//     const sideReserve = Math.max(logoImg ? 64 : 0, foodType ? iconSize + 8 : 0);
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
//     const nameMaxW = width - 16 - sideReserve * 2;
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
//         const nameFit29 = fitNameText(ctx, name, width - 12 - sideReserve * 2, height * 0.4, nameFont);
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
//     if (logoImg) drawContain(ctx, logoImg, 8, 8, 56, 56);
//     if (foodType) await drawFoodIcon(ctx, foodType, width - 8 - iconSize, 8, iconSize, is368);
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
// /* ===== 3.68" panel (768x552, 6-colour, Stucki dither) — BEGIN ===== */
//
// const PANEL_368 = { width: 768, height: 552 };
// export const PAYLOAD_368_BYTES = 423946; // "start#" + 2 x 211,968 + "#end"
//
// // [r, g, b, tag colour code, name]
// const PALETTE_368 = [
//     [0, 0, 0, 0x0, 'black'],
//     [255, 255, 255, 0x1, 'white'],
//     [255, 255, 0, 0x2, 'yellow'],
//     [255, 0, 0, 0x3, 'red'],
//     [0, 0, 255, 0x5, 'blue'],
//     [0, 255, 0, 0x6, 'green'],
// ];
//
// // Colours the layout really uses. Add 'yellow', 'blue', 'green' to dither with all six.
// const ACTIVE_COLORS_368 = ['black', 'white', 'red'];
// const ALL_COLORS_368 = ['black', 'white', 'yellow', 'red', 'blue', 'green'];
//
// // The original app rotated the bitmap 180° before packing. Set to 0 if the picture
// // appears upside down on the tag.
// const ROTATE_368_DEG = 180;
//
// function rotate180(source) {
//     const out = document.createElement('canvas');
//     out.width = source.width;
//     out.height = source.height;
//     const ctx = out.getContext('2d', { willReadFrequently: true });
//     ctx.translate(out.width, out.height);
//     ctx.rotate(Math.PI);
//     ctx.drawImage(source, 0, 0);
//     return out;
// }
//
// /** Stucki error diffusion, serpentine. RGBA in -> one 4-bit colour code per pixel out. */
// function stuckiDither368(data, w, h, activeColors = ACTIVE_COLORS_368) {
//     const pal = PALETTE_368.filter((p) => activeColors.includes(p[4]));
//     const codes = new Uint8Array(w * h);
//     const stride = (w + 4) * 3; // 2 px of padding each side, 3 channels
//     let e0 = new Float32Array(stride);
//     let e1 = new Float32Array(stride);
//     let e2 = new Float32Array(stride);
//     const W1 = [2, 4, 8, 4, 2]; // next row, offsets -2..2
//     const W2 = [1, 2, 4, 2, 1]; // row after, offsets -2..2
//
//     for (let y = 0; y < h; y++) {
//         const ltr = y % 2 === 0;
//         const dir = ltr ? 1 : -1;
//
//         for (let n = 0; n < w; n++) {
//             const x = ltr ? n : w - 1 - n;
//             const i = (y * w + x) * 4;
//             const a = data[i + 3] / 255;
//             const xi = (x + 2) * 3;
//
//             // transparent pixels count as white
//             const r = data[i] * a + 255 * (1 - a) + e0[xi];
//             const g = data[i + 1] * a + 255 * (1 - a) + e0[xi + 1];
//             const b = data[i + 2] * a + 255 * (1 - a) + e0[xi + 2];
//
//             let best = pal[0];
//             let bestD = Infinity;
//             for (let k = 0; k < pal.length; k++) {
//                 const p = pal[k];
//                 const d = (r - p[0]) ** 2 + (g - p[1]) ** 2 + (b - p[2]) ** 2;
//                 if (d < bestD) {
//                     bestD = d;
//                     best = p;
//                 }
//             }
//             codes[y * w + x] = best[3];
//
//             const er = (r - best[0]) / 42;
//             const eg = (g - best[1]) / 42;
//             const eb = (b - best[2]) / 42;
//             if (er === 0 && eg === 0 && eb === 0) continue;
//
//             // same row, ahead of the pixel: 8, 4
//             for (let s = 1; s <= 2; s++) {
//                 const j = xi + dir * s * 3;
//                 const wt = s === 1 ? 8 : 4;
//                 e0[j] += er * wt;
//                 e0[j + 1] += eg * wt;
//                 e0[j + 2] += eb * wt;
//             }
//             // next two rows
//             for (let s = -2; s <= 2; s++) {
//                 const j = xi + s * 3;
//                 e1[j] += er * W1[s + 2];
//                 e1[j + 1] += eg * W1[s + 2];
//                 e1[j + 2] += eb * W1[s + 2];
//                 e2[j] += er * W2[s + 2];
//                 e2[j + 1] += eg * W2[s + 2];
//                 e2[j + 2] += eb * W2[s + 2];
//             }
//         }
//
//         const t = e0; // roll the error rows
//         t.fill(0);
//         e0 = e1;
//         e1 = e2;
//         e2 = t;
//     }
//     return codes;
// }
//
// /** 2 pixels per byte, written twice (map0 + map1), wrapped in start# ... #end. */
// function packHex368(codes, w, h) {
//     const mapBytes = (w / 2) * h;
//     const out = new Uint8Array(6 + mapBytes * 2 + 4);
//     out.set([0x73, 0x74, 0x61, 0x72, 0x74, 0x23]); // "start#"
//     let o = 6;
//     for (let y = 0; y < h; y++) {
//         for (let x = 0; x < w; x += 2) {
//             out[o++] = ((codes[y * w + x] & 0x0f) << 4) | (codes[y * w + x + 1] & 0x0f);
//         }
//     }
//     out.copyWithin(o, 6, 6 + mapBytes); // second copy
//     o += mapBytes;
//     out.set([0x23, 0x65, 0x6e, 0x64], o); // "#end"
//
//     const HEX = [];
//     for (let i = 0; i < 256; i++) HEX.push(i.toString(16).padStart(2, '0'));
//     const parts = [];
//     for (let i = 0; i < out.length; i += 8192) {
//         let chunk = '';
//         const end = Math.min(i + 8192, out.length);
//         for (let j = i; j < end; j++) chunk += HEX[out[j]];
//         parts.push(chunk);
//     }
//     return { hex: parts.join(''), bytes: out.length };
// }
//
// /**
//  * 3.68" tag: draws the product (3.52 layout scaled to 768x552), dithers it and
//  * returns the payload as a pure hex-digit string (2 chars per byte) for /api/ble/send-hex.
//  */
// export async function generateImageAndHex368(product, options = {}) {
//     await loadAppFonts();
//     const canvas = await drawProductCanvas(product, '3.68', options);
//     const dataUrl = canvas.toDataURL('image/png');
//     const src = ROTATE_368_DEG === 180 ? rotate180(canvas) : canvas;
//     const w = src.width;
//     const h = src.height;
//     const { data } = src.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, w, h);
//
//     const usesColorArt = !!(options.bg_image || options.logo_image || product.food_type === 'veg');
//     const codes = stuckiDither368(data, w, h, usesColorArt ? ALL_COLORS_368 : ACTIVE_COLORS_368);
//     const { hex, bytes } = packHex368(codes, w, h);
//
//     if (bytes !== PAYLOAD_368_BYTES) {
//         console.warn('[imageHex] 3.68 bytes', bytes, 'expected', PAYLOAD_368_BYTES);
//     }
//     return { dataUrl, hex, width: w, height: h, length: bytes, mode: 'sixColor368' };
// }
//
// export async function generatePreviewDataUrl(product, options = {}) {
//     await loadAppFonts();
//     const size = String(options.displaySize) === '3.68' ? '3.68' : (String(options.displaySize) === '2.9' ? '2.9' : '3.52');
//     const canvas = await drawProductCanvas(product, size, options);
//     return canvas.toDataURL('image/png');
// }
//
// /* ===== 3.68" panel — END ===== */
//
// export default generateImageAndHex;


import { loadAllergenImage } from './allergenAssets';
import { loadAppFonts } from '../fonts'; // path: adjust if fonts.js is elsewhere
import vegIconUrl from '../assets/veg.jpg';
import nonvegIconUrl from '../assets/nonveg.jpg';

function loadImageSrc(src) {
    return new Promise((resolve) => {
        if (!src) return resolve(null);
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => resolve(null);
        img.src = src;
    });
}

function drawCover(ctx, img, x, y, w, h) {
    const iw = img.naturalWidth || img.width;
    const ih = img.naturalHeight || img.height;
    const scale = Math.max(w / iw, h / ih);
    const dw = iw * scale;
    const dh = ih * scale;
    ctx.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
}

function drawContain(ctx, img, x, y, w, h) {
    const iw = img.naturalWidth || img.width;
    const ih = img.naturalHeight || img.height;
    const scale = Math.min(w / iw, h / ih);
    const dw = iw * scale;
    const dh = ih * scale;
    ctx.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh);
}

function recolorDark(img, rgb) {
    const c = document.createElement('canvas');
    c.width = img.naturalWidth || img.width;
    c.height = img.naturalHeight || img.height;
    const cctx = c.getContext('2d', { willReadFrequently: true });
    cctx.drawImage(img, 0, 0);
    const imageData = cctx.getImageData(0, 0, c.width, c.height);
    const d = imageData.data;
    for (let i = 0; i < d.length; i += 4) {
        if (d[i + 3] < 20) continue;
        const gray = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
        if (gray < 200) {
            d[i] = rgb[0];
            d[i + 1] = rgb[1];
            d[i + 2] = rgb[2];
        }
    }
    cctx.putImageData(imageData, 0, 0);
    return c;
}

async function drawFoodIcon(ctx, foodType, x, y, size, sixColor) {
    const img = await loadImageSrc(foodType === 'veg' ? vegIconUrl : nonvegIconUrl);
    if (!img) return;
    let source = img;
    if (!sixColor) {
        source = foodType === 'veg' ? recolorDark(img, [0, 0, 0]) : recolorDark(img, [255, 0, 0]);
    }
    ctx.drawImage(source, x, y, size, size);
}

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
    const is368 = displaySize === '3.68'; // 768x552 panel: 3.52 layout drawn scaled up
    const sizeKey = displaySize === '2.9' ? '2.9' : '3.52';
    const { width, height } = SIZES[sizeKey];
    const canvas = document.createElement('canvas');
    canvas.width = is368 ? PANEL_368.width : width;
    canvas.height = is368 ? PANEL_368.height : height;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });

    const foodType =
        product.food_type === 'veg' || product.food_type === 'nonveg' ? product.food_type : '';
    const bgImg = is368 ? await loadImageSrc(options.bg_image) : null;
    const logoImg = is368 ? await loadImageSrc(options.logo_image) : null;

    if (is368) {
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        if (bgImg) drawCover(ctx, bgImg, 0, 0, canvas.width, canvas.height);
        const k = Math.min(canvas.width / width, canvas.height / height);
        ctx.translate((canvas.width - width * k) / 2, (canvas.height - height * k) / 2);
        ctx.scale(k, k);
    }

    if (!bgImg) {
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, width, height);
    }

    const iconSize = sizeKey === '2.9' ? 20 : 28;
    const sideReserve = Math.max(logoImg ? 64 : 0, foodType ? iconSize + 8 : 0);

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

    const nameMaxW = width - 16 - sideReserve * 2;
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

        const nameFit29 = fitNameText(ctx, name, width - 12 - sideReserve * 2, height * 0.4, nameFont);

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

    if (logoImg) drawContain(ctx, logoImg, 8, 8, 56, 56);
    if (foodType) await drawFoodIcon(ctx, foodType, width - 8 - iconSize, 8, iconSize, is368);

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

/* ===== 3.68" panel (768x552, 6-colour, Stucki dither) — BEGIN ===== */

const PANEL_368 = { width: 768, height: 552 };
export const PAYLOAD_368_BYTES = 423946; // "start#" + 2 x 211,968 + "#end"

// [r, g, b, tag colour code, name]
const PALETTE_368 = [
    [0, 0, 0, 0x0, 'black'],
    [255, 255, 255, 0x1, 'white'],
    [255, 255, 0, 0x2, 'yellow'],
    [255, 0, 0, 0x3, 'red'],
    [0, 0, 255, 0x5, 'blue'],
    [0, 255, 0, 0x6, 'green'],
];

// Colours the layout really uses. Add 'yellow', 'blue', 'green' to dither with all six.
const ACTIVE_COLORS_368 = ['black', 'white', 'red'];
const ALL_COLORS_368 = ['black', 'white', 'yellow', 'red', 'blue', 'green'];

// The original app rotated the bitmap 180° before packing. Set to 0 if the picture
// appears upside down on the tag.
const ROTATE_368_DEG = 180;

function rotate180(source) {
    const out = document.createElement('canvas');
    out.width = source.width;
    out.height = source.height;
    const ctx = out.getContext('2d', { willReadFrequently: true });
    ctx.translate(out.width, out.height);
    ctx.rotate(Math.PI);
    ctx.drawImage(source, 0, 0);
    return out;
}

/** Stucki error diffusion, serpentine. RGBA in -> one 4-bit colour code per pixel out. */
function stuckiDither368(data, w, h, activeColors = ACTIVE_COLORS_368) {
    const pal = PALETTE_368.filter((p) => activeColors.includes(p[4]));
    const codes = new Uint8Array(w * h);
    const stride = (w + 4) * 3; // 2 px of padding each side, 3 channels
    let e0 = new Float32Array(stride);
    let e1 = new Float32Array(stride);
    let e2 = new Float32Array(stride);
    const W1 = [2, 4, 8, 4, 2]; // next row, offsets -2..2
    const W2 = [1, 2, 4, 2, 1]; // row after, offsets -2..2

    for (let y = 0; y < h; y++) {
        const ltr = y % 2 === 0;
        const dir = ltr ? 1 : -1;

        for (let n = 0; n < w; n++) {
            const x = ltr ? n : w - 1 - n;
            const i = (y * w + x) * 4;
            const a = data[i + 3] / 255;
            const xi = (x + 2) * 3;

            // transparent pixels count as white
            const r = data[i] * a + 255 * (1 - a) + e0[xi];
            const g = data[i + 1] * a + 255 * (1 - a) + e0[xi + 1];
            const b = data[i + 2] * a + 255 * (1 - a) + e0[xi + 2];

            let best = pal[0];
            let bestD = Infinity;
            for (let k = 0; k < pal.length; k++) {
                const p = pal[k];
                const d = (r - p[0]) ** 2 + (g - p[1]) ** 2 + (b - p[2]) ** 2;
                if (d < bestD) {
                    bestD = d;
                    best = p;
                }
            }
            codes[y * w + x] = best[3];

            const er = (r - best[0]) / 42;
            const eg = (g - best[1]) / 42;
            const eb = (b - best[2]) / 42;
            if (er === 0 && eg === 0 && eb === 0) continue;

            // same row, ahead of the pixel: 8, 4
            for (let s = 1; s <= 2; s++) {
                const j = xi + dir * s * 3;
                const wt = s === 1 ? 8 : 4;
                e0[j] += er * wt;
                e0[j + 1] += eg * wt;
                e0[j + 2] += eb * wt;
            }
            // next two rows
            for (let s = -2; s <= 2; s++) {
                const j = xi + s * 3;
                e1[j] += er * W1[s + 2];
                e1[j + 1] += eg * W1[s + 2];
                e1[j + 2] += eb * W1[s + 2];
                e2[j] += er * W2[s + 2];
                e2[j + 1] += eg * W2[s + 2];
                e2[j + 2] += eb * W2[s + 2];
            }
        }

        const t = e0; // roll the error rows
        t.fill(0);
        e0 = e1;
        e1 = e2;
        e2 = t;
    }
    return codes;
}

/** 2 pixels per byte, written twice (map0 + map1), wrapped in start# ... #end. */
function packHex368(codes, w, h) {
    const mapBytes = (w / 2) * h;
    const out = new Uint8Array(6 + mapBytes * 2 + 4);
    out.set([0x73, 0x74, 0x61, 0x72, 0x74, 0x23]); // "start#"
    let o = 6;
    for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x += 2) {
            out[o++] = ((codes[y * w + x] & 0x0f) << 4) | (codes[y * w + x + 1] & 0x0f);
        }
    }
    out.copyWithin(o, 6, 6 + mapBytes); // second copy
    o += mapBytes;
    out.set([0x23, 0x65, 0x6e, 0x64], o); // "#end"

    // Real bytes (no hex text): sent to the server as application/octet-stream.
    return { data: out, bytes: out.length };
}

/**
 * 3.68" tag: draws the product (3.52 layout scaled to 768x552), dithers it and
 * returns the payload as a pure hex-digit string (2 chars per byte) for /api/ble/send-hex.
 */
export async function generateImageAndHex368(product, options = {}) {
    await loadAppFonts();
    const canvas = await drawProductCanvas(product, '3.68', options);
    const dataUrl = canvas.toDataURL('image/png');
    const src = ROTATE_368_DEG === 180 ? rotate180(canvas) : canvas;
    const w = src.width;
    const h = src.height;
    const { data } = src.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, w, h);

    const usesColorArt = !!(options.bg_image || options.logo_image || product.food_type === 'veg');
    const codes = stuckiDither368(data, w, h, usesColorArt ? ALL_COLORS_368 : ACTIVE_COLORS_368);
    const { data: payload, bytes } = packHex368(codes, w, h);

    if (bytes !== PAYLOAD_368_BYTES) {
        console.warn('[imageHex] 3.68 bytes', bytes, 'expected', PAYLOAD_368_BYTES);
    }
    return { dataUrl, binary: payload, width: w, height: h, length: bytes, mode: 'sixColor368' };
}

export async function generatePreviewDataUrl(product, options = {}) {
    await loadAppFonts();
    const size = String(options.displaySize) === '3.68' ? '3.68' : (String(options.displaySize) === '2.9' ? '2.9' : '3.52');
    const canvas = await drawProductCanvas(product, size, options);
    return canvas.toDataURL('image/png');
}

/* ===== 3.68" panel — END ===== */

export default generateImageAndHex;