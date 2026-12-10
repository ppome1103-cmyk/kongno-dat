# v4 최종 마스터 검수

원화, 코드, 콘티가 멀쩡해 보여도 영상은 아직 통과한 게 아니다. 같은 기준으로 두 파일의 실제 MP4와 한국어 오디오를 검수한다.

1. 각 MP4에서 2초 간격 contact sheet를 만든다. 0–3초/38초 이후의 두 사람 시선, 의상·헤어 및 물건 상태, 자막 부호와 위치, 증거 인서트 및 소품·손가락, 손짓과 대사 시점은 별도의 원본 해상도 정지 화면/짧은 영상으로 본다. 무음으로도 주체·반전·코미디가 드러나는지 확인한다.
2. 최종 MP4의 영상 스트림 전 프레임 디코드. 180×320 축소 검정 가장자리와 0.5초 간격 장면 변화를 이용해 레터박스/긴 정지 의심 구간을 추린다. 변화량이 있더라도 단순한 확대 효과가 표정 연기가 되지는 않는다. 3초 이상 정적인 구간이 없는지는 시각 비교와 결합한다.
3. 렌더 메트릭의 원화/매트·프레임 범위와 자막 도형을 확인한다. 1080×1920 30fps H.264 + AAC, 45–58초와 평균 컷 길이 1.2–2.6초. 보수적인 자막 기준 x1≥0, x2≤920, y1≥220, y2≤1500과 실제 핵심 소품/얼굴의 기기 UI 겹침을 따로 본다. 메타데이터만으로 글자의 깨짐·오탈자나 실제 자막 읽기 속도가 검증됐다고 하지 않는다.
4. 완성 AAC를 디코드해 loudnorm의 INPUT 기준 LUFS/true peak/LRA와 -48 dB RMS 아래 구간을 검사한다. 대사 스템 10 ms RMS를 별도 확인하고, 실제 음절 중간의 자연 정적을 의도적 대화 턴 정적과 혼동하지 않는다. 각 턴 0.08–0.20초, 특정 반전 0.35–0.50초와 실제 편집 후 템포를 확인한다. 무음 삭제나 단어 타임스탬프만으로 한국어 감정 연기에 '합격'을 주지 않는다.
5. 각 주요 대사를 충분히 포함하는 구간을 실제 최종 믹스로 다시 듣거나 오디오 전용 한국어 로컬 전사로 교차확인한다. 스템-완성 AAC 간 중심주파수/상관 기반 오프셋은 음악 위 대사가 들릴 수 있는지의 보조 증거. 전사 오차는 곧 발음 오류가 아니다. 소스를 공개 외부 전사 서비스로 보내지 않는다. 귀로 확인하지 못한 항목은 그대로 적는다.
6. Foley 큐·원음 종류·다층 수를 따로 집계하고 라이선스 및 출처 확인. 토크 중 BGM(-9dB 목표)과 효과음 덕킹, 각 컷 싱크를 확인한다.
7. 강점은 한눈에 재현 가능한 장면을 명시하고, 결함/보완점은 편별 최소 두 곳의 실제 컷/타임코드로 기록한다. 100만 조회수 또는 실제 완주율을 사후 증거 없이 주장하지 않는다. 기술 거절과 제작자의 주관적 취향은 구분한다.

재실행:

```sh
python v4/qa/contact_sheet.py outputs_v4/v4_track1_dialogue_twist.mp4 v4/qa/grid_track1.png
python v4/qa/inspect_master.py outputs_v4/v4_track1_dialogue_twist.mp4 v4/qa/measure_track1.json \
  --render /path/to/current/render_metrics.json --timeline v4/audio/t1/timeline.json \
  --dialogue v4/audio/t1/dialogue.wav --mix v4/audio/t1/mix_report.json --wave-image v4/qa/wave_track1.png
```

### 실제 사용 원음 권리 교차 확인 (2026-12-11)
프리사운드 원본 페이지의 ‘Creative Commons 0’ 표시를 직접 대조했다: [홀 관객 소리](https://freesound.org/people/klankbeeld/sounds/171462/), [헤어드라이어](https://freesound.org/people/Breviceps/sounds/457028/), [헤어 가위](https://freesound.org/people/Breviceps/sounds/445965/), [이발기](https://freesound.org/people/StarTowerStudio/sounds/424986/), [셀로판](https://freesound.org/people/G.M_Isaac/sounds/860166/). [Kenney RPG Audio](https://kenney.nl/assets/rpg-audio)는 CC0, [VSCO-2-CE 소스](https://github.com/sgossner/VSCO-2-CE)는 CC0-1.0로 표시된다. 이는 녹음 샘플의 출처 검수이며 합성 음성의 별도 계정별 상업 이용권이나 타인의 브랜드 권리까지 포함하는 결론은 아니다.
