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

## 기준 포즈 01 실기기 측정 — 2026-12-04
- 사용자가 기존 1536×709 모바일 캡처의 아이템이 riglab:offset_01임을 확인했다. 생성기 기준 position=[0,0,0], rotation=[0,0,0], scale=1. 재촬영 불필요.
- 이미지에서 육안으로 근사 측정한 피벗 (1148,286), +X 끝 (1070,361), +Y 끝 (1158,397), +Z 끝 (1368,392). 화면 원점은 왼쪽 위, +y는 아래. 축 길이 각각 7/10/13 모델 단위. 화면 차분 [-78,75],[10,111],[220,106] px. 축당 근사 차분 행렬 [[-11.14,1.00,16.92],[10.71,11.10,8.15]] px/model unit. 이는 끝점까지의 평균 화면 변위이지 카메라의 정확한 국소 Jacobian이 아니다. UI 겹침, 피벗 중심 추정, 원근 및 FOV/뷰모델 렌더 변환 불확실성을 포함한다.
- 기본 장착 상태의 -Z가 화면 좌상으로 향함을 관찰했다. ORACLE 원래 기하의 길이 방향 -Z와 초기 화면의 기울기와 부합하지만, 정확한 3D 회전/거리와 Y 오프셋은 단일 이미지로 확정하지 않는다. 새로운 패키지나 ORACLE 코드는 변경하지 않았다. 다음은 이 관측을 이용한 단일 후보 또는 검증 가능한 인게임 조정 방식 설계. 27종 비교는 기본 절차에서 제외한다.

## Rig Pose Preview v0.1.0 — 단일 후보
- 기준 01 관측 행렬로 화면상 목표 기준점 [1090,550] (1536x709)과 크기 .65를 정하고, 최소 노름 이동 [11.7873223,9.64087585,3.764302] 및 Z축 180도에 해당하는 부호 변환 [-1,-1,1]을 기존 자체 큐브 모델에 직접 적용. 모든 모델 면의 UV가 동일한 현재 자료만 지원. 정적 모델 두 본과 원점 피벗을 가정. 화면 목표값은 설계 선택이며 깊이/실제 엔진 투영/손 결합은 미확정.
- 독립 1아이템 장착 시험 팩, 기존 ORACLE 변경 없음. CPU 와이어프레임 생성 및 확인. JSON/ZIP CRC 통과. 패키지 SHA256 3f582565f9e362c898a77f2caacb74e91225e0c3724608dff9b13cedbf70fc4b. `calibrate.py` 로컬 Git blob과 일치. 실제 클라이언트/BDS NOT_RUN. 실시간 편집기 미구현. 다음 사용자 단일 캡처로 투영 예측 비교.

## v0.1.0 실제 모바일 결과 / v0.1.1 팔 가시성 분리 시험
- 사용자 1536×709 캡처: 모델 대략 x=797~1104, y=365~570, 화면 내 우하 영역에 보임. 손/팔 미표시. 정확한 3D 위치/장착 합격은 아님.
- Mojang/bedrock-samples resource_pack/render_controllers/player.render_controllers.json blob 678601a76610e1935c3da5fb1c63e4806daf7bd5: 기본 first_person rightArm/rightSleeve 가시성은 빈손 또는 filled_map 조건. 미표시를 설명하는 직접 근거. 실제 손 자세는 별개.
- v0.1.1: 모델/텍스처 및 아이템 그대로 유지, 대상 rigpose:preview를 들 때만 오른팔/소매 가시성 허용하는 first_person 컨트롤러 추가. 다른 모드의 player 렌더 컨트롤러와 충돌 가능, 독립 테스트 월드 전용. 원본 바닐라 전체 RP를 저장소에 넣지 않음. 공식 조건을 변경하는 생성기 저장.
- JSON/ZIP/버전/모델 바이트 동일 검사 PASS. SHA256 de02253d03bcfe21562ed09ff4815291bd94bf639c625012e121838be6432149. CLIENT_NOT_RUN. ORACLE 미변경.

