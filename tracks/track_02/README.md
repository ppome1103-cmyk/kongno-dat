# 라면 한 젓가락 식히는 법

Original 16-scene absurd cause-and-effect miniature 3D comedy. All geometry and shading authored in `render.py`; no stock or third-party visual assets.

## Reproduction
`blender -b -t 3 --python render.py -- 0` renders scene 0. Omit the final `-- 0` to render all sixteen. CPU Cycles, 32 samples, 1080×1920 PNG. OpenImageDenoise is disabled because this Blender build does not include it.

`track.json` contains Korean TTS and separate display captions. Shared assembly applies camera motion, audio and captions; PNGs deliberately contain no text. Each output filename matches the scene index.

## Story
Tiny hot noodle → fan → wind generation → factory → cloud cooling → rain → dam → more power → refrigerated city → exhaust heat → space chimney → overheating moon → lunar fan → Earth brake → soggy cold noodles → microwave. The microwave returns the story to its original heat problem.

Do not interpret the absurd inventions as real engineering instructions.

## Object motion pass
Shots 01, 02, 03 and 12 animate the actual meshes of the fan blades about their hubs, not a spin of the entire flat image. 'motion/animate.py' renders a partial frame for each pose; 'motion/compose.py' composites those tiles over the high-resolution beauty plates. Shots 00 and 15 use 'motion/thermal.py' for the rising steam and the relit microwave glass. The remaining scenes use generated 3D plates with assembly camera movement. All motion inserts are 1080×1920, 30 fps.
