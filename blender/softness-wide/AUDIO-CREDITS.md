# Recorded Foley sources

All excerpts used are verified on each recorder’s item page under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The photos/avatars and the site’s text are not part of this delivery. These are actual field/foley recordings, not generated sounds. The MP3 high-quality previews listed below are the exact source media decoded for the edit; output WAVs are PCM.

## Source recordings

- **corn**: [Kneading dough in metal pot by jb_stems](https://freesound.org/people/jb_stems/sounds/612769/) · [source audio](https://cdn.freesound.org/previews/612/612769_1056843-hq.mp3) · CC0 1.0 · source SHA256 `98e7f5e4222ddfa770c3a7b546ba940977a71863216d42219a9b549c36332dd6`.
- **cylinder**: [Small Hollow Metal Cylinder Impacts by loganzsound](https://freesound.org/people/loganzsound/sounds/850724/) · [source audio](https://cdn.freesound.org/previews/850/850724_16682330-hq.mp3) · CC0 1.0 · source SHA256 `a5992e90cfd3a439b0237b3083a6ee7a1fe092728bfa3e389384b38b531e0d83`.
- **ground**: [ball bearing on ground.wav by beskhu](https://freesound.org/people/beskhu/sounds/273916/) · [source audio](https://cdn.freesound.org/previews/273/273916_1031833-hq.mp3) · CC0 1.0 · source SHA256 `87f410fca3f8376cde9d20a3b05acd8375e8ed369ca79229cab485703e6ca3cc`.
- **marble**: [Marbles_Bouncing on wooden floor 1.wav by KaleidacousticsAudio](https://freesound.org/people/KaleidacousticsAudio/sounds/628994/) · [source audio](https://cdn.freesound.org/previews/628/628994_13875907-hq.mp3) · CC0 1.0 · source SHA256 `111520c165c0d74476c4a4f800e66daaad35ddc618431be6d6bd3bf0edd9ef8c`.
- **pizza**: [Squishing Sound.WAV by Radio-Brain](https://freesound.org/people/Radio-Brain/sounds/403915/) · [source audio](https://cdn.freesound.org/previews/403/403915_7678439-hq.mp3) · CC0 1.0 · source SHA256 `a85ce50e85ec1e1a973845955b19620267998bfd57a12b7b0a7628a028ded738`.
- **sourdough**: [Wet Sourdough Starter Kneading by marlonnnnnn](https://freesound.org/people/marlonnnnnn/sounds/837964/) · [source audio](https://cdn.freesound.org/previews/837/837964_195590-hq.mp3) · CC0 1.0 · source SHA256 `b9c8af66250276e7b0fbd7d40a2fdefd91ee0e0955ae8decfbd6203a9db6ff0a`.
- **steel**: [Steel Balls Dropping Into Cardboard Box.wav by Ted_Erski](https://freesound.org/people/Ted_Erski/sounds/535286/) · [source audio](https://cdn.freesound.org/previews/535/535286_5809673-hq.mp3) · CC0 1.0 · source SHA256 `8fe22a229ca185d88c27a00915b2838f195524dd727578b86ff6d0b47b3b8765`.

## Edit

The donut is represented by corn dough, pizza dough, and wet sourdough; the landing combines a marble on hardwood, a small cylinder striking steel, and a ball bearing falling into a cardboard box for the muted low-frequency body. The last bounce uses a ball-bearing-on-ground recording. Exact trims/speed/EQ are in `qa/recipe.json`; frame-accurate clip placement is in `cues.json`. All variations are recorded takes, trimmed, filtered, layered, and level-matched (gentle soft-knee shaping on pressure/release). No tones, music, artificial rings, UI, whooshes, or synthesized audio.

Drop the stereo WAV at Blender frame 1, 24 fps (17.000 s). The first ring has only a damped contact and tiny reseat. All four floor strikes and eight bounces are separate recorded events matched to the animation frames. No floor event in the 0% scene.

## Earshot

Final summing and timing: the official [Earshot real-sound mixer at the pinned commit](https://github.com/Leonxlnx/earshot/blob/7a7f7c5c70d4a763a1eca4b3666af7c77e313f97/skills/real-sound/scripts/mix.py), by Leon Lin; independent Earshot 1.0.0 CLAP/AST listening and source reports are in `qa/`. No external model weights or third-party software source are redistributed in the audio package.
