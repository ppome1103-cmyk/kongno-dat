# kongno-dat — 한국어 숏폼 5편

완성 영상은 `outputs/`에 있다. 외부 SNS에는 게시하지 않았다.

- [제목·영상별 소개 문구·해시태그](REELS_LAUNCH.md)
- [완성본 검수](QA_REPORT.md)
- [제작 방식과 검증 범위](PRODUCTION_NOTES.md)
- `MASTER_PLAN.json`: 말하는 대본, 표시 자막, 컷 순서
- `tracks/`: 원본 장면 코드와 타임스탬프
- `shared/`: 원본 배경음·효과음, 합성 및 음량 마스터링 코드

FFmpeg, FFprobe, Python, Noto Sans CJK KR가 필요하다. 장면 생성은 각 트랙 폴더의 코드를 사용한다. 최종본은 GitHub Actions Secret을 사용해 생성한 Typecast 음원으로 만들었다. `shared/tts.py`는 Edge 대체 음성도 지원하며, Edge로 다시 만들면 최종본과 음성·길이가 달라질 수 있다. 장면과 음성을 준비한 뒤 `python shared/assemble.py tracks/track_01`로 합성한다.
