/**
 * Icons: src/assets/allergens/*  (e.g. allergenfree.png, milk.jpg, propeanuts.png)
 */

const modules = import.meta.glob('../assets/allergens/*', {
    eager: true,
    import: 'default',
});

const FILE_URL = {};
for (const path of Object.keys(modules)) {
    const file = path.split('/').pop();
    if (!file || file.startsWith('._')) continue;
    FILE_URL[file.toLowerCase()] = modules[path];
}

function stem(name) {
    return String(name || '')
        .trim()
        .toLowerCase()
        .replace(/\s+/g, '')
        .replace(/[^a-z0-9_]/g, '');
}

export function listAllergenOptions() {
    const allergens = [];
    const proallergens = [];
    const seenA = new Set();
    const seenP = new Set();

    for (const file of Object.keys(FILE_URL)) {
        const i = file.lastIndexOf('.');
        const name = i >= 0 ? file.slice(0, i) : file;
        const ext = i >= 0 ? file.slice(i) : '';

        const isPro = name.startsWith('pro') || (ext === '.png' && name.startsWith('pro'));
        const label = name.replace(/^[._]+/, '').replace(/_/g, ' ');
        const value = label.toUpperCase();

        if (name.startsWith('pro')) {
            if (seenP.has(value)) continue;
            seenP.add(value);
            proallergens.push({ label, value, file });
        } else if (['.jpg', '.jpeg', '.png', '.webp'].includes(ext)) {
            if (seenA.has(value)) continue;
            seenA.add(value);
            allergens.push({ label, value, file });
        }
    }

    allergens.sort((a, b) => a.label.localeCompare(b.label));
    proallergens.sort((a, b) => a.label.localeCompare(b.label));
    return { allergens, proallergens };
}

export function resolveAllergenUrl(allergenName, { preferPro = false } = {}) {
    const key = stem(allergenName);
    if (!key) return null;

    const files = Object.keys(FILE_URL);
    const exts = preferPro ? ['.png', '.jpg', '.jpeg', '.webp'] : ['.jpg', '.jpeg', '.png', '.webp'];

    for (const ext of exts) {
        const f = `${key}${ext}`;
        if (FILE_URL[f]) {
            if (!preferPro && f.startsWith('pro')) continue;
            return FILE_URL[f];
        }
    }

    for (const f of files) {
        const n = f.replace(/\.(png|jpe?g|webp)$/i, '');
        if (!preferPro && n.startsWith('pro')) continue;
        if (n === key || n.includes(key) || key.includes(n)) {
            return FILE_URL[f];
        }
    }

    if (!preferPro && FILE_URL[`pro${key}.png`]) {
        return FILE_URL[`pro${key}.png`];
    }

    return null;
}

export function loadImage(src) {
    return new Promise((resolve) => {
        if (!src) {
            resolve(null);
            return;
        }
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => resolve(null);
        img.src = src;
    });
}

export async function loadAllergenImage(name) {
    const isPro = String(name || '').toUpperCase().startsWith('PRO');
    const url = resolveAllergenUrl(name, { preferPro: isPro });
    return loadImage(url);
}