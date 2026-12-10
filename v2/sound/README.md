# v2 사운드
- 입력: `lines_a.json`의 대본·성우·문장별 Typecast tempo·시작/끝. `sfx_cues.json`의 오브젝트별 음향 큐를 믹스 **이전**에 설계한다.
- Typecast: 기존 워크플로 진입점에서 `typecast_serial.py`를 호출한다. 작업자 1명(동시 요청 없음), 429에서 Retry-After와 지수 백오프를 함께 사용한다. 원본은 모델의 직접 단어 타임스탬프다.
- 공개 브랜치에 원음/자격증명을 커밋하지 않는다. Actions 산출물은 수신자의 RSA 공개 인증서에 CMS AES-256으로 봉인되며 1일 만료된다. 인증서는 공개물이고 개인 키는 포함하지 않는다. **새 실행자는 자신의 임시 공개 인증서로 교체해야 한다.** 예: `openssl req -newkey rsa:3072 -nodes -x509 -days 2 -subj /CN=local-studio -keyout /tmp/recipient.key -out v2/sound/transfer_public.crt`. 개인 키는 0600 권한으로 로컬에 보관한다.
- 다운로드한 ZIP을 직접 이 프로젝트 폴더에 저장하지 않는다. `python v2/sound/transfer.py /tmp/artifact.zip /tmp/recipient.key /tmp/track_a_voice`; `python v2/sound/align.py a /tmp/track_a_voice`; `python v2/sound/mix.py a`.
- `work_a/dialogue.wav`는 전체 길이의 대사 스템, `work_a/master.wav`는 최종 스테레오 믹스(48 kHz, 24 bit). `words_a.json`은 단어별 absolute timeline과 문장별 구현 속도. `master_a.json`에는 실제 큐별 샘플·처리·초 단위 오프셋, 음량 및 피크와 스템 체크섬을 기록한다.
- 에셋 출처/라이선스: CREDITS.md. 의존성: OpenSSL, FFmpeg (rubberband·loudnorm), NumPy, SciPy.
- A 초안 이후 추가 시간 압축률은 최대 1.917→1.744배로 내려갔다. `timing_a.json`만 바꾸면 동일 Typecast 원음으로 재배치 가능하며 API를 다시 부르지 않는다. 전체 40.20~40.60초만 의도적으로 무음. `python v2/sound/verify_audio.py a`는 실 WAV를 다시 읽어 검사한다.
- 독립 기계 청취 점검: `asr_a_compare.json`은 동일 한국어 Whisper-base를 각 완성 믹스에 돌린 전사와 오류를 보관한다. R0→R1 문자 오차 26→21/336자. 전사기는 초반 ‘첫 야간 근무’와 ‘창구 틈’을 틀리게 읽었다. 사람 청취를 대체하지 않으며, 독립 ASR와 원본 단어 경계의 0.25초 초과 차이도 일부 남았다.
