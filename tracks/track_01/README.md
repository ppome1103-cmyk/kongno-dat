# 찜질방 코골이 격리기지

Original procedural miniature cutaway comedy. Assets and Python renderer are authored for this project; no third-party character meshes, footage, brand marks, or story adaptation.

## Render
Requires Blender 4.3+ (Cycles CPU). Run:

```sh
XDG_CACHE_HOME=/tmp/blender-cache blender -b -t 3 --python render.py
```

Individual shots: append `-- 0 5 14`. Script writes numbered portrait PNGs in this folder. Rendering uses actual 3D geometry/materials, not flat illustration. Character geometry intentionally resembles molded toy figures.

## Assembly
`track.json` supplies 15 Korean narration/caption segments. Scene duration and audio are controlled by parent assembler. No bottom captions are burned into image assets. Images compose important objects toward upper/middle screen; low visual region is plain backdrop for subtitles. The 3D scene progresses visibly through pillow fort, curtain, reversed slippers, decoy teddy, emergency eggs, and a communal table. Camera changes produce varied close-up/detail/wide views.

## Limits
This is fictional miniature visual comedy, not a tutorial for modifying public facilities. Pillow/towel tricks are intentionally ineffectual and the punchline reverses the original goal. No construction, trespass, theft, or hazardous procedures are depicted. The narration is synthetic TTS. Final timing, sound/music and whole-film QC are parent assembly responsibilities.

## Object motion pass
Shots 00, 02, 04 and 09 contain independently animated 3D objects (breathing snorer, springing pillow blocks, swinging towel panels, bouncing eggs). The motion assets are not zoom-only slides. 'motion/animate.py' renders twelve movement phases from their actual mesh, light and camera on a bounded tile. 'motion/compose.py' blends the tile over the full-size plate with a shot-specific eased camera move. Other shots use the full-size stills with assembly camera movement. Motion inserts are H.264, 1080×1920, 30 fps.
