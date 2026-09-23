export const FORMAT_DEFAULTS = {
    generation_method: 'method1',
    name_font: 'Arial',
    desc_font: 'Arial',
    calories_font: 'Arial',
    calories_unit: 'kcal',
    allergens: [],
    pro_allergens: [],
    contains: [],
};

const STORAGE_KEY = 'epaper_format';

export function loadFormat() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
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
    localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
    return merged;
}

export function getFormatForDraw() {
    return loadFormat();
}