"""Turn a cut-out photo into the two-ink screen print used across the site: navy dots on paper white."""
import numpy as np
from PIL import Image, ImageFilter

INK = np.array([10, 15, 60])
PAPER = np.array([255, 250, 244])


def tight(photo):
    """Crop a cut-out to the person."""
    alpha = photo.getchannel('A').point(lambda v: 255 if v > 40 else 0)
    return photo.crop(alpha.getbbox())


def blurred(values, size, radius):
    """Wide blur, done at one eighth of the size."""
    width, height = size
    small = Image.fromarray(values.clip(0, 255).astype('uint8')).resize((max(1, width // 8), max(1, height // 8)))
    wide = small.filter(ImageFilter.GaussianBlur(radius / 8)).resize(size)
    return np.asarray(wide, dtype=np.float32)


def tones(photo, gamma, local=0.45):
    """Greys of the person from 0 (darkest) to 1 (lightest), with the local contrast lifted."""
    alpha = np.asarray(photo.getchannel('A'), dtype=np.float32) / 255
    grey = photo.convert('RGB').convert('L').filter(ImageFilter.UnsharpMask(3, 120, 2))
    grey = np.asarray(grey, dtype=np.float32)
    radius = max(8, photo.height // 14)
    weight = blurred(alpha * 255, photo.size, radius) / 255
    mean = blurred(grey * alpha, photo.size, radius) / np.maximum(weight, 0.15)
    lifted = grey + (grey - mean) * local
    dark, light = np.percentile(lifted[alpha > 0.6], [3, 88])
    return ((lifted - dark) / (light - dark)).clip(0, 1) ** gamma, alpha


def coloured(share, alpha):
    """Mix ink and paper. share: 0 is ink, 1 is paper."""
    rgb = (INK + (PAPER - INK) * share[..., None]).round().astype('uint8')
    edge = ((alpha - 0.35) / 0.4).clip(0, 1)
    return Image.fromarray(np.dstack([rgb, (edge * 255).astype('uint8')]), 'RGBA')


def screen_print(photo, height, pitch=8.0, gamma=0.85):
    """The large version: dots. pitch is the distance between dots, in pixels."""
    photo = tight(photo)
    photo = photo.resize((round(photo.width * height / photo.height), height), Image.LANCZOS)
    tone, alpha = tones(photo, gamma)
    rows, columns = np.mgrid[0:height, 0:photo.width].astype(np.float32)
    dots = (np.cos(2 * np.pi * columns / pitch) + np.cos(2 * np.pi * rows / pitch)) / 4 + 0.5
    share = ((tone - (0.08 + 0.84 * dots)) * pitch * 0.55 + 0.5).clip(0, 1)
    share = np.where(tone > 0.965, 1, np.where(tone < 0.03, 0, share))
    return coloured(share, alpha)


def duotone(photo, height, gamma=0.8):
    """The small version for thumbnails: the same two inks without dots, which would shimmer at that size."""
    photo = tight(photo)
    photo = photo.resize((round(photo.width * height / photo.height), height), Image.LANCZOS)
    return coloured(*tones(photo, gamma))
