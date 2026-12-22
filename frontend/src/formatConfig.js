//claod code for logo and bg
export const FORMAT_DEFAULTS = {
    generation_method: 'method1',
    name_font: 'Arial',
    desc_font: 'Arial',
    calories_font: 'Arial',
    calories_unit: 'kcal',
    logo_image: '',
    bg_image: '',
    allergens: [],
    pro_allergens: [],
    contains: [],
};

const STORAGE_KEY = 'epaper_format';

// The saved format includes the customer's logo and background images.
// Keep one copy PER LOGIN, otherwise two customers on the same computer would see each other's.
function currentUserId() {
    try {
        return JSON.parse(localStorage.getItem('epaper_user') || 'null')?.id ?? null;
    } catch {
        return null;
    }
}

function storageKey() {
    const id = currentUserId();
    return id != null ? `${STORAGE_KEY}:${id}` : STORAGE_KEY;
}

function readStored() {
    const key = storageKey();
    let raw = localStorage.getItem(key);
    if (!raw && key !== STORAGE_KEY) {
        // Saved before this update: the first login that opens the app takes it over,
        // and the shared copy is removed so the next customer starts clean.
        const legacy = localStorage.getItem(STORAGE_KEY);
        if (legacy) {
            localStorage.setItem(key, legacy);
            localStorage.removeItem(STORAGE_KEY);
            raw = legacy;
        }
    }
    return raw;
}

export function loadFormat() {
    try {
        const raw = readStored();
        if (!raw) return { ...FORMAT_DEFAULTS };
        const parsed = JSON.parse(raw);
        return {
            ...FORMAT_DEFAULTS,
            ...parsed,
            name_size: Number(parsed.name_size) || FORMAT_DEFAULTS.name_size,
            desc_size: Number(parsed.desc_size) || FORMAT_DEFAULTS.desc_size,
            calories_size:
                Number(parsed.calories_size) || FORMAT_DEFAULTS.calories_size,
            allergens: Array.isArray(parsed.allergens) ? parsed.allergens : [],
            pro_allergens: Array.isArray(parsed.pro_allergens)
                ? parsed.pro_allergens
                : [],
            contains: Array.isArray(parsed.contains) ? parsed.contains : [],
        };
    } catch {
        return { ...FORMAT_DEFAULTS };
    }
}

export function saveFormat(data) {
    const merged = {
        ...FORMAT_DEFAULTS,
        ...data,
        name_size: Number(data?.name_size) || FORMAT_DEFAULTS.name_size,
        desc_size: Number(data?.desc_size) || FORMAT_DEFAULTS.desc_size,
        calories_size:
            Number(data?.calories_size) || FORMAT_DEFAULTS.calories_size,
        allergens: Array.isArray(data?.allergens) ? data.allergens : [],
        pro_allergens: Array.isArray(data?.pro_allergens) ? data.pro_allergens : [],
        contains: Array.isArray(data?.contains) ? data.contains : [],
    };
    localStorage.setItem(storageKey(), JSON.stringify(merged));
    return merged;
}

export function getFormatForDraw() {
    return loadFormat();
}

export function fileToScaledDataUrl(file, maxSide = 400, mime = 'image/png') {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onerror = reject;
        reader.onload = () => {
            const img = new Image();
            img.onerror = reject;
            img.onload = () => {
                const scale = Math.min(1, maxSide / Math.max(img.width, img.height));
                const canvas = document.createElement('canvas');
                canvas.width = Math.max(1, Math.round(img.width * scale));
                canvas.height = Math.max(1, Math.round(img.height * scale));
                const c = canvas.getContext('2d');
                if (mime === 'image/jpeg') {
                    c.fillStyle = '#ffffff';
                    c.fillRect(0, 0, canvas.width, canvas.height);
                }
                c.drawImage(img, 0, 0, canvas.width, canvas.height);
                resolve(canvas.toDataURL(mime, 0.85));
            };
            img.src = reader.result;
        };
        reader.readAsDataURL(file);
    });
}