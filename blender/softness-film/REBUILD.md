# Rebuild / edit source

The released `ring-study.blend` is self-contained and needs no scripts. This archive is for rebuilding the scene or repeating the display-referred finishing pass.

Tested: Blender 4.3.2, Python 3 with NumPy/Pillow/SciPy, GCC with OpenMP, and FFmpeg 7.1. The 15 prebuilt graphical plates under `work/plates` are included. You do not need fonts to rebuild or render the scene. To redesign those PNGs, `make_titles.py` uses Noto Sans CJK, DM Mono and Space Grotesk. The optional contact-sheet builder in `assemble_master.py` also uses them. Adjust paths if your fonts live elsewhere.

```sh
blender -b -P build_scene.py
python make_foley.py
blender -b ring-study.blend -P pack_audio_verify.py
blender -b ring-study.blend -P add_controls.py
# All distinct poses are rendered from the real Blender meshes, no optical-flow interpolation.
blender -b ring-study.blend -t 5 -P render_sequence.py
g++ -std=c++17 -O3 -fPIC -shared -fopenmp guided_filter.cpp -o work/filter.so
KONGNO_CLEAN_ONLY=1 python finish_film.py
OPENBLAS_NUM_THREADS=1 python assemble_master.py
```

`KONGNO_SPP` optionally increases the render-stage sample count (5 by default with surface-guided denoising). The standalone `.blend` uses 40 samples with its packed compositor artwork. Bypassing the mastering scripts results in a slightly different grade. Audio script synthesizes and measures the foley locally; no third-party audio or downloaded textures are required.

`qa_scene.json` records nearest-triangle distances during approach, contact and exit; the small positive nominal clearance is deliberate to prevent the stylized glaze/sprinkles from clipping the sphere. The animation is art-directed, not a calibrated simulation or a real-world material test.
