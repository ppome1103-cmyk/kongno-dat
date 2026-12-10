# 제작 방식 및 검증 범위

- `track_01`과 `track_02`: 원본 Blender 3D 장면. 동일 장면 내 움직임 또는 FFmpeg 카메라 모션을 적용.
- `track_03`: NOAA/NASA 설명과 실제 발견 기록을 참조한, 아이소메트릭 바다 + 2D 스티커 재구성. 정확한 분실물 경로를 재연한 것이 아님.
- `track_04`: 새로 생성한 이미지 12장과 별도 한국어 내레이션/모션.
- `track_05`: HTML Canvas 및 Skia 기반 퀴즈, FFmpeg 모션.
- 지정 문법 참고: [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts), [HyperFrames](https://github.com/heygen-com/hyperframes), [Remotion skills](https://github.com/remotion-dev/skills), [rea-video](https://github.com/JuneYaooo/rea-video). 실제 실행 엔진은 위 목록을 따른다. 참고 영상의 원본 컷, 음원, 채널 브랜드를 사용하지 않았다. 레퍼런스 영상의 프레임 단위 분석은 확인되지 않았다.
- 사운드는 프로젝트 코드로 직접 합성. 음성은 Typecast API에서 생성했고 키는 GitHub Actions Secret에만 있다.
- 타임스탬프는 TTS 서비스가 제공한 단어 위치를 무음 트림 및 속도 조정에 맞춰 환산했다. 수학적 변환과 표시 프레임은 확인하지만, 사람이 녹음 파형상 발음 시작점을 0.1초 단위로 독립 검증한 것은 아니다.
- 모델: 최초 기획 검토 GPT-6.2 Astra Max. 초반 트랙 제작 GPT-6 Astra. 사용자 지시 변경 이후 남은 제작 및 QA GPT-6.2 Astra High.
