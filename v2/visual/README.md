# Track A: original photographic visual plates

All principal photographs are new, generative stills made for this production, not real station footage or archival photographs. The child snapshot, adult scar and recovered-object journal are fictional props. No real label, licensed third-party entertainment footage, or real missing child is depicted.

## Continuity bible

The station counter divides soft amber task lighting from the empty platform's muted teal tiled space. The older woman wears a tan coat, dusky plum scarf, short silver hair; the senior clerk wears a navy station jacket, pale blue shirt, ochre lanyard and white cotton gloves. The junior narrator has no visible face. A faded print, yellow whale bag, white shoe lace and thin pale line on the back of the left hand recur. A shallow focus macro is cut against a much wider space rather than repeating one shot at successive scales. Hold back the adult left hand until the last three seconds.

- `continuity.png`: original three-subject reference, used as the identity/cinematography image input for the following camera work.
- `frames/A01.jpg ... A28.jpg`: extracted portrait plates. Exact target size 1080×1920. Scaling is a cover crop, not a blank or blurred background fill. Originals vary in source pixel dimensions and are upsampled; there is no claim of native 1080p camera acquisition.
- `masks/Axx.png`: actual object-level mattes where useful. Artist-drawn subject bounds with image-edge GrabCut refinement; no generic alpha circle represented as person segmentation. In wide establishing shots no fake subject mask is supplied.
- `hand_mattes.json`: contact-frame polygon input, 180×320 coordinate system. `segment.py` converts it to aligned full-resolution 8-bit mattes.
- `revisions/A13_r1.jpg`: newly photographed-style replacement: dry picture at the outside base of the cup, NOT in the water. Its own matte is `revisions/A13_r1_matte.png`. Original image A13 remains for the round-zero comparison.
- `extract.py`: clips a safety inset and crops to target aspect without distorting, which removes sheet joins. Single-shot revisions load directly at portrait aspect.
- Camera animation, occlusion, light effects and captions run in the sibling motion pipeline. The source photographs themselves are not motion vectors or full 3D scenes.
