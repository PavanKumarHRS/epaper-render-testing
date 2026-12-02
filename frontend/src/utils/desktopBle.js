// // Desktop Bluetooth (Web Bluetooth) sender for the 2.9" e-paper tag.
// //
// // The ESP gateway writes the "start#...#end" text to the tag over BLE. In Desktop mode the
// // browser does that itself: connect to the tag, then write the same text in chunks.
// //
// // Nordic UART Service (NUS)
// export const DESKTOP_BLE_CONFIG = {
//     SERVICE_UUID: '6e400001-b5a3-f393-e0a9-e50e24dcca9e',
//     WRITE_CHAR_UUID: '6e400002-b5a3-f393-e0a9-e50e24dcca9e', // RX: browser -> tag
//     NOTIFY_CHAR_UUID: '6e400003-b5a3-f393-e0a9-e50e24dcca9e', // TX: tag -> browser
//     CHUNK_BYTES: 20, // safe for the default MTU (23). Raise to e.g. 100-240 if your tag negotiates a bigger MTU
//     CHUNK_DELAY_MS: 12, // pause between write-without-response chunks
// };
//
// const deviceCache = new Map(); // tag name -> BluetoothDevice
//
// export function isDesktopBleSupported() {
//     return typeof navigator !== 'undefined' && !!navigator.bluetooth;
// }
//
// function ensureSupported() {
//     if (!isDesktopBleSupported()) {
//         const secure = typeof window !== 'undefined' && window.isSecureContext;
//         throw new Error(
//             secure
//                 ? 'Web Bluetooth is not available. Use Chrome or Edge on desktop.'
//                 : 'Web Bluetooth needs HTTPS or http://localhost. Open the app via localhost or HTTPS.'
//         );
//     }
// }
//
// const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
//
// async function pickDevice(name) {
//     if (deviceCache.has(name)) return deviceCache.get(name);
//
//     // A tag paired earlier can be reused without a click (needed for "Send All").
//     if (navigator.bluetooth.getDevices) {
//         try {
//             const known = await navigator.bluetooth.getDevices();
//             const hit = known.find((d) => d.name === name);
//             if (hit) {
//                 deviceCache.set(name, hit);
//                 return hit;
//             }
//         } catch {
//             /* fall through to the chooser */
//         }
//     }
//
//     // Needs a user gesture (the Send button click).
//     let device;
//     try {
//         device = await navigator.bluetooth.requestDevice({
//             filters: [{ name }],
//             optionalServices: [DESKTOP_BLE_CONFIG.SERVICE_UUID],
//         });
//     } catch (err) {
//         if (err?.name === 'NotFoundError') {
//             throw new Error(`Tag "${name}" not selected / not found. Click Send on this token once to pair it.`);
//         }
//         if (err?.name === 'SecurityError') {
//             throw new Error(`Tag "${name}" is not paired yet. Click Send on this token once to pair it.`);
//         }
//         throw err;
//     }
//     deviceCache.set(name, device);
//     return device;
// }
//
// /**
//  * Writes payloadText (ASCII "start#...#end") to the tag.
//  * onProgress(percent 0-100, message)
//  */
// export async function sendPayloadViaDesktopBle({ deviceName, payloadText, onProgress }) {
//     ensureSupported();
//     const name = String(deviceName || '').trim();
//     if (!name) throw new Error('Token / device name required');
//
//     const { SERVICE_UUID, WRITE_CHAR_UUID, NOTIFY_CHAR_UUID, CHUNK_BYTES, CHUNK_DELAY_MS } = DESKTOP_BLE_CONFIG;
//     const progress = (p, m) => onProgress && onProgress(p, m);
//
//     progress(2, `Looking for ${name}…`);
//     const device = await pickDevice(name);
//
//     progress(8, 'Connecting…');
//     const server = device.gatt.connected ? device.gatt : await device.gatt.connect();
//
//     let notifyCh = null;
//     const onNotify = (e) => {
//         try {
//             console.log('[desktopBle] tag says:', new TextDecoder().decode(e.target.value));
//         } catch {
//             /* ignore */
//         }
//     };
//
//     try {
//         const service = await server.getPrimaryService(SERVICE_UUID);
//         const ch = await service.getCharacteristic(WRITE_CHAR_UUID);
//
//         // Same as the NUS example: subscribe to the tag's replies (optional, never blocks the send)
//         try {
//             notifyCh = await service.getCharacteristic(NOTIFY_CHAR_UUID);
//             await notifyCh.startNotifications();
//             notifyCh.addEventListener('characteristicvaluechanged', onNotify);
//         } catch {
//             notifyCh = null;
//         }
//         const noResp = !!ch.properties.writeWithoutResponse && !!ch.writeValueWithoutResponse;
//
//         const bytes = new TextEncoder().encode(payloadText);
//         const total = bytes.length;
//         progress(12, `Sending ${total} bytes…`);
//
//         for (let off = 0; off < total; off += CHUNK_BYTES) {
//             const chunk = bytes.slice(off, off + CHUNK_BYTES);
//             if (noResp) {
//                 await ch.writeValueWithoutResponse(chunk);
//                 await sleep(CHUNK_DELAY_MS);
//             } else {
//                 await ch.writeValueWithResponse(chunk);
//             }
//             const done = Math.min(off + CHUNK_BYTES, total);
//             progress(12 + Math.round((done / total) * 86), `Sending ${done}/${total} bytes`);
//         }
//         progress(100, 'Sent');
//     } finally {
//         try {
//             if (notifyCh) {
//                 notifyCh.removeEventListener('characteristicvaluechanged', onNotify);
//                 await notifyCh.stopNotifications();
//             }
//         } catch {
//             /* ignore */
//         }
//         try {
//             if (device.gatt.connected) device.gatt.disconnect();
//         } catch {
//             /* ignore */
//         }
//     }
// }