## 수동 반복 검수 중단 / CI 시험 — 2026-12-04
- 사용자 부담을 줄이기 위해 추가 중간 팩/캡처 요구를 중단. REFERENCE_AND_CI.md에 공식 문서와 AnimatedItems 구조 비교 기록. 기존 ORACLE/시험 팩 미변경.
- `.github/workflows/bedrock-lab-test-build.yml` 및 `headless-probe.sh` 추가. upstream 고정 97a8a80d3a37bf95c5e136d93d2c7da399fff753, Bun 1.3.8, Node 24. 단순 자체 큐브 생성/수정/애니메이션/Bedrock 내보내기/PNG 렌더를 별도 판정. 처음 커밋의 timeout shell 함수 호출 오류는 0e96b04457f8c1ede8e180cda5e80e04962dbb5b에서 수정.
- 수정 커밋의 Actions run https://github.com/q93503128-a11y/minecraft-bedrock/actions/runs/47252965151 조회 시 in_progress, checkout 및 Bun 설치 성공 표시, probe 진행 중. 편집/export/렌더 PASS 아직 확인 못함. 실제 Bedrock CLIENT_NOT_RUN. 유료 GPU runner 미사용. 실행 완료 로그를 다음 작업의 근거로 사용.

- 위 run 47252965151 완료 success. job 144773083644 실제 로그 확인: bbmodel_create/edit, add_group/add_cube/add_animation/set_keyframe, bbmodel_validate (errors 0, warnings 0, skipped gates 존재), geometry/animation export와 구조 assertion 통과, HEADLESS_EDIT_EXPORT_PASS. 렌더는 vkCreateInstance no drivers / VK_ERROR_INCOMPATIBLE_DRIVER / Dawn did not return a GPU adapter로 실패. CI success는 렌더 PASS가 아니다.
- 133d77d41324f177079ef44142926f72adba5798에서 일반 runner Mesa 소프트웨어 Vulkan 시험 추가. run 47253128149 조회 시 진행 중. GPU 렌더 및 실제 게임 장착 아직 미검증. 추가 사용자 작업 요청하지 않음.

## 2026-12-04 — Mesa 렌더 성공 및 모델 파이프라인
- run 47253128149 job 144773639707 완료 로그에서 HEADLESS_EDIT_EXPORT_PASS와 HEADLESS_RENDER_PASS 확인. Mesa CPU Vulkan 환경에서 256×256 큐브 PNG 생성 및 헤더/크기 검사 성공, 렌더 시간 2939ms. 이미지 자체는 기존 run에서 보존하지 않아 시각 검수 미실시.
- d0a47aad95fd237e020c54787e9d8b709c7ad2c9: oracle_bridge.py/oracle-render.sh와 CI 산출물 보존 추가. 기존 ORACLE 생성기를 임시 복사해 빌드하고 자체 모델의 2본/35큐브/3 정적 애니메이션을 MCP 작업으로 변환; 바인딩은 .bbmodel 그룹 필드로 보존, Bedrock export 수치/UV 일치 검사(visible bounds 제외), 4방향 PNG 내용/크기 검사. 7일 artifact 보존. 기존 실제 게임용 소스/팩 변경 없음.
- run https://github.com/q93503128-a11y/minecraft-bedrock/actions/runs/47264526412 조회 시 Mesa 및 단순 probe 단계 통과, 실제 모델 roundtrip/render 진행 중. 최종 결과 및 이미지 시각 검수는 아직 미확정. 게임 내 손/카메라 동작은 별도 CLIENT_NOT_RUN.

- run 47264526412 job 144811807221 completed success: 실제 ORACLE 2본/35큐브/3 정적 클립 roundtrip PASS, 768×768 4방향 PNG 모두 내용/크기 검사 통과, 각 렌더 1428/1263/1295/1343ms. artifact 15807969795 (8 files, 115746 bytes, SHA256 f2cdfce9a8684d2a98534553c48e7cc2be5a565f001f348e6d592b3673c919e5), 다운로드 후 digest/ZIP CRC/roundtrip.json 확인. 사선/좌측 렌더 실제 확인: 기본 형상 및 녹색 텍스처 표시, 사선 측면 일부 겹침/얼룩(공면 충돌 의심). 모델 디자인/손 장착은 승인하지 않음. 실제 Bedrock 1·3인칭과 조준 입력은 미검증. 다음 단계는 가이드 골격과 독립 팔 리그를 적용한 미리보기(실제 엔진과 구분) 및 기존 조준 상태 개선. 사용자 중간 설치 요청 없음.
