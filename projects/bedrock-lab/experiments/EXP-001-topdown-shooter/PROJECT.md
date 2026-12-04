# EXP-001 — Topdown Shooter v0.1.1

**종료된 실험:** 사용자 실기기에서 카메라와 버튼 외형 확인 후 조작감 문제로 탑다운 기능 채택을 포기했다. 아래는 당시 구현/검수 기록이며 추가 개발 계획이 아니다.

- 목표: 탑다운 카메라, 모바일 조작 스킨, 총기 3종만 시험한다.
- 목표 환경: Bedrock 26.60/26.63 계열, @minecraft/server 2.11.0, namespace lab_td. 실제 클라이언트 확인 필요.
- BP: 52caa632-41d8-4861-8279-70348dd1d563. RP: f9e3aa11-8721-4401-aad4-d50b72210c61. 버전 [0,1,1], 최소 엔진 [1,26,50].
- 60도 fixed_boom, radius 13, camera_relative. 자동 적용. 점프/웅크리기 권한 저장 및 차단. 별도 신규 터치 입력은 추가하지 않는다.
- 권총, 연사총(반복 입력), 산탄총. 아이템 사용 버튼으로 캐릭터가 향하는 방향에 발사. 무제한 탄약, 벽 차단 의도, 플레이어 대상 피해 제외. 자체 2D 아이콘과 바닐라 효과음/파티클 사용. 3D 모델과 자동연사, 장전, HUD 제거, 스킨 선택 메뉴는 미구현.
- 스킨: 원형 반투명 흰색 조이스틱, 공격/상호작용 텍스처 교체, 점프/웅크리기 투명화. UI 텍스처 파일명은 Mojang 샘플 목록에서 확인했으나 v0.1.0 사용자 화면에서 조이스틱·공격·상호작용 디자인 적용 확인. 점프/웅크리기 기능 차단은 미검증.
- 다른 애드온과 조작권 충돌 가능. 신규 테스트 월드 전용.

## 빌드
Python과 Pillow 설치 후 `python -m pip install -r requirements.txt`, `python build.py`. 원본 아트는 build.py에 포함되며 빌드 시 PNG 생성. `node --input-type=module --check < BP/scripts/main.js`로 JS 구문 검사 가능 (셸에 따라 리다이렉션 문법 차이).

## 카메라 호환성 수정
v0.1.0에서 실제 클라이언트가 starting_rot_x 및 starting_rot_y를 거부했다. v0.1.1은 format_version 1.26.50과 starting_rot: [60, 0]으로 변경한다. 구형 필드 재발 방지 검사를 build.py에 추가했다. 참고: https://bedrock-crustaceans.org/bedrock-rs/bedrock_addon/families/camera/struct.CameraPreset.html (비공식 스키마 참고), https://learn.microsoft.com/en-us/minecraft/creator/documents/update1.26.50 (공식 버전 변경 내용). 실제 카메라 로드는 재검증 필요.

## 설치 및 검수
.mcaddon을 열어 BP/RP를 새 평지 크리에이티브 월드에 활성화. 치트 허용, 터치 설정에서 조이스틱+조준점 및 자동 점프 끄기. 크리에이티브 인벤토리 또는 /give @s lab_td:pistol, /give @s lab_td:burst, /give @s lab_td:scatter. 아이템 사용/상호작용 버튼으로 발사. 점프/웅크리기, 방향과 카메라, 버튼 표시, 몹 및 벽 판정, 재접속을 확인. 제거하기 전에 각 플레이어가 /scriptevent lab_td:mode off 실행하여 카메라/권한 복구. 다시 켜기: /scriptevent lab_td:mode on. RP 스킨은 RP를 끌 때까지 적용됨. 복구 실패 시 /camera @s clear 및 /inputpermission set @s jump enabled, /inputpermission set @s sneak enabled (기존 권한이 원래 허용이었던 테스트 월드에 한함).

## 참고 사례 및 기술 근거
- Minecraft Dungeons: https://www.minecraft.net/en-us/about-dungeons — 비스듬한 시점에서 원거리 전투를 이해하기 쉬운 구성, 기존 게임 에셋은 가져오지 않음.
- Enter the Gungeon: https://www.devolverdigital.com/games/enter-the-gungeon — 작은 총기 종류의 차이와 즉각적인 발사 피드백만 참고. 회피/던전/루팅은 제외.
- https://learn.microsoft.com/en-us/minecraft/creator/documents/controlschemes?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/camerasystem/camerapresetthirdperson?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/playerinputpermissions?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/custom-components?view=minecraft-bedrock-stable
- https://github.com/Mojang/bedrock-samples — textures/ui 및 textures/gui/controls 파일명 확인만, 원본 에셋 복사하지 않음.
- https://feedback.minecraft.net/hc/en-us/articles/50306516691853-Minecraft-Bedrock-Edition-26-63-Hotfix-Changelog

## 검증 범위
공식 자료 기반 초기 구현. 문서/구문/패키지 검증은 런타임 동작 보장이 아니다. 특히 카메라 preset 실험 플래그 필요 여부(문서 갱신 시점 차이), 모바일 발사 이벤트와 버튼, 입력 복구를 먼저 확인.
