# 장착 구조 비교와 외부 실행 환경 시험

2026-12-04. 중간 설치·캡처 요청 중단. 기존 ORACLE 및 Rig Pose 패키지는 수정하지 않는다.

## 확인한 구조
- [Microsoft 공식 Attachables](https://learn.microsoft.com/en-us/minecraft/creator/documents/attachables): 슬롯 본 바인딩과 1인칭/3인칭 애니메이션 분리.
- [Bedrock Wiki Attachables](https://wiki.bedrock.dev/items/attachables): 가이드의 Y=-24 보정 및 플레이어 팔은 플레이어 애니메이션에서 제어. 엔진 내 손 바인딩과 독립 모델 좌표는 다르다.
- [AnimatedItems](https://github.com/PolrFlare/AnimatedItems-base-template-Minecraft-Bedrock/tree/87c008eed16403f60fc9c0edf2a230c44beb2703): 실제 attachables/ender_pearl.attachable.json, animations/items.wield.animation.json, animations/player_firstperson.animation.json, animation_controllers/first_person.flipbook_item.animation_controller.json 확인. 아이템 본 변환과 플레이어 포즈/스왑/공격 애니메이션을 분리한다. 라이선스 미확인으로 코드·모델·텍스처 복제하지 않음. 총기 전용 검증 사례로 간주하지 않는다.
- [Mojang official samples](https://github.com/Mojang/bedrock-samples): bow/crossbow 애니메이션은 시점에 따라 rightitem 변환을 분리하고 first-person player render controller는 기본 팔 가시성을 제한한다. 이전 Rig Lab 기록 참조.

## CI
[Headless MCP upstream](https://github.com/jasonjgardner/blockbench-mcp-plugin/tree/97a8a80d3a37bf95c5e136d93d2c7da399fff753/headless) v1.10.1 고정. Bun 1.3.8 / Node 24 / ubuntu-latest, 읽기 권한만 부여, 저장소 인증 정보 persist 비활성. upstream은 임시 폴더에 내려받고 자체 단순 큐브만 시험. 편집/애니메이션/Bedrock export와 PNG 렌더 결과를 구분. 렌더링 성공도 플레이어 장착/실제 클라이언트 증거는 아님. 비용 증가를 피하기 위해 별도 GPU 유료 runner 사용하지 않음. workflow 추가 시 실행 상태는 별도로 확인한다.

## 다음 의사결정
외부 실행이 가능하면 가이드 골격을 기준으로 독립 포즈·팔 리그 검수 도구를 발전시킨다. 실패하면 정확한 원인을 기록하고 무한한 모바일 수동 비교로 되돌아가지 않는다. 최종 통합 전까지 기존 애드온 보존.
