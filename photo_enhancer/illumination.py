"""Bounded, non-generative illumination and color correction for listings."""
import cv2
import numpy as np
from PIL import Image

EXTRA_PRESETS = ('lime', 'shades_of_gray', 'gray_edge', 'exposure_fusion',
                 'guided_filter', 'interior')
EPS = 1e-6


def linearize(rgb):
    return np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055)**2.4)


def encode(rgb):
    rgb = np.clip(rgb, 0, 1)
    return np.where(rgb <= .0031308, 12.92 * rgb, 1.055 * rgb**(1/2.4) - .055)


def luminance(rgb):
    return rgb[..., 0]*.2126 + rgb[..., 1]*.7152 + rgb[..., 2]*.0722


def guided_filter(guide, source, radius, epsilon=.0025):
    """Scalar local linear guided filter, He, Sun and Tang (2010)."""
    guide = np.asarray(guide, dtype=np.float32)
    source = np.asarray(source, dtype=np.float32)
    if guide.ndim != 2 or guide.shape != source.shape or radius < 0 or epsilon <= 0:
        raise ValueError('invalid guided filter arguments')
    k = (2*radius+1, 2*radius+1)
    def mean(x):
        return cv2.boxFilter(x, -1, k, normalize=True, borderType=cv2.BORDER_REFLECT)
    mi, mp = mean(guide), mean(source)
    var = np.maximum(mean(guide*guide)-mi*mi, 0)
    cov = mean(guide*source)-mi*mp
    a = cov/(var+epsilon)
    b = mp-a*mi
    return mean(a)*guide+mean(b)


def _sample(rgb, limit=900):
    h, w = rgb.shape[:2]
    factor = min(1., limit/max(h,w))
    if factor == 1:
        return rgb
    return cv2.resize(rgb, (max(1, round(w*factor)), max(1, round(h*factor))),
                      interpolation=cv2.INTER_AREA)


def _valid(rgb):
    peak = rgb.max(axis=2)
    # Do not infer illuminant from black/noisy or nearly clipped pixels.
    return (peak > .015) & (peak < .94)


def _gains(stat, count):
    if count < 16 or np.min(stat) < 1e-5:
        return np.ones(3, dtype=np.float32)
    # Geometric mean leaves overall exposure approximately unchanged.
    gain = np.exp(np.mean(np.log(stat))) / stat
    return np.clip(gain, .80, 1.25).astype(np.float32)


def shades_gains(rgb, p=6):
    """Minkowski p-norm color constancy in linear RGB."""
    small = _sample(rgb)
    mask = _valid(small)
    if mask.sum() < 16:
        return np.ones(3, dtype=np.float32)
    stat = np.mean(small[mask]**p, axis=0)**(1/p)
    return _gains(stat, int(mask.sum()))


def gray_edge_gains(rgb, p=4):
    """First-order Gray Edge: Minkowski norm of smoothed RGB gradients."""
    small = _sample(rgb)
    if min(small.shape[:2]) < 3:
        return np.ones(3, dtype=np.float32)
    smooth = cv2.GaussianBlur(small, (0,0), 1.)
    dx = cv2.Sobel(smooth, cv2.CV_32F, 1, 0, ksize=3, scale=.125)
    dy = cv2.Sobel(smooth, cv2.CV_32F, 0, 1, ksize=3, scale=.125)
    edges = np.sqrt(dx*dx+dy*dy)
    valid = cv2.erode(_valid(small).astype(np.uint8), np.ones((5,5), np.uint8)).astype(bool)
    valid &= edges.max(axis=2) > .004
    if valid.sum() < 16:
        return np.ones(3, dtype=np.float32)
    stat = np.mean(edges[valid]**p, axis=0)**(1/p)
    return _gains(stat, int(valid.sum()))


def apply_gains(rgb, gains, amount=.65):
    # Use one correction per channel, with a common highlight gate.
    gate = np.clip((1-rgb.max(axis=2))/.18, 0, 1)[..., None]
    return np.clip(rgb*(1 + amount*gate*(gains-1)), 0, 1)


def _boost(rgb, gain):
    peak = rgb.max(axis=2)
    # Avoid clipping, excessive shadow noise and alteration of white pixels.
    gain = 1 + (np.maximum(gain,1)-1)*np.minimum(peak/.025,1)*(1-peak)**.65
    gain = np.minimum(gain, 1/np.maximum(peak,EPS))
    return np.clip(rgb*gain[...,None], 0, 1)


def lime(rgb):
    """LIME-inspired max-channel illumination, refined by guided filtering.
    This is not the original paper's optimization solver.
    """
    initial = rgb.max(axis=2)
    radius = max(1, round(min(initial.shape)*.025))
    illumination = guided_filter(initial, initial, radius)
    gain = np.clip(np.maximum(illumination,.035)**(-.32),1,2.0)
    return _boost(rgb, gain)


def guided_tone(rgb):
    """Edge-preserving base/detail illumination compression."""
    y = luminance(rgb)
    radius = max(1, round(min(y.shape)*.045))
    base = np.clip(guided_filter(y, y, radius), 0, 1)
    gain = np.clip((np.maximum(base,.035))**(-.26),1,1.8)
    return _boost(rgb, gain)


def exposure_fusion(rgb):
    """Mertens fusion of virtual exposures of a single source (not true HDR)."""
    if min(rgb.shape[:2]) < 8:
        return guided_tone(rgb)
    frames = []
    for power in (1., .83, .66):
        srgb = encode(rgb**power)
        frames.append(np.rint(srgb[...,::-1]*255).astype(np.uint8))
    merged = cv2.createMergeMertens(1., .15, 1.).process(frames)
    if not np.isfinite(merged).all():
        return guided_tone(rgb)
    fused = linearize(np.clip(merged[...,::-1],0,1))
    # Limit fusion artifacts: use luminance gain only, preserve original chroma.
    y = luminance(rgb)
    gain = np.clip(luminance(fused)/np.maximum(y,EPS),1,2)
    return _boost(rgb, gain)


def extra_enhance(im, preset, strength=1.):
    if preset not in EXTRA_PRESETS or not 0 <= strength <= 1:
        raise ValueError('invalid preset or strength')
    original = im.convert('RGB')
    if strength == 0:
        return original.copy()
    rgb = linearize(np.asarray(original,dtype=np.float32)/255)
    if preset == 'shades_of_gray':
        out = apply_gains(rgb, shades_gains(rgb))
    elif preset == 'gray_edge':
        out = apply_gains(rgb, gray_edge_gains(rgb))
    elif preset == 'lime':
        out = lime(rgb)
    elif preset == 'guided_filter':
        out = guided_tone(rgb)
    elif preset == 'exposure_fusion':
        out = exposure_fusion(rgb)
    else:
        # Conservative consensus between two global illuminant estimates.
        gains = np.sqrt(shades_gains(rgb)*gray_edge_gains(rgb))
        corrected = apply_gains(rgb, gains, .55)
        # Guided refinement is already part of LIME; don't compound boosts.
        out = lime(corrected)
    result = Image.fromarray(np.rint(encode(out)*255).astype(np.uint8))
    return Image.blend(original, result, strength)
