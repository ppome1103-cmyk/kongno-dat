# 무료배송인데 9,000원 더 결제?
29초의 영수증 애니메이션. 동일한 가상 배송 정책에 서로 다른 두 장바구니를 대입한다. 30,000원 이상 무료, 미만은 3,000원. 기존에 사용하지 않은 HTML/SVG와 직접 작성한 GSAP 타임라인이다. 실제 통계나 특정 업체의 요금으로 가장하지 않는다. 가상 상품을 더 받으므로, 차이는 경제적 손실이 아니라 결제 시점 지출 차이다.

|조건|그냥 주문|문턱까지 상품 추가|결제액 변화|
|---|---:|---:|---:|
|A: 18,000원|18,000 + 3,000 = 21,000|18,000 + 12,000 = 30,000|+9,000|
|B: 28,100원|28,100 + 3,000 = 31,100|28,100 + 1,900 = 30,000|−1,100|

문턱 미만에서 주문한다고 가정하면 장바구니 27,000원일 때 결제액은 동률이다. 꼭 필요한 상품인지와 상품 자체의 가치는 이 계산과 별개다.

**도구**: [공식 HyperFrames 기술·스킬](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/SKILL.md), CLI 0.10.30. 공식 blank 예제의 composition data 속성, track·clip 지정 및 정지된 GSAP 타임라인의 window.__timelines 등록 방식을 적용했다. 실제 브라우저에서 프레임별로 seek하고 인코딩했다. 로그인, 원격 음성 또는 이미지 생성은 쓰지 않는다. GSAP와 한글·숫자 서브셋 글꼴을 로컬에서 로드한다.

재현: npx --package=hyperframes@0.10.30 hyperframes check 후, npx --package=hyperframes@0.10.30 hyperframes render . -o silent.mp4 --fps=30 --workers=4 --crf=19 --no-browser-gpu. 29.000초 외부 AAC를 ffmpeg로 스트림 복사해 최종 음원을 덮는다. 개별 글꼴 라이선스는 vendor/에 함께 있다.
