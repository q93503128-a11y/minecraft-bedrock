# EXP-002 — VX-9 ORACLE v0.1.0

- 목표: 독립 1인칭 SF 저격총 실험. 탑다운 기능 및 이전 팩 의존 없음.
- 대상 Bedrock 26.63 계열, 최소 엔진 manifest [1,26,50], @minecraft/server 2.11.0.
- namespace lab_oracle, item lab_oracle:vx9, BP UUID 15a62d52-2a26-4dab-8a4e-2ea0102b516e, RP UUID a836f64b-49c8-4cc0-8cf6-a6d5b876ee74.
- 사용자가 디자인 세부 결정 위임. 자체 SF 블록형 3D 형상, 블랙 메탈과 형광 초록 컬러, 스코프 회로 그래픽, 터치 스킨, 합성 음원 4개, 에너지 파티클.
- 조작: 새 크리에이티브 월드에서 두 팩 활성화 후 /give @s lab_oracle:vx9. 1인칭, 총을 들고 웅크리기=조준, 사용/상호작용(CHARGE) 1회=충전 후 자동발사. 22틱 충전/28틱 냉각, 무제한 에너지. 웅크리기 해제/슬롯 전환으로 확대 해제. RP 터치 텍스처는 팩 활성화 동안 전체 UI에 적용되며 기존 버튼 기능은 보존한다.
- 조준 시 FOV 22, 0.18초 진입 easing; title marker 조건부 스코프 오버레이. 실제 거리/대상/체력/충전 상태는 액션바. 별도 렌즈 이중 렌더, 조준 대상 추적 박스, 동적 버튼 게이지, 재장전 및 완성된 총기 모션, 실제 발광 재질 미구현. 1·3인칭 애니메이션은 고정 포즈로 실제 손 위치 확인 필요.
- 발사 대상: 월드 내 몹, 플레이어 피해 제외. 실제 게임에서 벽 판정/충전·발사 확인 필요.
- 참조: Cyberpunk 2077 Nekomata의 충전 피드백(https://cyberpunk.fandom.com/wiki/Tsunami_Nekomata), Titanfall 2 Charge Rifle의 에너지 빔(https://titanfall.wiki.gg/wiki/Charge_Rifle); 실제 자산 복제 없음.
- 기술: https://learn.microsoft.com/en-us/minecraft/creator/scriptapi/minecraft/server/camerafovoptions?view=minecraft-bedrock-stable ; https://wiki.bedrock.dev/json-ui/json-ui-intro ; https://wiki.bedrock.dev/items/attachables .

## 빌드
Python 3, Pillow>=10.1, Node, FFmpeg(libvorbis) PATH 필요. `python -m pip install "Pillow>=10.1"` 후 `python build.py`. 생성된 BP/RP와 PNG/OGG의 정본은 build.py 및 BP/scripts/main.js. 출력은 상위 폴더 Bedrock-Lab-ORACLE-v0.1.0.mcaddon. 생성 ZIP 타임스탬프 및 인코더 환경에 따라 바이트는 달라질 수 있음. geometry JSON은 Blockbench 가져오기 가능, 실제 Blockbench 렌더 검수는 미실시.

## 테스트 및 제거
새 평지 크리에이티브 월드에서 1인칭 선택, 실험 001 비활성화, 총 장착 위치/스코프 표시/복귀/발사 입력/몹 피해와 벽/소리/재접속 확인. 확대가 남으면 /camera @s fov_clear 및 /title @s clear. 팩 제거 전 조준을 해제한다. 기존 월드 적용 금지(초기 실험).
