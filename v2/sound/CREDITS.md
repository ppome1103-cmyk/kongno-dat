# 사운드 출처
- Kenney Vleugels, [50 RPG sound effects](https://opengameart.org/content/50-rpg-sound-effects), [제작자 페이지](https://kenney.nl/assets/rpg-audio). CC0 1.0. 원본 ZIP 내부의 license.txt도 확인했다.
- 원본 보관: cc0/kenney-rpg.zip. SHA-256: 3ae398ad63e293f9c450bda22d5d81c3af69c74df66fc1400f33c012c0bbc231. 누락 시 get_samples.py로 받을 수 있다.
- 단순 파형 비프를 합성하지 않는다. 소품 타격·옷·종이·발걸음 샘플을 재생속도·주파수·공간 잔향·위치·트랜지언트로 재구성했다. 음향은 연출이며 실제 지하철 현장 녹음은 아니다.

## B 오리지널 스코어 「접어 놓을걸」
직접 작곡한 음과 리듬을 **VSCO 2 Community Edition**의 실제 악기 녹음(첼로 피치카토·마림바·스타카토 바순·클라베스·셰이커·스네어)으로 연주했다. 기성 곡을 사용하지 않았다. Versilian Studios / Community Edition 참여자, [원본·CC0](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e). 재현용 6개 원본 WAV 및 라이선스를 `cc0/vsco/`에 포함했고 개별 파일 URL과 SHA-256은 `sources.json`에 있다.
- B 테이프 자체음은 [megashroom – Adhesive Tape Dispenser 170427_1456.wav](https://freesound.org/people/megashroom/sounds/390166/)의 CC0 현장 녹음. [배포 미리듣기](https://cdn.freesound.org/previews/390/390166_1830834-hq.ogg)를 그대로 보관한 뒤, 시작점·인장·찢김·떨림·끝을 집는 소리 7개 구간을 별도로 잘라 속도/대역/위치를 달리했다. `props_b.py:TAPE_CLIPS`에 원녹음 초 단위를 기록했다.
