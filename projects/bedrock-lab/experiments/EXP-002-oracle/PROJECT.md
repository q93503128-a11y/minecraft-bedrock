# EXP-002 — VX-9 ORACLE v0.1.1

독립 Minecraft Bedrock SF 게임 장비 실험. 목표 26.63, 최소 엔진 1.26.50, 안정 Script API 2.11.0, namespace lab_oracle, 버전 0.1.1. BP UUID 15a62d52-2a26-4dab-8a4e-2ea0102b516e, RP UUID a836f64b-49c8-4cc0-8cf6-a6d5b876ee74. EXP-001과 별도 팩이며 탑다운은 사용하지 않는다.

## 조작
새 크리에이티브 테스트 월드에서 BP/RP 활성화. /give @s lab_oracle:vx9. 장비를 든 상태에서 웅크리기 버튼을 누를 때마다 스코프 전환, 아이템 사용 버튼을 한 번 누르면 충전 후 게임 내 에너지 효과 발생. 다시 웅크리기 버튼을 누르거나 다른 아이템 선택 시 확대 해제. 시험용 무제한 에너지. 확대가 남으면 /camera @s fov_clear 및 /title @s clear. 스킨은 RP 활성화 중 전역 적용, 기본 점프/웅크리기 기능 보존.

## 구현 범위와 한계
자체 3D 기하, 녹색 회로형 스코프 이미지, FOV 전환, 대상/거리/체력 액션바, 충전·냉각 상태, 자체 합성 음향, 버튼 스킨. 조작 입력은 바닐라 활용, 별도 조준/재장전 버튼 없음. 이중 렌더링 렌즈 아님. v0.1.0 HUD와 장착 모델 표시 확인. FOV 오류·조준 해제·장착 포즈·UI/충전/반동 불만 보고. v0.1.1 FOV 30, 버튼 이벤트 토글, 정사각형 렌즈/좌우 확장 마스크, 5단계 게이지, 장착 위치 후보, 반동 감소, 새 버튼/충전음. 수정본 실제 검수 대기. 스코프 장착 모델 숨김은 여전히 query.is_sneaking 조건이라 조준 토글과 불일치 가능. CHARGE 네이티브 버튼은 유지. 가상의 게임 기믹만 구현.

## 재현 빌드
Python 3, Pillow >=10.1, Node, ffmpeg(libvorbis) 필요. python -m pip install "Pillow>=10.1" 후 python build.py. 빌더와 revision.py가 자체 원본 기하/PNG/OGG 및 팩 JSON을 생성하고 BP/scripts/main.js를 포함해 패키징한다. node test_logic.cjs로 모의 상태 검증. 산출물은 상위 경로 Bedrock-Lab-ORACLE-v0.1.0.mcaddon. 생성 리소스는 빌더에 정본 보존.

## 참고
Cyberpunk 2077 Nekomata의 게임 내 충전 연출, Titanfall 2 Charge Rifle의 게임 내 에너지 효과를 참고하되 외부 에셋 사용하지 않음.
- https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/camerafovoptions?view=minecraft-bedrock-stable
- https://wiki.bedrock.dev/json-ui/json-ui-intro
- https://wiki.bedrock.dev/items/attachables
- https://cyberpunk.fandom.com/wiki/Tsunami_Nekomata
- https://titanfall.wiki.gg/wiki/Charge_Rifle