// Desktop Bluetooth (Web Bluetooth) sender for the 2.9" e-paper tag.
//
// The ESP gateway writes the "start#...#end" text to the tag over BLE. In Desktop mode the
// browser does that itself: connect to the tag, then write the same text in chunks.
//
// Nordic UART Service (NUS)
export const DESKTOP_BLE_CONFIG = {
    SERVICE_UUID: '6e400001-b5a3-f393-e0a9-e50e24dcca9e',
    WRITE_CHAR_UUID: '6e400002-b5a3-f393-e0a9-e50e24dcca9e', // RX: browser -> tag
    NOTIFY_CHAR_UUID: '6e400003-b5a3-f393-e0a9-e50e24dcca9e', // TX: tag -> browser
    // Fastest first. If a write fails, the whole image is re-sent with the next (smaller) profile.
    // The profile that worked is remembered for the rest of the session.
    // delay is only used in the unacknowledged fallback mode (see RELIABLE).
    PROFILES: [
        { chunk: 240, delay: 2 },
        { chunk: 120, delay: 4 },
        { chunk: 60, delay: 6 },
        { chunk: 20, delay: 12 }, // the old, slow, always-safe setting
    ],
    // true  = every chunk is written WITH response: the tag's BLE stack must acknowledge it before the
    //         next chunk is sent, so a chunk can never be silently dropped. (default)
    // false = write-without-response (faster but the browser cannot tell if the tag lost a chunk).
    RELIABLE: true,
    WRITE_RETRIES: 4, // retries of the SAME chunk on a transient "busy" error, before giving up
    START_PROFILE: 1, // 0 = fastest (240 B). 3 = always the old slow setting
    PROGRESS_EVERY_MS: 60, // limit UI updates so rendering never slows the transfer
};

const deviceCache = new Map(); // tag name -> BluetoothDevice

export function isDesktopBleSupported() {
    return typeof navigator !== 'undefined' && !!navigator.bluetooth;
}

