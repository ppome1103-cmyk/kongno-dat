# B — 끝만 접어 두랬더니

Actual Blender mesh animation, not a crossfade of exported stills. Z-up, -Y camera front. A true orbit/dolly keeps the tabletop, room and neighbourhood in one Blender world. An original cutaway room, mug, price tag, tape spool, knurled rollers and street buildings are built procedurally by `v2/visual/B/assets.py`. `ribbons.py` generates 3D growing adhesive strips. `camera_path.py` computes a position, quaternion, look target and focal length on every frame. `finish.py` refuses missing source frames. Kinetic captions use Typecast's actual returned words after retiming.

**Engine preflight** (done before production): Blender 4.3.2 Cycles CPU, 180×320, 30/30 unique true 3D frames in 3.285s. The probe MP4, pixel metrics and camera transforms are in this folder. EEVEE Next software rendering produced EGL warnings and was much slower at 64 default samples. No attempt was made to pass off a still sequence as a working engine.

**Required:** Blender 4.3 with Cycles, FFmpeg with libass and libx264, Noto Sans CJK KR, NumPy, Pillow, OpenCV. Working JPEG frames may be stored outside the repository. Render targets and actual native size are recorded per round; encoded delivery is 1080×1920/30.

~~~sh
mkdir -p /tmp/kng-b /tmp/kng-v2-xdg
KNG_ENGINE=CYCLES KNG_TEST=/tmp/kng-b blender -b -P v2/motion/B/probe.py
# Use --round 0, KNG_WIDTH=360, original round0 master for the baseline.
# R1 is a 648×1152 working ray-traced sequence, not an interpolation of R0.
KNG_ROUND=1 KNG_WIDTH=648 KNG_CPU=8 KNG_OUT=/tmp/kng-br1 blender -b -t 8 -P v2/motion/B/scene.py
XDG_CACHE_HOME=/tmp/kng-v2-xdg python3 v2/motion/B/finish.py /tmp/kng-br1 /tmp/kng-b/b_r1.mp4 --round 1 --mix v2/sound/work_b/round1/master.wav
python3 v2/motion/caption_audit.py /tmp/kng-b/b_r1.mp4
~~~

* `KNG_STILL=1,313,625` is for explicitly labelled look-development checks only. Do not use it to make a deliverable.
* `KNG_START` and `KNG_END` can re-render a contiguous subset *after* copying the other genuine 30fps frames verbatim. Revision-specific camera and material settings must never silently change frames being reused.
* A color/normal-based cel material with a physical Cycles diffuse lobe receives three colored light directions and casts shadows. Black geometry accents, grazing-angle ink and an image-space discontinuity pass produce outlines at the native image resolution before a Lanczos upscale.
* Word-timed type is burned once, on top of the real 3D frames. The camera transform export excludes moving objects, lighting, artwork and captions. In addition to camera transform differences, QA measures movement in decoded unlabeled video regions.
* Code, glyphs and procedural models are authored for this film; no external stock mesh licenses are claimed. Audio rights are documented separately by the sound team.

**Final render (R2)**

~~~sh
# Start from the repository root. Use the restored Typecast stems/master after the sound stage.
mkdir -p /tmp/kng-br2 /tmp/kng-output /tmp/kng-v2-xdg
KNG_ROUND=2 KNG_WIDTH=648 KNG_CPU=8 KNG_OUT=/tmp/kng-br2 blender -b -t 8 -P v2/motion/B/scene.py
XDG_CACHE_HOME=/tmp/kng-v2-xdg python3 v2/motion/B/finish.py /tmp/kng-br2 /tmp/kng-output/track_b.mp4 --round 2 --mix v2/sound/work_b/master.wav
XDG_CACHE_HOME=/tmp/kng-v2-xdg python3 v2/motion/caption_audit.py /tmp/kng-output/track_b.mp4
~~~

The finished film has 936 unique native ray-rendered time samples (31.20 seconds at 30 fps), not 936 interpolations from a low-frame-rate video. Working B images are 648×1152; delivery video is **1080×1920 encoded, not native 1080 rendering**. Korean captions are rasterized at the full delivery size. R0 had a 360×640 camera pass. R1 re-rendered all 936 images at 648×1152, with actual mug/box hinge motion, two physical cross-set tape bridges, and a continuous colored cyclorama. The last R2 pass reused R1's original first 738 reviewed images, re-ray-traced the last 198, rebuilt the entire mux with the R2 Typecast/foley master, and repeated post-render inspection. `payoff.py` articulates a separately bent thumb against the returning opening index, adjusts the tape fold and grounds the raised neighbourhood with a graded pool in addition to Cycles shading. The lens pulls back to show the gap. No use of static substitute shots.

The output frame-hash counts represent native pre-compositing image buffers; the camera-position report is a separate actual transform check, not a measurement of optical flow, editing pace or physical plausibility.
