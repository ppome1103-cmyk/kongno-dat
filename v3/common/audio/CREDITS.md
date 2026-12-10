# 쇼케이스 음원과 재현
목소리, TTS, 밈 영상에서 추출한 음원, 발진기 비프를 사용하지 않는다. 각 악보는 프로젝트에서 새로 짜며 VSCO의 고립 음과 Kenney의 효과음을 컷에 맞춰 연주·편집한다.

| 자산 | 제작자 / 라이선스 | 증빙 |
|---|---|---|
| RPG Audio (오리지널 OGG, 50개) | Kenney Vleugels / CC0 1.0 | [제작자](https://kenney.nl/assets/rpg-audio), [배포 페이지](https://opengameart.org/content/50-rpg-sound-effects), cc0/kenney-license.txt. 원 ZIP SHA-256 3ae398ad63e293f9c450bda22d5d81c3af69c74df66fc1400f33c012c0bbc231 |
| VSCO 2 Community Edition (마림바·첼로 피치카토·바순·클라베스·셰이커·스네어) | Versilian Studios 및 참여 샘플 제작자 / CC0 1.0 | [고정 버전](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e). 원본 URL/SHA는 cc0/vsco/sources.json, 라이선스는 cc0/vsco/license.txt |

`python3 build.py plans/01.json --wav /tmp/01.wav --aac /tmp/01.m4a --audit audits/01.json`
NumPy, SciPy, FFmpeg 필요. 48kHz 스테레오 24bit 마스터와 192kbps AAC를 만들고 재인코딩한 AAC에서 EBU R128 통합 음량/트루피크를 다시 측정한다. MP4에 합칠 때는 `-map 0:v -map 1:a -c:v copy -c:a copy`로 AAC를 그대로 복사한다.

플랜의 각 note/cue는 s(초) 또는 f(30fps 프레임)를 받는다. 음악 타격은 SFX 수에 넣지 않는다. effects의 여러 겹도 큐 1개로 센다. 동일 소스의 편집 버전은 서로 다른 원음으로 집계하지 않는다. 메트릭은 audits/에 기록한다.
