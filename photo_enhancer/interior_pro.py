"""Non-generative interior photo pipeline with three bounded profiles."""
from dataclasses import dataclass
import cv2
import numpy as np
from PIL import Image
from illumination import (linearize, encode, luminance, guided_filter,
    shades_gains, gray_edge_gains, apply_gains, exposure_fusion, _boost)

@dataclass(frozen=True)
class Profile:
    denoise: float
    global_wb: float
    local_wb: float
    power: float
    max_gain: float
    fusion: float
    contrast: float
    sharpen: float

PROFILES = {
    'interior_pro_natural': Profile(.12,.55,.30,.34,2.2,.20,.12,.16),
    'interior_pro_balanced': Profile(.20,.80,.55,.48,3.3,.30,.20,.22),
    'interior_pro_bright': Profile(.27,.95,.75,.62,4.6,.40,.26,.27),
}


def local_balance(rgb, amount):
    """Estimate a slow, confidence-weighted residual illuminant field."""
    srgb = encode(rgb)
    peak = srgb.max(axis=2)
    saturation = (peak-srgb.min(axis=2))/np.maximum(peak,1e-6)
    weight = np.clip((.24-saturation)/.18,0,1)**2
    weight *= np.clip((peak-.25)/.20,0,1)*np.clip((.96-peak)/.14,0,1)
    sigma = max(1.,min(80.,min(peak.shape)*.12))
    def blur(x):
        return cv2.GaussianBlur(x,(0,0),sigma,borderType=cv2.BORDER_REFLECT)
    logs = np.log(np.maximum(rgb,.004))
    residual = logs.mean(axis=2)[...,None]-logs
    mass = blur(weight)
    field = np.stack([blur(weight*residual[...,i])/np.maximum(mass,1e-5)
                      for i in range(3)],axis=2)
    gains = np.exp(np.clip(field,-.18,.18))
    confidence = np.clip(mass/.08,0,1)
    # Low confidence areas retain global correction only.
    return apply_gains(rgb, 1+(gains-1)*confidence[...,None], amount)


def interior_pro(im, preset='interior_pro_balanced', strength=1.):
    if preset not in PROFILES or not 0 <= strength <= 1:
        raise ValueError('invalid profile or strength')
    p = PROFILES[preset]
    original = im.convert('RGB')
    if strength == 0:
        return original.copy()
    pixels = np.asarray(original)
    if pixels.min()==pixels.max() and pixels.min() in (0,255):
        return original.copy()
    if min(pixels.shape[:2]) >= 8:
        bgr = np.ascontiguousarray(pixels[...,::-1])
        clean = cv2.fastNlMeansDenoisingColored(bgr,None,3,3,7,21)[...,::-1]
        srgb = (pixels.astype(np.float32)*(1-p.denoise)+clean.astype(np.float32)*p.denoise)/255
    else:
        srgb = pixels.astype(np.float32)/255
    rgb = linearize(srgb)
    gains = np.sqrt(shades_gains(rgb)*gray_edge_gains(rgb))
    rgb = local_balance(apply_gains(rgb,gains,p.global_wb),p.local_wb)
    peak = rgb.max(axis=2)
    illumination = guided_filter(peak,peak,max(1,round(min(peak.shape)*.025)))
    gain = np.clip(np.maximum(illumination,.025)**(-p.power),1,p.max_gain)
    lime_result = _boost(rgb,gain)
    fused = exposure_fusion(rgb)
    # Parallel branches, not cumulative exposure boosts.
    toned = lime_result*(1-p.fusion)+fused*p.fusion
    lab = cv2.cvtColor(encode(toned),cv2.COLOR_RGB2LAB)
    l = np.clip(lab[...,0]/100,0,1)
    eq = cv2.createCLAHE(clipLimit=1.5,tileGridSize=(8,8)).apply(np.rint(l*255).astype(np.uint8))/255.
    gate = np.minimum(l/.15,1)*np.minimum((1-l)/.22,1)
    l = l+p.contrast*np.clip(eq-l,-.08,.12)*gate
    detail = l-cv2.GaussianBlur(l,(0,0),1.2)
    l += p.sharpen*np.clip(detail,-.035,.035)*gate*(np.abs(detail)>.008)
    lab[...,0] = np.clip(l,0,1)*100
    result = np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1)
    out = Image.fromarray(np.rint(result*255).astype(np.uint8))
    return Image.blend(original,out,strength)
