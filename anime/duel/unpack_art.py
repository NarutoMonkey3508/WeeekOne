"""art_webp/*.webp (lossless layers) -> art/*.npy, the form rig.py loads."""
import glob, os
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{here}/art', exist_ok=True)
for p in sorted(glob.glob(f'{here}/art_webp/*.webp')):
    n = os.path.basename(p)[:-5]; np.save(f'{here}/art/{n}.npy', np.array(Image.open(p).convert('RGB' if n[0] == 'G' else 'RGBA'))); print(n)
