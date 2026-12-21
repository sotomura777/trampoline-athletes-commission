"""Cut a person out of a photo with the BiRefNet model (MIT licence).

The model is not in the repository. Get it once:
https://github.com/danielgatis/rembg/releases/download/v0.0.0/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx
"""
import numpy as np
import onnxruntime
from PIL import Image, ImageDraw, ImageOps

SIDE = 1024
MEAN = [0.485, 0.456, 0.406]
SPREAD = [0.229, 0.224, 0.225]


class Cutter:
    def __init__(self, model_path):
        self.session = onnxruntime.InferenceSession(model_path)

    def mask(self, photo):
        pixels = np.asarray(photo.resize((SIDE, SIDE), Image.LANCZOS), dtype=np.float32) / 255
        pixels = ((pixels - MEAN) / SPREAD).transpose(2, 0, 1)[None].astype(np.float32)
        answer = self.session.run(None, {self.session.get_inputs()[0].name: pixels})[-1][0, 0]
        person = 1 / (1 + np.exp(-answer))
        return Image.fromarray((person * 255).astype('uint8')).resize(photo.size, Image.LANCZOS)

    def cut(self, path, crop=None, erase=()):
        """crop: left, top, right, bottom. erase: polygons to remove. Both as fractions of the photo."""
        photo = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        width, height = photo.size
        if crop:
            left, top, right, bottom = crop
            photo = photo.crop((int(left * width), int(top * height), int(right * width), int(bottom * height)))
        mask = self.mask(photo)
        pen = ImageDraw.Draw(mask)
        for polygon in erase:
            pen.polygon([(x * photo.width, y * photo.height) for x, y in polygon], fill=0)
        person = photo.convert('RGBA')
        person.putalpha(mask)
        return person
