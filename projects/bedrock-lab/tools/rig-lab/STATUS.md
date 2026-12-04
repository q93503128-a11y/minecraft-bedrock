# 2026-12-04

- SOURCE_ONLY + STATIC_PARTIAL + PACKAGE_PASS. BP 31 / RP 33, 27 아이템·attachable ID 및 애니메이션 참조 일치, JSON 파싱/ZIP CRC 통과.
- 동일 환경 재빌드 SHA256 1e3c0536993f6092b0dd148e8396ed69ca2b330e8b3380dfbc4b15585832f68f 일치.
- CPU 단순 이동(-24/0/+24) 및 X 90도 회전 행렬 확인. 27장 로컬 좌표계 프리뷰를 3개 시트로 생성. 이미지 내용 확인. Git blob SHA build.py e6300f91aa941b70a913e14c49b82a438f8bfbb4, render.py c5fb6da8b3830db57613c0959a3ea7f44f5459db (로컬 일치).
- 실제 클라이언트, BDS, 멀티플레이, 플레이어 손 좌표계 캘리브레이션: NOT_RUN. 전체 스키마 검증은 미실시.
- 다음: 사용자 offset 01/02/03 캡처를 기준으로 최적 오프셋을 찾고, 회전/크기, 실제 화면 기반 투영 보정 진행. 이후 ORACLE 모델과 1·3인칭 상태 분리 개선 검토. ORACLE 코드 미변경. 실시간 슬라이더, 실제 게임 카메라 렌더러, GitHub Actions 연동은 아직 미구현.

## v0.1.1 — 모바일 피드백
- v0.1.0 사용자 화면에서 색상 축 모델 렌더링 확인. 캡처에서 +X 좌하, +Y 하, +Z 우하로 투영. 아이템 ID/포즈 미확인이라 절대 변환은 확정하지 않음.
- 로그: controller.render.item_default가 요구하는 texture.enchanted/material.enchanted 참조 누락. 27개 모두 기본 바닐라 glint 별칭 추가. 실제 오류 소멸은 미검증.
- 사용자 요청: 수동 27개 비교 방식은 과도한 부담. 기본 /function rig/quick (offset_01 하나)로 축소; 기존 27종은 선택 진단으로 유지. 향후 실제 포즈 편집기/자동 역투영은 미구현.
- v0.1.1 로컬 BP 32/RP 33, JSON/ZIP CRC, 27개 enchanted 참조, quick 명령 및 버전 검사 통과. SHA256 e5c208dfc63eb1a3a13a777563073c6c5ad49b3fef04e78081564bfe031312ba. 수정본 CLIENT_NOT_RUN. ORACLE 미변경.
