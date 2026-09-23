const fontModules = import.meta.glob('./assets/fonts/*.{ttf,otf,TTF,OTF,woff,woff2}', {
    eager: true,
    query: '?url',
    import: 'default',
});

/** Keep underscore names so they match files like luckiest_guy.ttf */
function fileToFamily(path) {
    const file = (path.split('/').pop() || '').replace(/\.(ttf|otf|woff2?)$/i, '');
    return (
        file
            .replace(/[-_]?Regular$/i, '')
            .replace(/[-_]?Bold$/i, '')
            .replace(/[-_]?Italic$/i, '')
            .replace(/[-_]?\d{3,4}$/i, '') // roboto_regular_400 → roboto_regular
            .replace(/-9zz5$/i, '')
            .replace(/-xJyV$/i, '')
            .trim() || 'Custom'
    );
}

function resolveUrl(mod) {
    if (typeof mod === 'string') return mod;
    if (mod && typeof mod.default === 'string') return mod.default;
    return null;
}

/** Optional: don’t load multi‑MB emoji fonts for product labels */
const SKIP = new Set(['emoji_font', 'emojione-android']);

export const FONT_ENTRIES = Object.entries(fontModules)
    .map(([path, mod]) => ({
        family: fileToFamily(path),
        url: resolveUrl(mod),
        path,
    }))
    .filter((e) => e.url && !SKIP.has(e.family.toLowerCase()));

export const FONT_FAMILIES = [
    'Arial',
    ...Array.from(new Set(FONT_ENTRIES.map((f) => f.family))).sort((a, b) =>
        a.localeCompare(b)
    ),
];

let fontsReady = null;

export function loadAppFonts() {
    if (fontsReady) return fontsReady;

    console.log('[fonts] count=', FONT_ENTRIES.length, FONT_FAMILIES);

    if (!FONT_ENTRIES.length) {
        console.warn('[fonts] none found — check src/assets/fonts/');
        fontsReady = Promise.resolve([]);
        return fontsReady;
    }

    fontsReady = Promise.all(
        FONT_ENTRIES.map(async ({ family, url }) => {
            try {
                if (![...document.fonts].some((f) => f.family === family)) {
                    const face = new FontFace(family, `url(${url})`);
                    document.fonts.add(await face.load());
                }
                await document.fonts.load(`16px "${family}"`);
                await document.fonts.load(`bold 16px "${family}"`);
                console.log('[fonts] ok', family);
                return family;
            } catch (e) {
                console.warn('[fonts] fail', family, e);
                return null;
            }
        })
    ).then((xs) => xs.filter(Boolean));

    return fontsReady;
}

export function resetAppFonts() {
    fontsReady = null;
}