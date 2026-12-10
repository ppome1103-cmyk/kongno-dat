# v4 음향 · 재현 메모

* 희수(소연), 은경(진아), 다은(모서리) 모두 Typecast SSFM v3.1 API 카탈로그에서 직접 확인한 한국어 성인 여성 음성이다. 3건 청음용 샘플은 Actions 안에서 시연했다. 인기 순위를 추정하지 않는다.
* `make_jobs.py`는 연출본의 37개 대사·감정·음정·속도·문장 간 표시 휴지를 그대로 읽는다. `synthesize.py`는 원문과 단어 시간이 함께 오는 endpoint를 사용한다. 1개씩 순차 호출하고 429/일시적 서버 장애에서만 재시도한다.
* GitHub에는 API 키, 복호화 개인키 또는 원음 파일을 올리지 않는다. 이 저장소의 공개 인증서는 암호화에만 쓴다. 임시 실행 artifact는 AES-256-CBC CMS 봉투로 암호화하며 보관은 1일로 제한했다. 새 제작이면 새 개인키를 안전한 로컬 공간에서 만들고 짝이 맞는 공개 인증서만 교체해야 한다. 재현 시 Actions에 새 매니페스트를 반영하면 **유료 TTS 호출이 발생할 수 있다**.
* TTS 보호 환경에서 받은 각 행별 음원/단어 JSON을 별도 공간에 복호화한 뒤, `python prepare_dialogue.py jobs.json /private/takes t1 t1` (t2 동일)로 편집한다. 발화 경계와 과긴 내부 휴지를 정리하고 해당 구간을 native word timeline에도 동일하게 반영한다. 편집 과정의 공통 템포 보정은 timeline 개별 행 값에 남는다. 최종 자막은 이 절대 초 단위를 참조한다.
* `python spot.py`로 29/27개 소품 효과 계획을 재생성; `python mix.py 1 t1 sfx_t1.json`, `python mix.py 2 t2 sfx_t2.json`로 48 kHz 스테레오 마스터와 loudnorm 측정 JSON을 생성한다. 최종 단어·행 끝을 소리에 고정하며 BGM은 발화 활동 기반 최대 9dB 덕킹, T1 유일 반전 휴지에는 배경도 차단한다. 대사 없는 독립 점검 파일은 공개물에 포함하지 않는다.

## 녹음 소스 / 권리
* [Kenney RPG Audio](https://kenney.nl/assets/rpg-audio), CC0 1.0 (합성 전 실제 녹음 샘플을 컷/레이어/필터로 재구성). [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), CC0 1.0: 피치카토 첼로·마림바·바순·타악 샘플. 악보·템포·구성은 v4 오리지널. `v2/sound/cc0/` 안의 기존 zip을 재사용하고 별도 복제하지 않는다. 다른 위치라면 `V2_CC0` 환경변수로 디렉토리를 지정한다.
* 실제 녹음: [Breviceps / 미용 가위](https://freesound.org/people/Breviceps/sounds/445965/), [StarTowerStudio / 이발기](https://freesound.org/people/StarTowerStudio/sounds/424986/), [G.M_Isaac / 셀로판](https://freesound.org/people/G.M_Isaac/sounds/860166/). 모두 CC0 1.0. 이름, 원출처·미리듣기 주소·원본 파일 SHA-256은 `cc0/sources.json`.
* 음성 문서: [Typecast timestamp 스트리밍](https://typecast.ai/docs/api-reference/text-to-speech/streaming-with-timestamps). 기존 무료 효과음의 라이선스와 Typecast 음성의 이용조건은 별개다.
* 장소 원음: [klankbeeld / 큰 홀의 대기 관객](https://freesound.org/people/klankbeeld/sounds/171462/), [Breviceps / 실제 드라이어](https://freesound.org/people/Breviceps/sounds/457028/), CC0. 각각 12초만 발췌, 원근에 맞춰 압축·필터·덕킹 처리했으며 대사로 쓰지 않았다.

### R1: 딱 한 줄만 재합성
`production_receipt.json`은 R0 원본 영수증이며 수정하지 않았다. `production_receipt_r1.json`이 T1 최종 믹스의 영수증이다. `r1_pickup_job.json`에는 t1_14 한 줄만 들어간다. R0의 36개 기존 원음을 그대로 두고 새 1개와 결합한 전체 대사 매니페스트는 `jobs_complete_r1.json`이다. R1 음향 재현에는 이 매니페스트를 쓴다. 수정 전후 같은 은경 프리셋·피치·속도, 별도 전체 배속 없음. T2 최종 마스터의 SHA-256은 R0와 동일하다.
