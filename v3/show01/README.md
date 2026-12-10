# 01. 판매자가 왜 나만 따라오지?
가상의 중고장터 모퉁이장터. 거래 상대는 제자리에 있고, 사용자에게 보인 움직이는 점은 본인의 위치였다는 지도 앱 오독을 그린다. 실존 플랫폼 로고, 실제 주소·화면 캡처 및 외부 사진을 쓰지 않았다.

**도구**: Remotion 4.0.549 / React 19.3.1 / Chromium / FFmpeg. 28초, 840프레임. 이미지 반복이 아니라 지도·건물·카메라 아이콘·채팅 말풍선과 경로를 React 및 SVG로 그린다. 네트워크 연결·상대 위치 추적 기능은 없다.

**적용 스킬**: [haidrrrry/claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill/blob/main/remotion-motion-graphics/SKILL.md). 제작 전 공식 SKILL.md와 예시 규칙을 확인했다. 색과 곡선은 theme.ts로 모으고, 주 메시지는 등장할 때 이동·크기·투명도를 함께 바꾼다. 프레임/fps로 시간을 계산하며, 지도 카메라와 시선 이동을 부드러운 곡선으로 연결한다. 렌더본을 직접 검수한 뒤 수정한다. 스킬의 기본 템플릿이나 외부 그림을 복사하지 않았다.

**재현**: Node 24+, npm ci, 시스템 한국어 글꼴(Noto Sans CJK KR) 준비. CHROME_BIN=/path/to/chrome ./render.sh /tmp/show01-silent.mp4. 오디오는 v3/audio 문서 참조. 완성본은 H.264 영상과 렌더 길이 28.00초 AAC를 스트림 복사 mux한다. TTS 미사용.

**실제 이번 렌더 경로**: 서버형 CLI가 이 환경에서 네트워크 인터페이스를 열거하지 못했다. 같은 React 컴포지션을 공식 @remotion/player에 탑재하고, HTTP 서버 없이 로컬 HTML에서 프레임별 seekTo → Chromium 캡처 → FFmpeg로 인코딩했다. 브라우저·React·Remotion이 직접 그린 840프레임이다. 검수 진입 전의 초기 28초와 폴리싱 후 28초를 각각 렌더했다. 이 경로 재현: npm ci 뒤 CHROME_BIN=/path/to/chromium ./render-airgapped.sh /tmp/show01-silent.mp4.
