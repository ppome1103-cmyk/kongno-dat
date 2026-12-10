# 한국어 숏폼 v4

- 최종본은 `../outputs_v4/`의 H.264/AAC MP4 두 편. GitHub에 보관한 영상은 채팅 전송용 원본과 동일한 SHA-256 마스터다.
- [감사](AUDIT.md) · [기획과 대사](BLUEPRINT.md) · [실측·독립 검수·v5 판단](V4_REPORT.md).
- `visual/APPROVED_IMAGE_SOURCES.zip`은 재편집용으로 크기를 줄인 27장 원화(720×1280 JPEG)다. `python v4/visual/rebuild_plates.py`로 컷 입력 위치에 풀 수 있다. 이 자료로 재렌더한 파일과 승인 마스터의 픽셀 해시가 같아지는 것을 보장하지 않는다.
- [모션](motion/README.md) 및 [Typecast와 소리](audio/README.md) 참고. 기존 비밀 값 사용 권한은 GitHub Actions에만 둔다. 원본 합성 테이크, WAV 스템 및 개인 키는 추적하지 않는다. 새 음성 재생성은 수신 인증서와 권한이 따로 필요하다.
- 인서트의 메시지·인물은 모두 창작으로 실제 서비스 화면 캡처가 아니다. 영상 및 음원 파일은 쇼츠·릴스에 게시하지 않았다.
