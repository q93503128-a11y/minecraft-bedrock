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

## v0.1.1 사용자 실기기 결과 및 종료
- 사용자 제공 모바일 화면 및 설명: 탑다운 카메라 렌더링, 조이스틱 및 공격/상호작용 스킨 적용 확인. 조작감 불편으로 탑다운 기능 폐기 요청.
- 판정: CAMERA_VISUAL_CONFIRMED / TOUCH_SKIN_VISUAL_CONFIRMED / USER_REJECTED_TOPDOWN. 이동 방향, 입력 차단 기능, 발사, 로그 오류 부재, BDS, 멀티플레이는 확인하지 않음. 전체 ENGINE_PASS 아님.
- 탑다운 실험 개발 종료. 소스/빌드 방법은 시행착오와 스킨 재사용 가능성 검토를 위해 보존. 새 실험에 팩을 자동 통합하지 않는다. 기존 월드에서 사용 중이면 제거 전 /scriptevent lab_td:mode off 실행 후 BP/RP 비활성화.
