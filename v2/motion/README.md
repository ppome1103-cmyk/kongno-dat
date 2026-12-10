# Track A · 2.5D compositor

Inputs: the 26 baseline art plates (28 in R1/R2) and their mattes, native Typecast word timings after the documented audio edit, the approved 22 phrases and shot directions, and the final WAV mix. The compositor never substitutes another voice or estimates syllable timings.

Requires FFmpeg with libx264, AAC, libass and a Korean CJK sans font (Noto Sans CJK KR at the Linux fonts-noto-cjk system path).

    python -m pip install -r v2/motion/requirements.txt
    python v2/motion/make_a.py --round 0 --out /tmp/kng_v2_review/a_r0.json
    python v2/motion/render.py --manifest /tmp/kng_v2_review/a_r0.json --out /tmp/kng_v2_review/a_r0.mp4 \
      --audio v2/sound/work_a/round0/master.wav --work-width 1080 --workers 3 --round 0 --cache /tmp/kng_v2_shotcache
    python v2/motion/caption_audit.py /tmp/kng_v2_review/a_r0.mp4

For rounds 1 and 2 use the current v2/sound/work_a/master.wav (not the round0 mix). Starting from a fresh checkout, the current render reproduces the final R2 compositor. The evaluated R0 and R1 were executed before subsequent QA-directed implementations; their visual grids and independent measured evidence are retained under v2/qa. Use the same commands with round 1 and round 2 after recording independent QA findings and adding corresponding shot overrides. The encoder may reuse a verified clean intermediate if its images, mask, shot parameters, implementation and resolution are byte-identical. Every round is rendered into a separate complete H.264 file and its own subtitle track; technical and visual findings are separate from subjective viewing quality.

Per-shot masks create two depth planes: an independent object matte over a restored background edge. The inner subject pixels are kept behind the moving subject, while newly exposed silhouette edges come from inpainting. When a mask is unavailable, an analytic optical-depth field weights nearer/farther planes; this is explicitly marked in the metadata and is not claimed as object segmentation. Camera paths use lateral travel, dolly, reverse moves, mild roll and restrained handheld motion. Pulsating fluorescent light, vignette and small temporal grain are rendered spatially. Actual subtitle bounds are measured in a separate raster pass with a nonmatching background color and the identical ASS filter. Do not count the display offsets as proof of independent acoustic alignment.

The entire piece is 2.5D and should not be described as native moving live action or a fully volumetric reconstruction.

## Authored action edits
R1 corrects the handedness of the final optical match, invalid cup/photo geometry, a blank LED sign, weak knocks and a standing-actor hold. In R2 the timestamped glove insert bridges a pose which had lasted 3.4 seconds; the clock/paper sequence is no longer interrupted by the extra shot. The opening bezel has its own projected PA logo. On the ending shot the actors, counter decoration and room are segmented; the two actors recede with separately phased motion over a restored background. These transformations are 2.5D layers, not newly filmed or generated running footage.
