"""Conservative LAB CLAHE and multiscale Retinex-inspired tone correction."""
import cv2
import numpy as np
from PIL import Image

ADVANCED_PRESETS = ('clahe', 'retinex')


def clahe_lightness(light):
    """Limit local contrast; avoid global histogram stretching."""
    encoded = np.rint(light * 255).astype(np.uint8)
    equalized = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(encoded)
    delta = np.clip(equalized.astype(np.float32) / 255 - light, -0.07, 0.20)
    gate = np.minimum(light / 0.12, 1) * np.minimum((1-light) / 0.22, 1)
    return np.clip(light + 0.58 * delta * gate, 0, 1)


def retinex_lightness(light):
    """Multiscale log-surround estimate with bounded illumination compression."""
    h, w = light.shape
    scale = min(1.0, 480 / max(h, w))
    small = cv2.resize(light, (max(1, round(w*scale)), max(1, round(h*scale))),
                       interpolation=cv2.INTER_AREA)
    log_surround = np.zeros_like(small)
    for sigma in (4, 18, 55):
        surround = cv2.GaussianBlur(small, (0, 0), sigma, borderType=cv2.BORDER_REFLECT)
        log_surround += np.log(np.maximum(surround, 0.025)) / 3
    log_surround = cv2.resize(log_surround, (w, h), interpolation=cv2.INTER_LINEAR)
    gain = np.clip(np.exp(-0.38 * log_surround), 1, 1.55)
    # Taper correction near black (noise) and white (window highlights).
    gate = np.minimum(light / 0.10, 1) * (1-light)**0.8
    return np.clip(light + light * (gain-1) * gate, 0, 1)


def advanced_enhance(original, base, preset, strength):
    if preset not in ADVANCED_PRESETS:
        raise ValueError(f'Unknown advanced preset: {preset}')
    original = original.convert('RGB')
    if strength == 0:
        return original.copy()
    rgb = np.asarray(base, dtype=np.float32) / 255
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    light = np.clip(lab[..., 0] / 100, 0, 1)
    adjusted = clahe_lightness(light) if preset == 'clahe' else retinex_lightness(light)
    lab[..., 0] = adjusted * 100
    corrected = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    out = Image.fromarray(np.rint(np.clip(corrected, 0, 1)*255).astype(np.uint8))
    return Image.blend(original, out, strength)
