# 상태 — 2026-12-04

v0.1.0 초기 패키지 복구 및 검사. 패키지 SHA256 5a175120f50b021c1d25dbe7bdae4116c48e7f6c4c9d7aa764c1a8358b15c1bd. BP 3개, RP 31개 파일이 로컬 원본과 동일. JSON 파싱, JS 구문, ZIP CRC 통과. 전체 스키마 검증 및 런타임 NOT_RUN. 초기 빌드 생성기와 JS 원본 Git blob 일치 확인.

재개: 실제 클라이언트 import → 아이템 지급 → 1/3인칭 장착 포즈 → 웅크리기 확대 및 오버레이 표시/해제 → 충전·연출·효과음 → 아이템 전환/재접속 시 복구. Content Log와 화면으로 확인. BDS/멀티플레이 미검증. 사용자 최종 승인 대기.

## v0.1.0 실기기 피드백 및 v0.1.1 수정
- 모바일 화면: 스코프/모델/버튼 표시 확인. FOV 22 오류: 허용 범위 [30,110]. 화면 좌우 밝은 띠, 총기 기울어짐, 중복 조준점, 조준 해제 실패, 과도한 반동, 충전/버튼 디자인 불만.
- v0.1.1: FOV 30, Sneak Pressed 이벤트 토글, Crosshair hide/reset, 회전·위치 후보 및 웅크리기 모델 축소, 사각 렌즈와 좌우 fill 패널, 게이지 0~5 단계, 반동 .035/.08, 새로운 버튼/충전음. 기본 UUID 보존 및 버전 상승. 전체 실기기 검증 NOT_RUN. 총 모델의 정확한 정렬과 조준 상태 동기화, CHARGE 버튼 디자인/별도 신규 입력은 아직 미해결.
- 로컬 빌드 BP 3/RP 37, JSON/JS 구문/ZIP CRC PASS, node test_logic.cjs 모의 FOV 경계/토글/충전/1회 발사/아이템 해제 PASS. 모의 테스트는 엔진 검증 아님. 패키지 SHA256 f2430d65b0970e42ed9b32d7bd1680ba7d1d158dba8191bc20f6a7cdf54b568b.

## Blockbench Web 시험 — 2026-12-04
- 클라우드 Chrome에서 Blockbench Web 5.2.4가 열렸지만 편집기 진입 전에 “Error creating WebGL context. Try to update your web browser.”가 표시됐다. 한 차례 다시 불러와도 같은 오류였다.
- 이 환경에서는 모델/애니메이션 편집, 내보내기, 화면 보정은 실행하지 못했다. 모델 파일을 변경하지 않았다.
- `revision.py`의 1인칭 포즈는 실제 클라이언트에서 보정되지 않은 후보값이며, `build.py`가 RP 모델·애니메이션을 생성한다. 따라서 Blockbench에서 수정하더라도 재현 빌드에 반영되도록 정본 생성기와 맞춰야 한다.
- 재개: WebGL을 지원하는 편집 환경에서 생성된 Bedrock 모델과 애니메이션을 불러와 1인칭/3인칭 포즈를 각각 보정하고, 실제 Bedrock 화면으로 확인한다. 엔진 검증은 계속 NOT_RUN.

## Headless MCP 환경 시험 — 2026-12-04
- upstream: https://github.com/jasonjgardner/blockbench-mcp-plugin/blob/main/headless/README.md. 별도 stdio 서버로 .bbmodel 편집/검사/Bedrock 내보내기 가능(문서 기준); 렌더러는 Node >=23.6, npm, WebGPU GPU 필요.
- Chat 코드 실행 환경(x86_64, Node 22.16.0, npm 10.9.2)에서 git ls-remote가 GitHub DNS 해석 실패. npx 실행도 exit 128; 의존성 설치 및 MCP 연결 실패. 모델 편집/내보내기/렌더링 NOT_RUN.
- 별도 Chromium 144 로컬 WebGL2 테스트: SwiftShader 초기화 중 EGL_NOT_INITIALIZED, Xvfb 추가 시 12초 제한 내 결과 없음. WebGL 성공 확인 못함. Work 브라우저와는 별도 환경이다.
- 결과: HEADLESS_INSTALL_BLOCKED. 원본/빌드/게임 코드 변경 없음. 인터넷과 호환 런타임이 있는 환경에서 독립 시험 후 실제 게임 장착 검증 필요.
