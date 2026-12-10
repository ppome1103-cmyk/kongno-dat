# 한국어 숏폼 v2

이 브랜치는 완전 신작 두 편을 순차 제작한다. v1의 `main`과 기존 영상 파일은 바꾸지 않는다.

- A: 지하철 유실물실을 배경으로 한 1인칭 미스터리.
- B: A가 첫 렌더 후 두 번의 수정·재렌더링을 거쳐 최종 검수를 통과한 뒤에만 시작한다.
- Typecast의 API 키는 GitHub Actions Secret에만 있다. 단어 단위 타이밍이 딸린 음성 원본은 암호화된 단기 작업 산출물로만 전달한다. 키·복호화 키·원본 음성 WAV/MP3는 소스에 넣지 않는다.
- 배포 영상은 `outputs_v2/`, 1초마다 추출한 최종 검수 시트와 결함 수정 기록은 `v2/qa/` 및 `v2/QA_V2.md`에 둔다.

## 배포본 및 재검증
- [A MP4](../outputs_v2/track_a_last_train.mp4) · [B MP4](../outputs_v2/track_b_tape_tab.mp4) · [두 차례 수정 기록](QA_V2.md)
- GitHub 업로드본은 트랙당 연결 도구 요청 한도에 맞게 H.264 비트레이트만 조정했다. 원본 마스터의 AAC 및 편집 길이·프레임 수는 그대로다. [A 배포 확인](qa/source/a_distribution.json) · [B 배포 확인](qa/source/b_distribution.json)
- A 장면 소스는 `visual/track_a_plates.zip`을 `v2/visual/`에 풀고, 수정용 레이어 패키지 `motion/track_a_polish_assets.zip`을 `v2/`에 푼다. B의 녹음 음원은 `sound/cc0/track_b_cc0.zip`을 `v2/sound/cc0/`에 푼다. 밝기·카메라·물리 레이어 코드는 각 트랙의 제작 디렉터리에 있다.
- `v2/qa/source/`의 프레임 매니페스트와 자막 측정은 승인 마스터 감사본이다. 경로는 작업 당시 산출 위치를 보존한다. 재생성에는 새 암호화 전달 인증서와 대응되는 로컬 개인키가 필요하며 API 키와 원음은 공개하지 않는다.
