"""Non-generative photo correction for real estate listings."""
import argparse
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageFilter, ImageOps

PRESETS = {
    'natural': (0.14, 0.16, 0.25, 0.15, 0.12),
    'balanced': (0.25, 0.24, 0.45, 0.22, 0.18),
    'bright': (0.38, 0.32, 0.60, 0.26, 0.20),
}
ADVANCED_PRESETS = ('clahe', 'retinex')
EXTRA_PRESETS = ('lime', 'shades_of_gray', 'gray_edge', 'exposure_fusion',
                 'guided_filter', 'interior')
PRO_PRESETS = ('interior_pro_natural', 'interior_pro_balanced', 'interior_pro_bright')
ALL_PRESETS = (*PRESETS, *ADVANCED_PRESETS, *EXTRA_PRESETS, *PRO_PRESETS)
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff'}
LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def load_rgb(path):
    with Image.open(path) as src:
        im = ImageOps.exif_transpose(src)
        profile = im.info.get('icc_profile')
        if profile:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(profile)),
                                           ImageCms.createProfile('sRGB'), outputMode='RGB')
        else:
            im = im.convert('RGB')
        return im.copy()


def enhance(im, preset='balanced', strength=1.0):
    if preset in PRO_PRESETS:
        from interior_pro import interior_pro
        return interior_pro(im, preset, strength)
    if preset in EXTRA_PRESETS:
        from illumination import extra_enhance
        return extra_enhance(im, preset, strength)
    if preset in ADVANCED_PRESETS:
        from advanced import advanced_enhance
        return advanced_enhance(im, enhance(im, 'balanced'), preset, strength)
    exposure, shadows, white_balance, denoise, sharpness = PRESETS[preset]
    rgb = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    y = rgb @ LUMA
    # Estimate white balance from relatively bright, low-saturation pixels.
    peak = rgb.max(axis=2)
    saturation = (peak - rgb.min(axis=2)) / np.maximum(peak, 1e-6)
    mask = (y > 0.35) & (y < 0.92) & (saturation < 0.23)
    if mask.sum() >= max(32, y.size * 0.005):
        neutral = np.median(rgb[mask], axis=0)
        gains = np.clip(neutral.mean() / np.maximum(neutral, 1e-6), 0.85, 1.15)
        rgb = np.clip(rgb * (1 + (gains - 1) * white_balance * strength), 0, 1)
    y = rgb @ LUMA
    # Lift shadows and midtones while retaining highlight headroom.
    target = y + strength * (exposure * y * (1-y) + shadows * np.sqrt(y) * (1-y)**2)
    target = np.clip(target, 0, 1)
    # Compress channel spread near white rather than clipping individual channels.
    gain = np.minimum(target / np.maximum(y, 1e-6), 1.85)
    delta = rgb - y[..., None]
    chroma = delta * gain[..., None]
    upper = np.max(chroma, axis=2)
    lower = -np.min(chroma, axis=2)
    scale = np.minimum(1, np.minimum((1-target)/np.maximum(upper, 1e-6),
                                      target/np.maximum(lower, 1e-6)))
    rgb = np.clip(target[..., None] + chroma * scale[..., None], 0, 1)
    out = Image.fromarray(np.rint(rgb * 255).astype(np.uint8))
    out = Image.blend(out, out.filter(ImageFilter.MedianFilter(3)), denoise * strength)
    out = Image.blend(out, out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=100, threshold=5)),
                      sharpness * strength)
    return out


def save_jpeg(im, path, quality):
    # Fresh metadata: no GPS or other original EXIF is published.
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f'Output already exists: {path}')
    with path.open('xb') as handle:
        im.save(handle, format='JPEG', quality=quality, subsampling=0, optimize=True,
                icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Image or directory (non-recursive)')
    parser.add_argument('output', type=Path, help='Separate output directory')
    parser.add_argument('--preset', choices=[*ALL_PRESETS, 'all'], default='balanced')
    parser.add_argument('--strength', type=float, default=1.0)
    parser.add_argument('--quality', type=int, default=95)
    parser.add_argument('--compare', action='store_true', help='Save side-by-side previews')
    args = parser.parse_args()
    if not 0 <= args.strength <= 1 or not 1 <= args.quality <= 100:
        parser.error('strength must be 0..1 and quality 1..100')
    if not args.source.exists():
        parser.error('source does not exist')
    if args.source.is_dir() and args.source.resolve() == args.output.resolve():
        parser.error('choose a separate output directory')
    files = sorted(p for p in args.source.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS) if args.source.is_dir() else [args.source]
    if not files:
        parser.error('no images found')
    failures = 0
    for path in files:
        try:
            original = load_rgb(path)
            for preset in ALL_PRESETS if args.preset == 'all' else [args.preset]:
                result = enhance(original, preset, args.strength)
                name = f'{path.name}_{preset}.jpg'
                save_jpeg(result, args.output / name, args.quality)
                if args.compare:
                    left = original.copy()
                    left.thumbnail((1000, 1000))
                    right = result.resize(left.size, Image.Resampling.LANCZOS)
                    preview = Image.new('RGB', (left.width*2, left.height))
                    preview.paste(left, (0, 0))
                    preview.paste(right, (left.width, 0))
                    save_jpeg(preview, args.output / 'compare' / name, 90)
                print(f'OK {path.name} -> {name}')
        except (OSError, ValueError) as exc:
            failures += 1
            print(f'ERROR {path}: {exc}')
    return int(failures > 0)


if __name__ == '__main__':
    raise SystemExit(main())
