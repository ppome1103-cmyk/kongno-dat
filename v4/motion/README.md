# 두 편의 작화·음성 합성
45–58초, 1080 × 1920, 30fps, H.264/yuv420p와 AAC 224 kbps. 캐릭터·소품은 제공된 GPT 작화 그대로이며, 3D·스톡 UI·음성 대체를 하지 않는다. 배경 윤곽은 외부 화소로 작은 가림 영역을 복원한다. 매트가 있으면 전경이 배경과 다른 속도로 움직인다. 별도 매트가 없는 인서트 등은 실제로 움직이지 않는 독립 사물이라고 주장하지 않는다. 기획한 표정·사물의 변화는 대부분 새 원화로 전환하고 포즈 안의 반응은 미세한 고개·무게 이동만 준다. 2.5D 편집이며 프레임마다 새로 그리는 작화나 입술 동기화는 아니다.

## 입력
- 프로젝트 파일 기준 상대 경로. duration은 최종 소리 및 화면 길이. track 1 또는 2. palette는 화자 ID → 색. lines는 후반 무음 트리밍·타이밍 조정을 반영한 Typecast의 {id,speaker,text,start,end,words:[{text,start,end}]}. 단어 시간은 영상 기준 절대초. audio는 같은 마스터 WAV.
- shots 배열은 {id,start,plate,move,focus:[x,y],mask?,subject_poly?,evidence?,acting?,crop?,anchor?}. 정규화된 좌표. mask는 원본과 동일 크기 또는 표준 세로 비율. subject_poly는 최종 크롭 좌표상 흰 영역에 해당하는 실제 실루엣 꼭지점이며, GrabCut이 종이 위 잉크 경계를 잡는다.
- 한국어 증거 표시는 생성 그림에 들어 있지 않아야 한다. evidence: {quad:[[TLx,TLy],[TRx,TRy],[BRx,BRy],[BLx,BLy]],text:["정확한 글자"],color:"#19201C"}가 빈 소품에 합성된다. 같은 카메라와 함께 움직이고 약속한 장면에만 나타난다.
- 화자별 색과 굵은 글자에 해당 어절만 선택 강조: T1 검은 윤곽선의 레터링에 작은 화자 이름표 / T2 인쇄된 종이의 불균형한 검은 판. 69px, 긴 자막에만 크기를 줄인다. 모든 알파 화소를 x=68..920, y=220..1500 안으로 감독한다. 소리와 마찬가지로 1fps 샘플이나 추정 글자수 타이밍을 쓰지 않는다.

## 제작·검증
    OPENBLAS_NUM_THREADS=1 python v4/motion/unit_smoke.py
    OPENBLAS_NUM_THREADS=1 python v4/motion/render_v4.py --manifest v4/motion/track1_conform.json --work /tmp/v4r1 --out outputs_v4/v4_track1_dialogue_twist.mp4
    OPENBLAS_NUM_THREADS=1 python v4/motion/render_v4.py --manifest v4/motion/track2_conform.json --work /tmp/v4r2 --out outputs_v4/v4_track2_character_toon.mp4

FFmpeg와 libx264, Noto Sans CJK KR, Python 3.12, opencv-python-headless, Pillow, numpy가 필요하다. 작업 캐시는 입력·코드·자막·색이 같을 때만 재사용한다. render_metrics.json에 컷별 프레임, 타이밍, 그림별 레이어 종류·복원 폭·화소 위치·자막 경계·인코딩 결과가 남는다. qa_plates.py는 강제 안전영역·레이어 윤곽을 표시하는 내부 점검표이며 납품용 실제 영상 그리드와 다르다. 무음 임시 파일을 최종본으로 쓸 수 없도록 경로 가드를 둔다.

작화 보정은 `art_profile_1.json`, `art_profile_2.json`에 프레임 기준 좌표로 남긴다. 인물이나 소품이 실제 있는 위치에서만 작은 눈깜빡임·하중 이동·손목 반응을 준다. `ink_events.py`는 눈/팔/꽃 가닥 주변의 타원 영역 안에서만 기존 잉크선을 변형하며 바깥 화소는 건드리지 않는다. 특정 단어를 등록한 동작은 `conform.py`가 해당 Typecast 단어 시작 시각에 붙인다. 관계가 바뀌는 순간엔 반대편 배우, 손, 리본 등을 새 구도로 보여준다. 기계 측정은 시각 검수를 대신할 수 없다.

### 확정 장면
- 1편: 28컷. 폰의 한국어 문장은 원화에 인쇄된 것이 아니라 블랭크 화면에 한 차례 합성한 허구의 메시지다. 실제로 반지를 꺼냈다는 재연이나 당사자 동의가 있었다는 암시는 없다.
- 2편: `visual/track2/backup/B01.png…B12.png` 열두 장이 실제 사용한 승인 원화다. 단일 컷 대안 세트와 혼동하지 말 것. 27컷 모두 동일 인물의 종이 인쇄 작화를 사용한다. `T2S03`의 두 동공, `T2S13`의 거울 위 한 올, `T2S25`의 산호색 손거울은 원화의 해당 잉크/실루엣을 그대로 분리해 별도 레이어로 움직였다. 클리핑이 박혀 있던 위치를 복원했다. 손가락이 앞머리를 가리키는 포즈는 49.10초부터 처음 등장한다.
- 최종 PNG/JPEG 또는 JSON의 바이트가 달라지면 원화가 같은 주제라도 `subject_poly` 및 소품 추출 영역을 반드시 다시 잡아야 한다. 승인한 final 영상은 `outputs_v4`의 두 MP4다. 메타데이터의 GIF/스틸 단위 추정이 아니라 실제 디코딩된 30fps PTS와 화자 원음을 함께 검수했다.
