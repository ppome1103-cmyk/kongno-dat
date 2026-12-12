# 마을 숏폼 제작실

**다음 편을 만드는 사람과 AI가 같이 쓰는 작업대.** 주인공이 뭘 했고, 그 때문에 뭐가 달라졌는지 무음으로도 보이게 만든다. 러닝타임은 그 변화와 마지막 반응이 읽히는 지점에서 결정한다.

| 지금 하려는 일 | 여기서 시작 |
|---|---|
| 다른 AI에게 다음 편 맡기기 | [복사용 작업 지시문](HANDOFF.md) · [한 편의 작업 기록](templates/episode.md) |
| 아이디어를 장면으로 바꾸기 | [이야기·컷·카메라·연기](guide/directing.md) · [장면별 실패와 수정법](guide/lessons.md) |
| 예전 캐릭터나 소품을 다시 쓰기 | [에셋 찾기와 Blender Append](guide/assets.md) · [등록표](templates/assets.csv) |
| 대사·반주·한글 자막 편집 | [프레임 규약, 오디오, 출력, 검수](guide/finish.md) · [타임라인 예시](templates/episode.json) |
| 작업이 끊겼거나 한 편을 마침 | [복구와 회차 마감](guide/archive.md) · [인계 기록](templates/checkpoint.md) |

이 폴더만 있으면 아래 예제를 만들 수 있다. 기존 회차 영상, 미공개 대본, 원음, 외부 모델이나 계정은 필요 없다. 예전 완성본 자체를 고치려면 별도로 사용 권한이 있는 편집본을 준비한다. 공개 저장소의 다른 폴더나 다른 브랜치는 이 매뉴얼의 필수 부품이 아니다.

## 1. 필요한 폴더만 받기

이미 이 폴더 안이라면 건너뛴다. 아래는 새 사본 기준이다.

```bash
git clone --branch town-shorts-playbook --single-branch --depth 1 --filter=blob:none --sparse \
  https://github.com/ppome1103-cmyk/kongno-dat.git playbook-checkout
cd playbook-checkout
git sparse-checkout set town-shorts
cd town-shorts
```

## 2. 일단 72프레임 돌려 보기

Linux/Bash 기준. **Python 3.11 이상**이면 큐 정리와 단위 테스트가 된다. 3D 예제까지 돌리려면 Blender 4.3.2, FFmpeg·ffprobe(libx264, AAC, libass, loudnorm), Fontconfig, Noto Sans CJK KR Bold가 필요하다. Workbench를 지원하는 그래픽 환경이어야 한다. 테스트 환경은 [검증 기록](TESTED.md) 참조.

```bash
python3 tools/test_timeline.py
RUN="$(mktemp -d)"
echo "$RUN"
python3 tools/timeline.py templates/episode.json "$RUN/timing"
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 8 \
  -P tools/proof.py -- "$RUN/shot"
python3 tools/export.py templates/episode.json "$RUN/shot/frames" \
  "$RUN/shot/dry.wav" "$RUN/shot/music.wav" "$RUN/out"
```

- `shot/props.blend`에 상자와 공을 따로 저장한 뒤 빈 씬에 **Append**한다. `shot/edit.blend`는 카메라·동작을 고치는 파일, `shot/frames/`는 무자막 RGB 원화다.
- `shot/dry.wav`는 노크·착지음, `shot/music.wav`는 예제용으로 직접 합성한 짧은 반주다. 내레이션은 없다. `out/clean.mp4`와 `out/master.mp4`는 **둘 다 음악 포함**이며 후자에만 한글 자막이 있다.
- `out/`의 `plan.json`, `cuts.csv`, `captions.srt`, `captions.ass`, `mix.wav`, `qc.json`으로 편집과 검수를 이어간다. 기본 360×640. 풀 HD는 **새** `RUN`을 만들고 Blender 명령의 `"$RUN/shot"` 뒤에 `--full`을 붙인다. 파일 덮어쓰기를 막기 위해 출력 폴더는 실행 전에 없어야 한다.
- 확인할 것: 두 번 들썩일 때 정체가 안 보이나? 열릴 때만 공이 보이나? 두 번째 자막이 얼굴을 가리거나 먼저 답을 말하지 않나? 음악과 노크가 각각 들리나?

## 3. 내 작품으로 교체하기

`tools/proof.py`는 이 동작만 그리는 **연습용 세트**다. JSON 대사를 바꿔도 새 애니메이션이나 목소리가 자동으로 생기지 않는다. 새 편은 비공개 작업 폴더에 `templates/episode.json`을 복사해 컷을 설계하고, 별도의 3D 씬·대사·폴리·반주를 그 시간표에 맞춘다. 다른 렌더러라도 RGB PNG와 두 개의 정렬된 오디오 파일이 있으면 같은 `export.py`를 쓸 수 있다.

이미 편집본이 있다면 `python3 tools/timeline.py 경로/cues.json "$RUN/import"`로 구형 자막부터 옮긴다. 변환 결과는 자막뿐이다. 예전 장면과 권리는 [따로 확인한다](guide/assets.md).

**한 편을 끝낼 때는** 비공개 원본·권리 증빙과 복구 기록을 먼저 저장하고, 다시 쓸 수 있는 방법만 공개용으로 정리한다. 이 저장소가 공개되어 있다는 사실만으로 코드·영상·음원 등의 재배포 허락이 생기지 않는다.
