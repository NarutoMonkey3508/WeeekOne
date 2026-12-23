# 月下ノ鬼 – Demon Beneath the Moon

Source for a five-minute 3840×2160, 24 fps animated duel. A single reference picture is cut into
layers (two characters, sky, clouds, pagoda, trees, torii, lanterns), rigged, and animated with
procedural light effects: plasma orbs, neon flames, sword arcs, sky vortices, a galaxy that tears
across the scene, drifting glass, ink-splash cuts, refracting shockwaves, petals, lightning.

| File | What it does |
| --- | --- |
| `engine.py` | Canvas, textures, bloom, colour grade, shockwave refraction, impact frames, captions |
| `rig.py` | Character rigs, camera, layered background |
| `fx.py` | Flames, orbs, vortex, galaxies and the sky tear, glass shards, ink cuts, slashes, petals, lightning |
| `base.py` | Shot list, shared staging helpers |
| `film_a.py`, `film_b.py` | The 33 shots and their sound cues |
| `score.py` | Music and sound effects, timed from the same cues |
| `rim_light.py` | Bakes the neon edge light into the character layers (already applied in the zip) |
| `render.py` | Stills and the full render (4 processes, resumable) |

The artwork layers are not in this repository because it is public. Put the `.webp` files from the
artwork zip in `art_webp/` and run `python3 unpack_art.py` once.

```
pip install numpy opencv-python-headless scipy soundfile mido pillow skia-python
ART=art SC=2 CRF=17 python3 render.py render out     # SC: 2 = 4K, 1 = 1080p, .5 = 540p
python3 score.py audio                       # needs fluidsynth and the FluidR3 GM soundfont
```

The film contains rapid flashing.

`ART` points to the unpacked artwork folder (`ART=art`), `BC_CACHE` to a folder for generated textures.
Fonts: Cinzel, Shippori Mincho and Yuji Boku, all under the SIL Open Font License.
