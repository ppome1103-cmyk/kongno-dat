# 기존 자산에서 필요한 것만 꺼내기

[처음으로](../README.md) · [다음: 후반](finish.md)

## 새로 만들기 전에

1. 작업할 **복사본**에 [등록표](../templates/assets.csv)를 둔다. 종류, 동작 태그, 필요한 버전으로 찾는다. 예: `prop + hinge + opens`. 영상 한 편의 이름으로만 색인하면 소품이 숨어 버린다.
2. `asset_id`와 버전, 사용 범위, 포맷 호환성, 의존 파일을 본다. 기존 모델에서 표정만 바꿀지, 리그를 고칠지, 아예 새로 만들지 정한다. 사용할 수 없거나 출처가 불명확한 파일을 자동으로 가져오지 않는다.
3. 미리보기만 있는 경우 완성 영상에서 모델·로고·음성을 추출하지 않는다. 권한이 확인된 편집본, 직접 만든 원형, 적법한 대체재 중 하나를 고른다.

### 예전 패키지를 받았다면

우선 파일 목록과 설명을 본다. 구조가 다르면 **경로보다 역할**로 찾는다. 압축 안의 코드를 무작정 실행하지 않는다.

| 찾는 것 | 흔한 위치 | 먼저 확인할 것 |
|---|---|---|
| 수정할 장면 | `delivery/*.blend` | 카메라, 키프레임, 씬 마커, 패킹된 글꼴·소리 |
| 모델 제작법 | `src/` 또는 `adaptation/`의 배우·세트·소품 모듈 | 기존 파일을 덮어쓰는 빌드인지, 라이선스·버전이 있는지 |
| 편집 기준 | `qa/timeline.json`, `qa/edit.json`, EDL | 시작 번호가 0인지 1인지, 끝을 포함하는지 |
| 자막·발성 | `audio/cues.json`, `adaptation/cues.json`, SRT, 입 모양 배열 | 어느 파일을 실제 후반 코드가 읽는지, 초·프레임·샘플 중 어느 단위인지 |
| 소리 | `audio/stems/`, `audio/credits/` | 완성 믹스·무반주 합본·개별 트랙 중 어떤 조합인지 |
| 검증 자료 | `qa/report.json`, `qa/blend-report.json` | 이전 출력의 기록이다. 바꾼 뒤 다시 검사한다. |

**직접 편집과 재생성은 다른 경로다.** 기존 .blend를 수정했으면 그 파일에서 렌더한다. 제작 코드를 다시 돌리면 수정분이 사라질 수 있다. 재생성은 새 폴더에서 하고 사용할 결과를 명시적으로 선택한다.

## Blender에서 복사해 쓰기

연습용 `shot/props.blend`로 아래 과정을 시험할 수 있다. `tools/proof.py`에도 같은 동작이 들어 있다.

1. 새 씬을 연다. **File → Append → props.blend → Collection**에서 `PROP_Box_v1`을 선택한다. `Object`에서 판자 하나만 가져오면 뚜껑 축이나 부모가 빠지기 쉽다. 다른 파일의 변경을 계속 따라야 할 때만 별도로 Link를 검토한다.
2. Outliner에서 `LidHinge`를 찾는다. X축을 조금 음수로 돌려 긴 변을 따라 뚜껑 앞이 뜨는지 본 뒤 되돌린다. `PROP_Ball_v1`도 불러와 `BallRoot`를 옮겨 눈과 양 볼이 같이 따라오는지 본다.
3. 원본에 최상위 부모가 여럿이면 전체를 선택해 새 Empty를 부모로 지정한다. 변환은 **Keep Transform**으로 유지한다. 새 Empty만 이동·회전한다. 리그와 자식에 각각 배율을 적용하지 않는다.
4. 기존 편 전체가 하나의 씬에 섞여 있으면 **복제본에서** 필요한 루트와 자식, 제약 대상, 리그, 표정, 인스턴스·재질을 전용 컬렉션으로 묶는다. 정지 자산은 동작이 남지 않게 별도 버전으로 분리한다. 액션이 필요하면 본 이름, 기준 자세, 시작·끝 프레임과 루트 이동 여부를 함께 남긴다.
5. 새 파일명으로 저장하고 원본이 없는 깨끗한 경로에서 다시 연다. **File → External Data → Report Missing Files**와 첫·접촉·마지막 프레임 렌더로 확인한다. 리그·제약의 외부 대상, 텍스처, 글꼴, 사운드·캐시를 따로 본다. 패킹은 사용 권한이 있는 리소스만 한다.

### 반복해서 쓸 때의 최소 코드

이미 불러온 이름이 `.001`로 바뀔 수 있다. 아래처럼 실제로 반환된 컬렉션에서 대상을 찾는다. `bpy`는 Blender 내부 파이썬에서 실행한다.

```python
from pathlib import Path
import bpy

def append_collection(file, name):
    path = Path(file).resolve(strict=True)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if name not in src.collections:
            raise KeyError((name, src.collections))
        dst.collections = [name]
    col = dst.collections[0]
    if col is None or col.library is not None:
        raise RuntimeError("로컬 컬렉션을 가져오지 못함")
    bpy.context.scene.collection.children.link(col)
    return col

# col = append_collection("/path/to/props.blend", "PROP_Box_v1")
# hinge = next(o for o in col.all_objects if o.name.split(".")[0] == "LidHinge")
```

책상 위 소품의 스케일만 보고 사람 크기에 맞는다고 단정하지 않는다. 커브나 모디파이어가 있는 경우 평가된 메시의 월드 좌표로 바닥과 크기를 확인한다. 카메라·색 관리·조명이 다르면 재질도 다시 테스트한다. 예제는 Workbench의 **Object Color**를 쓴다. 다른 엔진에서는 재질에 색을 연결해야 한다.

## 등록표 작성 규칙

- 한 행은 **자산 한 버전**이다. `asset_id`를 회차 JSON에 그대로 적는다. 몸체·걷기·표정·셰이더·효과음·카메라를 덮어쓰기보다 따로 등록해 호환되는 조합을 남긴다.
- `source_alias`는 별칭, `datablock`은 내부 이름이다. 실제 위치, 원본 증빙, 원본 파일의 SHA-256은 비공개 대장에 보관한다. Blender 버전, 단위·기준점, 의존성, 바꾸면 안 되는 인터페이스와 재현 테스트가 있어야 다음 사람이 쓴다.
- `license`, `rights_evidence`, `allowed_use`, `redistribute_source`, `credit`을 따로 기록한다. **영상에 넣을 권한과 원본을 재배포할 권한은 다르다.** 미확인은 `HOLD`로 두고 게시·배포 후보에서 제외한다. 예제의 `DEMO`는 연습용 분류이며 공개 라이선스 선언이 아니다.
- 예전 엔진 코드를 가져올 때는 원본의 정확한 버전과 라이선스 원문·고지를 확인해 유지한다. 코드의 조건을 글꼴, 음성 모델, 음원, 캐릭터 에셋 전체에 덮어씌우지 않는다. 이 폴더의 도구는 외부 제작 엔진 코드를 포함하지 않는다.