function ensureSupported() {
    if (!isDesktopBleSupported()) {
        const secure = typeof window !== 'undefined' && window.isSecureContext;
        throw new Error(
            secure
                ? 'Web Bluetooth is not available. Use Chrome or Edge on desktop.'
                : 'Web Bluetooth needs HTTPS or http://localhost. Open the app via localhost or HTTPS.'
        );
    }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function pickDevice(name) {
    if (deviceCache.has(name)) return deviceCache.get(name);

    // A tag paired earlier can be reused without a click (needed for "Send All").
    if (navigator.bluetooth.getDevices) {
        try {
            const known = await navigator.bluetooth.getDevices();
            const hit = known.find((d) => d.name === name);
            if (hit) {
                deviceCache.set(name, hit);
                return hit;
            }
        } catch {
            /* fall through to the chooser */
        }
    }

    // Needs a user gesture (the Send button click).
    let device;
    try {
        device = await navigator.bluetooth.requestDevice({
            filters: [{ name }],
            optionalServices: [DESKTOP_BLE_CONFIG.SERVICE_UUID],
        });
    } catch (err) {
        if (err?.name === 'NotFoundError') {
            throw new Error(`Tag "${name}" not selected / not found. Click Send on this token once to pair it.`);
        }
        if (err?.name === 'SecurityError') {
            throw new Error(`Tag "${name}" is not paired yet. Click Send on this token once to pair it.`);
        }
        throw err;
    }
    deviceCache.set(name, device);
    return device;
}

/**
 * Writes ONE chunk and only returns once it is delivered. A transient "operation in progress / busy"
 * error is retried on the same chunk (the loop never moves on without a successful write).
 */
async function writeChunkReliably(ch, chunk, withResponse, retries) {
    for (let tries = 0; ; tries++) {
        try {
            if (withResponse) await ch.writeValueWithResponse(chunk);
            else await ch.writeValueWithoutResponse(chunk);
            return;
        } catch (err) {
            const transient = /in progress|busy|temporar/i.test(String(err?.message || err));
            if (!transient || tries >= retries) throw err;
            await sleep(25 * (tries + 1));
        }
    }
}

let workingProfile = null; // index of the profile that last completed, reused next time

/**
 * One full attempt: connect, write everything with `profile`, disconnect.
 * Errors thrown while writing carry err.dbleStage = 'write' (so the caller knows a smaller
 * packet size is worth trying); errors before that (connect, service lookup) do not.
 */
async function attemptSend(device, bytes, profile, progress, note) {
    const { SERVICE_UUID, WRITE_CHAR_UUID, NOTIFY_CHAR_UUID, PROGRESS_EVERY_MS, RELIABLE, WRITE_RETRIES } =
        DESKTOP_BLE_CONFIG;
    const total = bytes.length;

    progress(15, 'Connecting…', { stage: 'connecting', note });
    try {
        if (device.gatt.connected) device.gatt.disconnect(); // always start from a clean link
    } catch {
        /* ignore */
    }
    const server = await device.gatt.connect();

    let notifyCh = null;
    const onNotify = (e) => {
        try {
            console.log('[desktopBle] tag says:', new TextDecoder().decode(e.target.value));
        } catch {
            /* ignore */
        }
    };

    try {
        const service = await server.getPrimaryService(SERVICE_UUID);
        const ch = await service.getCharacteristic(WRITE_CHAR_UUID);

        // Same as the NUS example: subscribe to the tag's replies (optional, never blocks the send)
        try {
            notifyCh = await service.getCharacteristic(NOTIFY_CHAR_UUID);
            await notifyCh.startNotifications();
            notifyCh.addEventListener('characteristicvaluechanged', onNotify);
        } catch {
            notifyCh = null;
        }
        // Acknowledged writes whenever the characteristic allows them
        const canAck = !!ch.properties.write && !!ch.writeValueWithResponse;
        const withResponse = RELIABLE ? canAck || !ch.properties.writeWithoutResponse : false;
        const noResp = !withResponse;
        const modeNote = noResp ? 'unacknowledged mode' : undefined;
        note = note || modeNote;

        progress(20, `Sending 0/${total} bytes`, { stage: 'sending', sent: 0, total, note });

        const t0 = performance.now();
        let lastEmit = 0;
        let written = 0; // bytes the tag has confirmed
        for (let off = 0; off < total; off += profile.chunk) {
            const chunk = bytes.subarray(off, off + profile.chunk); // view, no copy
            try {
                await writeChunkReliably(ch, chunk, withResponse, WRITE_RETRIES);
                if (noResp && profile.delay) await sleep(profile.delay);
            } catch (err) {
                err.dbleStage = 'write';
                err.sentBytes = off;
                throw err;
            }

            const done = Math.min(off + profile.chunk, total);
            const now = performance.now();
            if (done === total || now - lastEmit >= PROGRESS_EVERY_MS) {
                lastEmit = now;
                const rate = Math.round(done / Math.max(0.001, (now - t0) / 1000));
                progress(20 + Math.round((done / total) * 80), `Sending ${done}/${total} bytes`, {
                    stage: 'sending',
                    sent: done,
                    total,
                    rate,
                    note,
                });
            }
            written += chunk.length;
        }

        // Nothing may be missing: every byte must have been confirmed before we call it done.
        if (written !== total) {
            const err = new Error(`Only ${written}/${total} bytes were delivered`);
            err.dbleStage = 'write';
            err.sentBytes = written;
            throw err;
        }
    } finally {
        try {
            if (notifyCh) {
                notifyCh.removeEventListener('characteristicvaluechanged', onNotify);
                await notifyCh.stopNotifications();
            }
        } catch {
            /* ignore */
        }
        try {
            if (device.gatt.connected) device.gatt.disconnect();
        } catch {
            /* ignore */
        }
    }
}

/**
 * Writes payloadText (ASCII "start#...#end") to the tag.
 * onProgress(percent 0-100, message, info)
 *   info = { stage: 'scanning' | 'connecting' | 'sending' | 'done', sent, total, rate?, note? }
 */
export async function sendPayloadViaDesktopBle({ deviceName, payloadText, onProgress }) {
    ensureSupported();
    const name = String(deviceName || '').trim();
    if (!name) throw new Error('Token / device name required');

    const { PROFILES, START_PROFILE } = DESKTOP_BLE_CONFIG;
    const progress = (p, m, info) => onProgress && onProgress(p, m, info);

    progress(5, `Scanning for ${name}…`, { stage: 'scanning' });
    const device = await pickDevice(name);

    const bytes = new TextEncoder().encode(payloadText);
    const total = bytes.length;
    const first = workingProfile ?? Math.min(Math.max(START_PROFILE, 0), PROFILES.length - 1);

    let lastErr = null;
    for (let pi = first; pi < PROFILES.length; pi++) {
        const profile = PROFILES[pi];
        const note = pi > first ? `retry ${profile.chunk} B packets` : undefined;
        try {
            await attemptSend(device, bytes, profile, progress, note);
            workingProfile = pi;
            progress(100, 'Sent', { stage: 'done', sent: total, total });
            return;
        } catch (err) {
            lastErr = err;
            // Only a failed write is fixed by smaller packets. Connect/lookup errors are not.
            if (err?.dbleStage !== 'write' || pi === PROFILES.length - 1) break;
            console.warn(`[desktopBle] ${profile.chunk} B packets failed at ${err.sentBytes}/${total}, retrying smaller`, err);
            await sleep(700); // let the tag drop the old link before reconnecting
        }
    }

    workingProfile = null; // re-probe next time
    if (lastErr?.dbleStage === 'write') {
        throw new Error(`Tag disconnected/failed at ${lastErr.sentBytes}/${total} bytes: ${lastErr.message}`);
    }
    throw lastErr;
}