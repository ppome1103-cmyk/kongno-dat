# 숫자는 맞았다
신문 지면을 넘겨보듯 원인을 좁혀 가는 30초 코드 다큐. 배경을 조금씩 움직이는 이미지 슬라이드가 아니다. 기사 표제·지도 핀·두 종이의 단위·밑줄·탐사선·경로 선·무전 두절 표식·조사서 카드의 모션이 각자 별도 SVG 경계/GSAP 시간축을 가진다. 원본 사진, 타사 뉴스 영상, 뉴스 로고, AI 이미지, TTS를 사용하지 않았다.

**팩트 체크**
- [JPL 임무 기록](https://www.jpl.nasa.gov/missions/mars-climate-orbiter/): 1999-09-23 접근 중 통신이 끊겼으며 복구되지 않았다.
- [NASA 사고조사위원회 Phase I](https://discovery.larc.nasa.gov/PDF_FILES/MCO_report_2.pdf#page=13), 인쇄 쪽수 13·16: 작은 힘 데이터 파일의 충격량이 파운드힘·초 단위였는데, 항법 소프트웨어는 뉴턴·초로 간주했다. 속도 변화에 대한 효과가 약 4.45분의 1로 작게 반영됐다. 화면의 1 lbf·s 및 1 N·s는 변환 비교 예시이지 전송된 실제 측정값을 재현한 것이 아니다. 최종 경로는 사후 추정이며 렌더의 두 곡선과 지도는 도식이다. 실제 추락 또는 최종 위치는 단정하지 않는다. 보고서 인쇄 p.9는 덴버 소재 Lockheed Martin의 제작·운영 역할을 설명한다.

**기술 및 재현**: [HyperFrames 공식 스킬](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/SKILL.md)·CLI 0.10.30 및 로컬 GSAP. 같은 코드에서 30fps 네이티브 900프레임 렌더. npx --package=hyperframes@0.10.30 hyperframes check 후 hyperframes render . -o native.mp4 --fps=30 --workers=4 --crf=19 --no-browser-gpu. 검수한 마스터 AAC를 원본 패킷 그대로 ffmpeg mux. 폰트는 Noto Serif/Sans CJK KR 및 DejaVu Sans Mono의 사용 글자만 포함하고 라이선스를 함께 두었다. GSAP 표준 라이선스 고지는 vendor/gsap.min.js 머리말에 있다.
