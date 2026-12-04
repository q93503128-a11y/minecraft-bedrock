# EXP-001 상태 (2026-12-04)

- 초기 소스 작성 완료. 별도 로컬 빌드에서 JSON 파싱, JS 구문, ZIP CRC/manifest 존재 검사 통과. API 실행·스키마 전체·참조 검사 미실시. PACKAGE_PASS(아카이브 수준), STATIC_PARTIAL.
- BDS/클라이언트/모바일/멀티플레이: NOT_RUN. 사용자 승인 대기.
- RP PNG는 빌드 시 자체 생성하며 저장소에는 생성 소스를 보존한다.
- 다음: 새 평지 월드 import → 카메라/이동 → 조이스틱/상호작용 및 점프 차단 → 총기별 발사/벽/몹 판정 → off 복구 → 재접속. 실패 시 Content Log와 스크린샷 확보.

## v0.1.0 사용자 실기기 검수
- 화면에서 조이스틱, 공격, 상호작용 스킨 적용 확인. 1인칭 유지.
- Content Log: starting_rot_x / starting_rot_y not present in Schema; Failed to load camera presets; Invalid camera preset. 카메라 실패 확정. 점프/웅크리기 기능, 총기 발사 미검증.

## v0.1.1 핫픽스
- 카메라 format_version 1.26.50, starting_rot 배열 [60,0]. 기존 UUID 유지, 팩/모듈/의존 버전 0.1.1, 최소 엔진 1.26.50.
- 회귀 검사: 구문 검사와 패키지 CRC 통과, 이전 패키지 내부 29개 파일 중 프리셋과 두 manifest만 변경, 나머지 26개 바이트 동일. 카메라 설정 회귀 assert 추가. 전체 엔진 스키마 검증은 아님.
- v0.1.1 클라이언트/BDS/멀티플레이 NOT_RUN. 다음: 최신 팩 활성화 후 카메라 로드, 실제 60도 추적, 이동, 점프 차단, 발사 확인.
