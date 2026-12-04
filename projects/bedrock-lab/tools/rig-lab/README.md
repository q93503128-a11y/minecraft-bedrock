# Rig Lab v0.1.1 — 장착물 보정 도구

Bedrock 26.63 대상 (manifest 최소 1.26.50). 독립 BP/RP. 스크립트, 카메라/입력 변경, 전투, 외부 에셋 없음. 새 크리에이티브 테스트 월드에서 두 팩을 활성화하고 다른 장착물 실험 팩은 비활성화한다.

- 기본 검수: `/function rig/quick`으로 기준 아이템 하나(offset_01)만 지급하고 1인칭 스크린샷 한 장을 수집한다. 기존 캡처의 아이템 ID를 알 수 있다면 재촬영하지 않는다. 투영 방향 추정과 실제 장착 좌표의 확정은 구분한다. 아래 27개 후보는 추가 진단용으로만 유지한다.
- /function rig/offset: 테스트 아이템 9개 지급 (기존 인벤토리 삭제 없음). 우선 offset_01, 02, 03 (0/-24/+24)부터 비교한다.
- 흰색: 피벗, 빨강 +X, 초록 +Y, 파랑 +Z. 동일 FOV 및 시점에서 1인칭/3인칭 캡처를 기록한다.
- /function rig/rotate 및 /function rig/scale: 각 9개. 두 그룹의 Y=-24는 가설이다. 실제 offset 결과가 다르면 생성기의 후보를 수정한다. 각 아이템은 /give @s riglab:offset_01 형태로 지급 가능하다.
- 1인칭과 3인칭은 진단 비교를 위해 동일 포즈를 적용한다. 최종 장착 자세가 아니다.

## 재현
python build.py (표준 라이브러리만 사용). python -m pip install numpy Pillow 후 python render.py --group offset --output offset-preview.png (rotate/scale 동일).
CPU 렌더러는 정적 큐브/본 계층/피벗과 숫자 변환을 지원한다. 직교 투영, 면별 UV 중앙 색 샘플, 삼각형 깊이 버퍼 사용. 실제 게임 손 바인딩/카메라/Molang/시간 보간/완전한 UV 매핑 미구현. ZYX 변환은 미검증 미리보기 규약. 실제 게임 화면으로 간주하지 않는다. 원본은 build.py/render.py이며 생성 파일은 필요 시 재생성한다.

## 참고
- https://learn.microsoft.com/en-us/minecraft/creator/documents/attachables?view=minecraft-bedrock-stable
- https://wiki.bedrock.dev/items/attachables
- https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/animations/crossbow.animation.json
- https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/animations/bow.animation.json

바닐라 활/석궁의 1·3인칭 변환 분리와 Wiki의 binding Y 오프셋 설명을 참고했다. 모델/텍스처/코드 복사 없음. 실제 장착 자세의 수치 전용은 하지 않았다.

## 단일 화면 투영 보정 시험판
기존 EXP-002 v0.1.1 빌드 파일을 입력으로 사용한다. `python calibrate.py <path-to-Bedrock-Lab-ORACLE-v0.1.1.mcaddon> --out pose-preview`. numpy 및 Pillow 필요. 독립 BP/RP (namespace rigpose), 아이템 `/give @s rigpose:preview`. 다른 실험 팩은 비활성화한 상태에서 테스트. 애니메이션 없이 기존 자체 모델의 정적 형상을 변환한다. 화면 위치는 단일 기준 캡처의 선형 근사에 불과하며 실제 투영/손 정렬/3인칭은 확인되지 않았다. 기존 ORACLE 소스는 변경하지 않는다.

## 팔 표시 분리 시험
`python arm_probe.py Rig-Pose-Preview-v0.1.0.mcaddon player.render_controllers.json Rig-Pose-Preview-v0.1.1.mcaddon`. 두 번째 인수는 [Mojang 공식 예제](https://github.com/Mojang/bedrock-samples/blob/main/resource_pack/render_controllers/player.render_controllers.json) JSON (검토한 blob 678601a76610e1935c3da5fb1c63e4806daf7bd5). 모델을 변경하지 않고 대상 아이템의 오른팔/소매 가시성만 추가 허용. 기존 팩 교체 후 동일 아이템 ID로 확인. 다른 플레이어 렌더링 팩과 중복 활성화 금지. 실제 팔 위치와 표시 검증은 별도.
