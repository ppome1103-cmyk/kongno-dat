# v4 환경·저장소 감사
- 대상: ppome1103-cmyk/kongno-dat. v2-new 기준 bb23c445f423282ca0a5abd7d548b2a19e3ff9de. v4 전용 경로에서 제작; main과 v2/v3 산출물 유지.
- v2 Track A 재사용 후보: 장면별 원화·손 작업 매트, 배경 복원, 깊이 두 겹 패럴랙스, 컷별 카메라와 자막 경계 래스터 검사. v2 원화·주제는 재사용하지 않는다; v4 컷에 새 그림 및 매트를 적용한다.
- 기존 `.github/workflows/render-typecast.yml`은 v2-new만 구동한다. ssfm-v31 한 줄씩 직렬 합성, native word timestamps, 429 지수 백오프 및 Retry-After, RSA 수신자 인증서를 통한 CMS AES-256 암호화와 단기 보관을 재사용한다. v4 로컬 세션에는 비밀 키가 없다. 계정의 실제 활성 보이스 및 신규 워크플로는 아직 직접 확인 중이다.
- v2 SFX는 CC0 Kenney, 검증된 프로젝트의 실제 현장 효과음 재사용 가능. 샘플 출처/라이선스를 최종 크레디트에 기록한다. BGM은 샘플 악기 또는 라이선스 확인된 음원만. 사인파 비프음은 제외.
- 렌더 호스트에 FFmpeg, libx264, rubberband/sidechaincompress/loudnorm, Noto CJK 한국어 폰트가 있고, 현재 기본 Python에선 OpenCV가 없어 의존성 격리 필요. 작품의 글자는 그림 생성이 아닌 후반 레이어에서 한글 폰트로 합성한다. 이미지 생성은 내장 GPT 이미지 도구로 캐릭터 시트를 선검수한 뒤 동일 레퍼런스 기반 장면판을 새로 만든다.
- v2 결과의 프레임 검수와 음량 검수는 재사용 가능하지만 창작 만족도를 보장하지 않는다. v3 코드 그래프/UI 주체, Blender/Three.js, 장시간 정지 줌, 날짜나 실제 개인을 연상시키는 허위 증거 화면을 채택하지 않는다.

## 접근 검증 결과
- [실행 #48585966477](https://github.com/ppome1103-cmyk/kongno-dat/actions/runs/48585966477): 기존 저장소 Secret으로 ssfm-v31 사용 가능 목록 조회 성공(언어 전체 642개). 혜진·도윤·정숙·병훈은 대화 및 쇼츠 관련 태그, 은경은 대화 태그, 옥지·억울이는 캐릭터 태그에 해당한다. 각 배우의 현재 감정 지원은 목록에서 확인했다. 공개 사용량·인기도 순위는 확인하지 못했으므로 용도 태그와 실제 대사 샘플을 근거로 선택한다.
- [Typecast 타임스탬프 스트리밍 문서](https://typecast.ai/docs/ko/api-reference/text-to-speech/streaming-with-timestamps): `output.audio_tempo`, `output.audio_pitch`, 보이스별 감정 프리셋 및 강도, 네이티브 단어 시각 사용. v2의 `tempo` 필드가 현재 공식 `audio_tempo`와 다르므로 v4에선 교체한다.
