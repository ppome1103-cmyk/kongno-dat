# 쇼케이스 음원과 재현
목소리, TTS, 밈 영상에서 추출한 음원, 발진기 비프를 사용하지 않는다. 각 악보는 프로젝트에서 새로 짜며 VSCO의 고립 음과 Kenney의 효과음을 컷에 맞춰 연주·편집한다.

| 자산 | 제작자 / 라이선스 | 증빙 |
|---|---|---|
| RPG Audio (오리지널 OGG, 50개) | Kenney Vleugels / CC0 1.0 | [제작자](https://kenney.nl/assets/rpg-audio), [배포 페이지](https://opengameart.org/content/50-rpg-sound-effects), cc0/kenney-license.txt. 원 ZIP SHA-256 3ae398ad63e293f9c450bda22d5d81c3af69c74df66fc1400f33c012c0bbc231 |
| VSCO 2 Community Edition (마림바·첼로 피치카토·바순·클라베스·셰이커·스네어) | Versilian Studios 및 참여 샘플 제작자 / CC0 1.0 | [고정 버전](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e). 원본 URL/SHA는 cc0/vsco/sources.json, 라이선스는 cc0/vsco/license.txt |

`python3 build.py plans/01.json --wav /tmp/01.wav --aac /tmp/01.m4a --audit audits/01.json`
NumPy, SciPy, FFmpeg 필요. 48kHz 스테레오 24bit 마스터와 192kbps AAC(금속 타격이 밀집한 05는 320kbps)를 만들고 재인코딩한 AAC에서 EBU R128 통합 음량/트루피크를 다시 측정한다. MP4에 합칠 때는 `-map 0:v -map 1:a -c:v copy -c:a copy`로 AAC를 그대로 복사한다.

플랜의 각 note/cue는 s(초) 또는 f(30fps 프레임)를 받는다. 음악 타격은 SFX 수에 넣지 않는다. effects의 여러 겹도 큐 1개로 센다. 동일 소스의 편집 버전은 서로 다른 원음으로 집계하지 않는다. 메트릭은 audits/에 기록한다.

## 06 청음 표본의 출처와 시간
[Fenodyrie — keys jingling.wav](https://freesound.org/people/Fenodyrie/sounds/565909/) (2021-04-02, CC0 1.0). 제작자는 **오래된 열쇠 14개**를 꺼내 흔드는 소리를 Zoom H2로 녹음했다고 설명한다. [로그인 없이 제공되는 고음질 MP3 미리듣기](https://cdn.freesound.org/previews/565/565909_6371307-hq.mp3)를 원본 상태로 보관했다. 미리듣기는 손실 압축이고 제작자의 원본 WAV는 아니다.

- `cc0/keys/fenodyrie565909.mp3`: SHA-256 db6ff770b32f4230be66654f3b2e94e214e128e53a6e43df2744295ceada9d67.
- `cc0/keys/crop-2250-4650.wav`: MP3 디코딩 후 mono 48 kHz, 2.250–4.650초를 뽑은 115,200표본, PCM 24 bit. SHA-256 d7ed787d206cbdc9fe03b4489c25bf0ceef9bec5fc50106f4c52461154e7f47d.
- 4.000–6.400초는 전 구간 원속. 10.900–14.328571초는 **똑같은 구간을 0.70× 재생**(피치도 내려감). 16.300–17.300초는 이 표본의 마지막 1.4–2.4초를 단독 재생한다. 단독 재생 구간에는 BGM·UI 소리가 없다. ‘여음’ 구간에도 열쇠들이 여럿 부딪히는 소리가 들어 있다.
