# GT RPG — 현재 상태 / 재개 지점

**갱신:** 2026-11-29
**구분:** M0_G1_BUILT / STATIC_PASS / PACKAGE_PASS / ENGINE_REVIEW_PENDING / REMOTE_CI_PASS
**저장소:** `q93503128-a11y/minecraft-bedrock`의 `projects/gt-rpg/`

## 현재 실제 상태
- M0-G0 기반 위에 M0-G1의 네 대표 무기, 입력/공격 시험 스크립트, 지팡이 투사체, 자체 텍스처/geometry/attachable, 확장 정적 검사와 프로젝트 전용 GitHub Actions가 추가됨.
- 선택 버전/도구 근거: [M0-G0.md](docs/M0-G0.md), [M0-G1.md](docs/M0-G1.md). 최신 공개 리테일 26.63, stable `@minecraft/server` 2.11.0, manifest format 2, namespace `gt_rpg`, 현재 pack version 0.2.0. BP/RP UUID는 G0에서 유지.
- 자동 검증: `npm run check` PASS (Python unittest 3개, 3개 JS 파일 구문/상대 import, BP/RP JSON·manifest·아이템/attachable/geometry 바인딩·UV/텍스처 참조 검사). 결정적 `.mcaddon` 패키징 PASS. 로컬 `zizmor`는 오프라인 모드에서 finding 없음(기존 suppression 1건).
- 패키지: `build/GT-RPG_0.2.0.mcaddon`, SHA-256 `4166a20c717a18c3ae1f91090be3485c8ea68cc76883ede26527c69919febace`. 산출물은 Git에 올리지 않는다.
- 로컬 Windows Bedrock 패키지 `1.26.6501.0`은 확인했으나 공개 26.63과의 정확한 빌드 매핑은 미확인. Blockbench 5.1.6 설치 확인, GUI는 실행하지 않음. BDS 미설치, Minecraft import/runtime 및 모바일 검증 NOT_RUN.
- 다음 재개 지점: 사용자가 v0.2.0을 새 임시 Creative 월드에서 직접 검수하고 결과를 전달한다. G1 판정 전 G2로 넘어가지 않는다.
- 2026-11-20 거절된 이전 GT RPG 0.1.0 프로토타입은 `0a592e1`에서 삭제되었음. 그 시험판 기능·UI는 새 GT RPG 구현으로 세지 않음.
- 기존 폐기 프로토타입의 파일/동작을 복원하지 않음. 현재 BP/RP는 빈 콘텐츠 기반이며 예전 기능을 포함하지 않음.
- G0 PC 월드 진입: **PASS (사용자 보고, v0.1.0)**. G1 v0.2.0 실제 게임 구동/입력/1·3인칭 무기/모바일 렌더/멀티플레이/성능: **NOT_RUN — 사용자 검수 대기**. 정확한 Script API 로딩 로그와 BDS 자동 실행은 **미확인/NOT_RUN**.
- 같은 저장소의 `projects/rpg-survival/`은 **별개 기존 프로젝트**이고 이 기획을 덮어쓰지 않음.
- 문서 목록은 PROJECT.md 인덱스 참조.

## 대화 기반으로 복구한 범위
- 무한 성장/4개 스탯/직업별 저장·무료 재분배/1~6차 직접 전직/9개 직업 상세 패시브·액티브
- 월드 위협도/온라인 전원 동의 승급/1~3 웨이브·기존 몬스터/수호자 패턴 고정/승급 사망 관전
- 바닐라 생존 유지/등급·레벨 RPG 장비/각인/카테고리별 독립 가방(각 54칸/총 216칸 최신 가안)
- 자연 던전 일회용 입구(실패 시 유지)·개인 임시 보상·반복 승급 도전/콜로세움 신청 PvP
- 궁수·암살자·네크로맨서·사제에 대한 이후 사용자 수정사항 반영
- 기술 제약/수치 가안/미검증 과제 문서로 분리

## 다음 재개 지점
1. 사용자가 `docs/M0-G1.md`의 절차대로 v0.2.0을 새 임시 Creative 월드(실험 기능 OFF)에 직접 가져와 Content Log와 네 무기의 1·3인칭 장착/입력/명중/애니메이션을 확인한다.
2. 바닐라 검·도구·활·쇠뇌 및 오프핸드 액션 인장, 활 장전/발사, 지팡이 투사체, 무기 교체 중 쿨타임, 모바일 터치 결과를 알려 준다.
3. 사용자 결과를 STATUS와 M0-G1 기록에 반영하고 G1 판정만 갱신한다. G1 판정 전에는 G2 이후로 진입하지 않는다.

**현재 작업 범위: M0-G1 입력·무기 프로토타입. 사용자의 직접 검수 후 G1 판정을 갱신하며, G2 이후는 별도 승인 전 착수하지 않음.**

## 2026-11-29 M0-G1 자동 검증 및 사용자 재개 지점

- `npm run check` — PASS: 자산 생성, Python unittest 3개, validator (3 JS modules, 5 items, 4 attachables, 8 geometries, attachable slot bindings, prototype atlas UV bounds, local textures and prototype references), `.mcaddon` 빌드.
- 패키지 `build/GT-RPG_0.2.0.mcaddon`; SHA-256 `4166a20c717a18c3ae1f91090be3485c8ea68cc76883ede26527c69919febace`. 빌드 결과는 프로젝트 `.gitignore`에서 제외됨.
- `zizmor .github/workflows/gt-rpg-test-build.yml` — PASS, findings 없음(1 suppressed). 기본 오프라인 모드 경고가 있어 온라인 audit은 실행되지 않음.
- `git diff --check` — PASS (저장소의 LF→CRLF 안내 경고만 표시).
- 구현 커밋 `8ccb84cc784ac11be79edfd68b53aea54e667b2f`를 `main`에 푸시했고 원격 `refs/heads/main`의 SHA와 일치함을 확인했다. 프로젝트 GitHub Actions **success**: [run 46231929909](https://github.com/q93503128-a11y/minecraft-bedrock/actions/runs/46231929909).
- 실행/미실행 항목: 게임 import/runtime, 정확한 스크립트 로딩 로그, 1·3인칭 실기 렌더/애니메이션, 입력·전투 판정, BDS, 모바일, 멀티플레이는 **NOT_RUN**. G0 PC 월드 진입만 사용자가 v0.1.0에서 보고한 PASS다.
- G1 기획/기술 근거, 자체 에셋, 무기별 제작 의도 및 수동 재현 절차: [docs/M0-G1.md](docs/M0-G1.md).
- 사용자는 새 임시 Creative 월드와 실험 기능 OFF 상태에서 패키지를 가져와 Script Content Log, 무기 발급, 공격/사용 입력, 바닐라 장비/오프핸드 인장, 활 차지/발사, 지팡이 투사체, 쿨타임·무기 교체, 1·3인칭 크기/그립/모션을 확인한다. 모바일은 별도 기기 확인이 필요하다.
- 다음 작업은 사용자 G1 검수 피드백을 기록하고 해당 관문만 판정하는 것이다. 월드 진입만으로 스크립트/시각/전투 입력 PASS를 추론하지 않는다.

## 2026-11-29 M0-G0 자동 검증 결과
- `npm run check` — PASS: Python unittest 2개, JSON/manifest/UUID/BP-to-RP 참조/안정 API dependency 검사, `node --check`, deterministic 패키지 2회 해시 비교, 기본 `.mcaddon` 생성.
- 패키지: `build/GT-RPG_0.1.0.mcaddon`; SHA-256 `a1915b1a70c1ede5287d0d4527059864071a9e17e095aef1f8178985bd964526`.
- `zizmor .github/workflows/gt-rpg-test-build.yml` — PASS, findings 없음. 도구는 offline mode 경고를 표시함.
- `git diff --check` — PASS.
- GitHub Actions push run for implementation commit `d866ee0ec0d7d632e095db5908ddfb6896ee1b94` completed `success` ([run 46221565569](https://github.com/q93503128-a11y/minecraft-bedrock/actions/runs/46221565569)). 이후 project 변경도 같은 workflow 대상.
- BDS 자동 실행/Script API 로딩, Minecraft pack import/runtime, 모바일·멀티플레이 및 Blockbench 시각 검수는 NOT_RUN.

## 2026-11-24 밸런스 작업
- [BALANCE.md](BALANCE.md)에 성장·전투·장비·위협도·XP 및 직업별 DPS 목표의 1차 가안을 기록.
- 중립 비교 캐릭터 Lv.1~10,000 산술 계산 완료. **실제 9개 직업 스킬 DPS 측정 및 Bedrock 구동은 NOT_RUN**.
- 다음 기획: 직업별 개별 스킬 계수/발동률·내부 CD 및 장비/몬스터 상세 데이터. 구현은 사용자 명시 승인 전 금지.

## 2026-11-24 HUD/세부 스킬 수치 기획
- [HUD_DESIGN.md](HUD_DESIGN.md): 체력/XP/배고픔/보호막·전투 HUD 기능 명세, 공식 문서 및 공개 애드온 사례 확인. 실제 UI/데이터 연동 미제작.
- [SKILL_BALANCE.md](SKILL_BALANCE.md): 9종 액티브 및 54종 패시브의 차수별 계수·발동률·쿨타임, 보호막/버프/연쇄 제한 및 희귀도별 추가 옵션 수/예산 가안. 실제 DPS/HPS/보스 공략/모바일 성능은 NOT_RUN.
- 다음 기획: 장비 옵션 풀·각인 상세 콘텐츠, 지역/몬스터/던전/보스 구체 목록, 기술 검증 단계 계획. 사용자 승인 전 BP/RP·코드·에셋 제작 없음.

## 2026-11-24 HUD 최소화 및 장비 콘텐츠 초안
- [HUD_DESIGN.md](HUD_DESIGN.md)에 사용자 시야 우선 원칙 및 독립 RPG/바닐라 XP 표시 명시.
- [EQUIPMENT.md](EQUIPMENT.md)에 장비 유형, 슬롯별 추가 옵션 및 각인 콘텐츠 초안, 드롭·각인 부여·분해 원칙 정리. 사용자 검토 대기; 신규 구체 효과와 획득 수치는 아직 확정 아님.
- 다음 기획: 장비안 수정/확정 후 지역별 신규 몬스터·정예·보스·자연 던전 콘텐츠. 런타임 NOT_RUN, 코드/에셋 생성 없음.

## 2026-11-24 HUD 및 장비 기술 조사
- 흡수 체력 금색 오버레이와 RPG 보호막의 별도 얇은 파란 영역 후보 기록.
- 공식 아이템 공격 cooldown, 시각 swing_duration, piercing_weapon reach 및 피해 전 이벤트 확인. 대검 범위, 실제 공격 간격, 장신구 가상 슬롯은 구현 후보 및 실기 검증 대상. HUD/장비 문서 갱신.
- 참고 애드온 공개 설명 검토. 설치/게임 실행/코드 작성 없음. NOT_RUN.

## 2026-11-24 몬스터 콘텐츠 기획
- [MONSTERS.md](MONSTERS.md)에 일반 12종, 정예/미니보스 6종, 고유 보스 4종, 별도 승급 수호자의 이름·지역·전투패턴·드롭 후보 작성. 기존 바닐라 몹 보존과 정예/일반 성장 규칙 기록.
- 공개 사례 검토, 실제 설치/전투/모델/스폰 검증 NOT_RUN. 수치와 콘텐츠 이름은 사용자 검토 전 초안. 다음 단계: 몬스터 수정/확정 후 던전 구조·생성·보상/재도전 규칙 상세화. 구현 미착수.

## 2026-11-24 몬스터 수정안
- 사용자 피드백에 따라 신규 일반 12종/정예·미니보스 6종/고유 보스 4종의 이름·외형을 익숙한 판타지 아키타입으로 단순화. 일반/정예 특수 행동 0~2개, 기존 장비 효과/규모 및 세계 규칙 유지. [MONSTERS.md](MONSTERS.md).
- 보스 역전 문제 산술 확인 및 기본 고정+위협도 기반 선택 강화 재도전 후보 제시. 당시 제안(이후 승인, 아래 최신 기록). 다음 기획: 몬스터 목록/보스 난도 승인 후 던전 상세화. 실기/모델/코드 NOT_RUN.

## 최신 보스 난도 결정
- 거대 골렘 → 거신 명칭 변경, 기본 고정 난도 + 위협도 연동 강화 재도전 사용자 승인. 고난도 고보상 원칙을 MONSTERS/GAME_DESIGN/BALANCE에 반영. 구체 확률/계수는 가안. 다음 기획: 던전 생성·방 구성·보스 재도전·개인 보상. 구현 및 실기 NOT_RUN.

## 2026-11-24 던전 입구 설계
- [DUNGEONS.md](DUNGEONS.md): 입장 전 난도 선택, 성공 시 입구 일회용, 실패 시 유지, 여러 입구의 내부 템플릿 재사용 권장안. 기존 무한 메뉴 재도전 비채택. 보상 악용 방지/구역 잠금/승패·복귀 등 기록.
- 공식 차원 JSON 및 구조 배치/청크 준비 자료 확인. 실제 맵/스폰/멀티/리셋 NOT_RUN. 다음 기획: 실패 보상·사망 정책, 상세 던전 맵과 스폰 빈도. 코드/에셋 생성 없음.

## 최신 던전 맵·보상 결정
- 종류마다 다른 전용 맵, 복잡한 미로 금지, 선형 주 진행로+선택형 보물방. 사용자 승인: 아이템 보상 성공 정산, RPG XP 즉시 획득 및 실패해도 유지. DUNGEONS/GAME_DESIGN/MONSTERS 동기화.
- 다음 기획: 사망/관전·파티 정책, 입구 생성 빈도와 각 던전 상세 공간 구성. 맵 제작/구현/실기 NOT_RUN.

## 최신 던전 파티·전투 구성
- 솔로 도전적 난도, 임시 파티 입장/관전 방향 및 인원 HP 배율 후보 반영. 4종 전투 동선/보물방/몹 수·레벨/목표 시간과 입구 발견 간격 가안 기록. DUNGEONS 8~10절.
- 다음 기획: 던전 보상 수량/확률 상세화 및 승급 도전, 이후 기술 검증 우선순위. 맵/코드/실기 NOT_RUN.

## 던전 보상 및 승급 도전 상세 기획
- DUNGEONS 11절, ASCENSION 신규 문서: 드롭/상자/각인서/고유 장비 확률, 고난도 보상 상한, 파티 보정/투표/웨이브/수호자/승패/정산 가안. 기존 사용자 결정 유지. 실제 레벨업 속도/보상 효율은 미검증.
- 다음 기획: 사용자 수정 사항 반영 후 PvP 콜로세움, 전체 기획 전수 대조 및 구현 단계/최소 기술 실험 계획. 구현 미착수/NOT_RUN.

## 도전 위협도 및 승급 수정 / PvP 초안
- DUNGEONS/MONSTERS/BALANCE/GAME_DESIGN: 0~W 도전 위협도 선택 및 임시 보상 저장. ASCENSION: 전원 동의 시 전원 참가, 한 공간 웨이브. PVP 신규 기획서 작성, 신규 규칙 가안. 다음: 전체 정본 충돌 검토/개발 순서. NOT_RUN.

## PvP 기권 및 개발 준비
- PVP/GAME_DESIGN 기권 반영, DEVELOPMENT_PLAN 핵심 충돌/누락 및 M0~M6 순서 가안. 실제 디렉터리 확인: 변경 전 문서 15개만 존재. 외부 링크·스킬 수치 전수 검증 미실행. 엔진 NOT_RUN. 다음은 미결정 검토 및 M0 시작 여부 사용자 승인.

## 2026-11-25 정책 정리
- 멀티샷/도탄 충돌 해소, PvP 직전 상태 복원 확정, 직업 균형 지표 참고용 변경, 사망/초기 지급 위임 결정 및 관련 문서 동기화. 구현·실기 NOT_RUN. M0 기술 실험은 명시적 구현 시작 승인 후.

## 2026-11-25 공통 시스템 기획 재개
- SYSTEMS.md 신규: 모험가의 서 메뉴 정보 구조 초안 및 잔여 기획 S1~S8 목록. 기존 문서 인덱스/개발 순서 연결. Wynncraft/Minecraft Dungeons 공개 설명 검색 확인, 실제 UI/영상/엔진 검증 NOT_RUN. 다음 S1/S2 상세화. 구현 미착수.

## 2026-11-25 인벤 연동 및 바닐라 보스 검토
- SYSTEMS 3절, HUD_DESIGN 6절, MONSTERS 8절: 사용자 UI 방향과 엔더 추가 몹 보류, 양방향 가방/실제 장착 및 바닐라 보스 처리 제안 기록. 공식 Container/Equippable/Warden 및 공개 가방 사례 설명 검색 확인, 실제 설치/게임/모델/UI 미검증. 다음: 사용자 의견 반영 후 가방 세부 정리/첫 접속. 구현 미착수.

## 워든 보상 및 인벤 용량 변경 방향
- SYSTEMS/MONSTERS/HUD_DESIGN 등 동기화: 워든 비의무 처치 보상, 던전스식 레이아웃 재현 방향, 카테고리 독립 용량. 실제 보상 계수/가방 수치/최종 UI 미확정, 구현 NOT_RUN. 다음: 가방 상세 조작 및 첫 접속.

## 2026-11-25 가방 조작·장비·각인·선물
- SYSTEMS 5절 상세 검토안, EQUIPMENT/GAME_DESIGN/DECISIONS/TECHNICAL_RISKS/REFERENCES 연결. 실제 웹 검색에서 Minecraft Dungeons Inventory/Enchantment, Terraria Inventory의 공개 설명 확인. 화면/영상·런타임·저장 구현 미검증. 다음 S1 최초 접속·재발급, S3 성장 조작. 구현 미착수.

## 2026-11-25 최초 접속 및 성장 관리
- SYSTEMS 6절 상세 가안: S1 첫 접속/책, S3 스탯·직업 전환·전직. 기존 문서 연결 및 안전 조건 추가. Wynncraft 캐릭터/스탯 공개 설명과 Diablo III 포럼 검색 결과 확인. 실제 UI 화면/영상·엔진 NOT_RUN. 다음 S4 월드/바닐라 생존 연동 및 S5 전투/협동. 구현 미착수.

## 2026-11-25 S4 월드·바닐라 연동
- SYSTEMS 7절, MONSTERS 8.1 및 관련 문서 동기화. 지역/초심자 보호·특수 보스 레벨/보상·첫 드래곤 예외·스포너·바닐라 전투/생존 연동 가안. 이번 세션 실제 검색 결과 확인(공식 Minecraft, Learn, Wynncraft 지역 분류); Minecraft Wiki 본문 접근 제한, 과거 링크 전체 재검증 및 실기/영상 미실행. 다음 S5 전투·협동·소환수 관리. 구현 미착수.

## 2026-11-25 S5 공통 전투·협동·소환수
- SYSTEMS 8절 신규 상세 검토안: 회복 포션 후보/기여 귀속/아군 및 세션/소환수 AI·수명 및 직업별 연결. 관련 문서 갱신. 이번 단계 외부 실제 게임·최신 API 독립 확인 및 엔진/모바일/BDS 실기 미실행. 기존 외부 링크 확인 기록도 재검증 필요. 다음 S6 설정·알림·편의, S7 아트/음향, S8 저장·검증. 구현 승인 없음.

## 2026-11-25 S6 설정·알림·편의
- SYSTEMS 9절/HUD_DESIGN 8절 및 관련 문서: 개인 HUD/장식 이펙트·성능 옵션, 알림 우선순위/모험 안내·저장 검토안. 실제 외부 화면/최신 API 독립 검증 및 게임/모바일/BDS NOT_RUN. 다음 S7 아트/음향, S8 저장·기술 검증. 구현 미착수.

## 2026-11-25 파티클 및 알림 보완
- SYSTEMS 10절/HUD_DESIGN 9절: 기본 파티클 최소화 및 필요한 예고/타격만, 책 내부 숫자 알림과 중요 채팅 안내. 관련 문서 동기화. 실제 UI/개별 표시/엔진 검증 NOT_RUN. 다음 S7 아트·음향.

## 2026-11-25 S7 아트·모델·애니메이션·사운드
- SYSTEMS 11절 및 관련 문서 갱신. 이번 웹 검색 실제 결과에서 공식 Mojang samples/Blockbench 문서, Nico's Mobs/Dungeon Craft/Fantasy Adventure, Dungeons, Kenney 후보 확인. Dungeon Craft 라이선스 문구 충돌 및 Kenney 직접 접근 제한 기록. 실제 다운로드/라이선스 파일별 검증/화면·영상 분석·모델 제작·게임 구동 NOT_RUN. 다음 S8 저장·복구·검증. 구현 승인 없음.

## 2026-11-25 S8 및 전체 기획 감사
- 감사 기준 main faab9a44e32527790717c433ef38d32931684213: 기존 프로젝트 17개 Markdown, 루트 규칙 5개 및 dev-playbook 규칙 확인. 실제 프로젝트 문서 전부 가져와 목차/핵심 교차 규칙·표본 수치 검토. 모든 문장/개별 스킬 계수·외부 링크의 전수 독립 검증은 아님. SAVE_DESIGN 신규, DEVELOPMENT_PLAN 최종 감사, 이전 각인/장신구/던전 상태 표현 정리. 설계안 작성 완료, 미결 세부 및 M0 관문 남음. 이번 공식 검색 결과만 검증 근거로 구분, 과거 외부 조사 주장 전체 재검증 안 됨. 코드/에셋/Blockbench GUI/엔진/모바일/BDS 모두 NOT_RUN. 다음 사용자 검토 및 명시적 M0 승인.

## 2026-11-25 S8 추가 재검토
- main c584664의 SAVE_DESIGN 포함 실제 프로젝트 18개 문서, 루트 규칙을 재조회. DEVELOPMENT_PLAN 최신 추가 감사와 SAVE_DESIGN/SYSTEMS/PVP/REFERENCES/DECISIONS 연동: XP 귀속·소비품 사망 보존 미결, 사제 생존기 문구 명확화, 출처 검증 범위 구분, Blockbench GUI 접근 불가 기록. 9직업 차수 및 액티브 정의 개수 검사. 전체 문장/계수/링크 독립 전수 검증 아님. S1~S8 설계 초안 완료, M0 승인 대기. 실제 코드·에셋·게임·모바일·BDS NOT_RUN.

## 2026-11-29 플랫폼 유지 및 감사 후속
- Bedrock 유지, 외부 에셋 확보 제외. SYSTEMS 14절 및 저장·장비·밸런스·몬스터·개발 계획의 이전 권장 항목 구체화. 외부 자료는 디자인 참고용, 신규 수치는 초기 시험 가안. 핵심 설계 완료 방향, M0 승인 대기. 실제 코드·에셋·엔진·모바일·BDS NOT_RUN.

## 2026-11-29 개발 이관 준비 및 사용자 검수 정책
- 기준 main 7ba1fc6965c7d21309a17dca699e1aa3ea4f7d91: GT RPG 문서 18개 조회 및 핵심 구조·최신 결정·미결/기술 게이트 교차 점검, 저장소 공용 규칙과 dev-playbook 최신 main 확인. 전 문장·개별 계수·외부 링크 독립 전수 검증은 아님. 핵심 신규 콘텐츠 기획 추가 불필요, 기존 수치 가안/엔진 검증/아트 제작은 남음.
- Codex GitHub 기록·컴퓨터 유즈 금지·GUI 조작 사용자 요청·초기 사용자 직접 검수 정책을 PROJECT/DEVELOPMENT_PLAN/DECISIONS에 기록. 권장 첫 작업 M0-G0 환경 확인, 다음 G1 입력/무기 최소 실험. 기존 구현 승인 조건 유지. 코드/BP/RP/에셋/게임 실행 모두 없음, NOT_RUN. 사용자 착수 승인 대기.

## 2026-12-03 M0-G1 독립 한손검 클라이언트 attachable 시험
- 기준 main: `minecraft-bedrock` `e0c9b0f76c1ca9e8233b7a4e76344e2fa1c46b52`; `dev-playbook` `6c6f3e0fbb9e223fb2030248fa8db1c9c674a9e4`. 작업 전 저장소 규칙, GT RPG 문서 및 이전 Blockbench 통합 보고서를 확인했다.
- 범위: 독립 `tests/client-attachable-sword/` 한 아이템 `gt_rpg_visual_test:prototype_sword`. 기존 G1 v0.2.0 BP/RP·UUID·소스, 다른 프로젝트, 사용자 월드는 수정하지 않았다. 원본 Blockbench 시험 모델과 이전 산출물도 보존했다.
- `SOURCE_ONLY`: 테스트 소스와 편집 가능한 `prototype_sword.bbmodel`, 원본 PNG, BP/RP, geometry, animations, 검증/빌드 스크립트를 저장소에 기록했다. Blockbench Headless MCP 1.10.1의 실제 `bbmodel_info`, `bbmodel_edit`, geometry/animation export, contact-sheet 및 pose render를 사용했다. 외부 게임 에셋은 사용하지 않았다.
- `STATIC_PASS`: Node 24.16.0 자체 검증 98/98, JSON 9개, 오류 0. item/atlas/현지화·PNG 알파·UV·bone binding·BP/RP UUID와 dependency·hold animation 참조·원래 attack keyframe 보존을 확인했다.
- MCT 0.21.0 `main`: 오류 0, 권고 0, 경고 1 (`JSON Structure issue`, RP `textures/item_texture.json`). 공식 안정 문서의 예제는 `texture_data.<key>.textures` 문자열을 사용하므로 해당 형식을 유지하고 경고를 숨기지 않았다. MCT `addon` cooperative 검사: 오류/경고/권고 0. MCT `validateContent` MCP: BP/RP manifest 1개씩, item type 1개, JSON parse/manifest/UUID/dependency/internal processing/world errors 모두 0.
- `PACKAGE_PASS`: MCT export 2회 SHA-256이 같음. 로컬 산출물 `D:\BedrockDevTools\gt-rpg-sword-client-test-2026-12-03\GT-RPG-Sword-Client-Test-0.1.0.mcaddon`, SHA-256 `2074E1819C37E7B3265A53D53F58B8F7F95BB7D029D36722A4ABC6B8DB55927A`. MCT 표준 검사 경고가 있어 `PASS_WITH_KNOWN_WARNING`으로 별도 기록했다.
- `ENGINE_PASS` (BDS server-side BP 범위): 격리 BDS 1.26.66.1에서 새 테스트 월드 `ai-tool-qa-10_gt-rpg-sword-client` 사용, Pack Stack에 test BP UUID 확인, loopback `127.0.0.1:19132` 시작, `stop` 정상 종료/exit 0, `server.properties` 원본 byte-for-byte 복원. 스크립트 없음. BDS는 RP client attachable 렌더 검증기가 아니다.
- Content Log 수집은 실패했다. BDS stdout은 disk logging enabled 및 C: AppData 경로를 보고했지만 해당 run에서 Content Log 파일을 만들지 않았다. D:에 `content-log-missing.txt`, stdout/stderr와 `ENGINE_INCOMPLETE_CONTENTLOG_MISSING` 결과를 기록했다. 콘솔 로그에 test BP 로딩 오류는 없었다. Nethernet signaling service 로그인과 game port가 아닌 보조 UDP `::/7551`도 관찰했으며, 게임 접속 주소는 loopback이었다. 포트포워딩·방화벽 변경은 하지 않았다.
- `CLIENT_NOT_RUN`: 실제 Minecraft 클라이언트/모바일에서 아이콘, 이름, 1·3인칭 손 위치·크기·회전·공격 스윙은 미확인. render preview에는 player hand rig가 없으며 실제 게임 화면을 대체하지 않는다.
- `USER_APPROVAL_PENDING`: 사용자가 새 Creative 임시 월드에서 시험할 때까지 정식 무기 승인, 전체 G1 PASS, G2 진입은 보류한다. 재현 명령과 체크리스트는 테스트 README 참조.

## 2026-12-04 Headless Display Sensei 기반 독립 검 시험 0.1.1
- 범위는 `tests/client-attachable-sword/`의 테스트 전용 한손검이다. 기존 G1 BP/RP·UUID·정식 무기 구현과 원본 모델은 수정하지 않았다. Display Sensei GUI/Output은 조작하지 않았으며 소스의 sword/tool preset과 좌표·pivot 변환을 분석해 재사용했다. 모델 편집, 검증, 렌더, Bedrock geometry/animation export는 Blockbench Headless MCP 1.10.1 고정 커밋 `97a8a80d3a37bf95c5e136d93d2c7da399fff753`로 수행했다.
- `SOURCE_ONLY`: 편집 가능한 시험용 `.bbmodel`, BP/RP, attachable, geometry, animations, 텍스처, 아이콘, 빌드/검사 스크립트를 독립 시험 디렉터리에 기록했다. 손 슬롯은 geometry bone의 `q.item_slot_to_bone_name(context.item_slot)`로 바인딩하고 `context.is_first_person`으로 1·3인칭 hold pose를 선택한다.
- `STATIC_PASS`: Node 24.16.0 검사 103개 통과. Headless geometry 및 animation 검사 각각 오류 0/경고 0. 아이콘 PNG는 16×16 RGBA, 비투명 픽셀 51개이며 atlas 참조와 이름 현지화 파일을 확인했다.
- `PACKAGE_PASS`: MCT 0.21.0으로 빌드했고, 반복 export 및 최신 origin/main 기반 별도 worktree 재빌드가 SHA-256 `A93A6E72B20EAE723B5C0D9BA5729159DAF3C913E61C67338F1BB19D64A01221`로 일치했다. staged JSON/언어 파일 줄바꿈 및 ZIP timestamp를 정규화한다. MCT `addon`은 오류/경고 0, MCT `main`과 MCP `validateContent`는 JSON192 구조 경고 1건을 보고한다. Mojang 샘플 및 Microsoft 예시의 단일 string atlas 형식과 MCT array 스키마가 달라 경고를 숨기지 않고 보류 항목으로 기록했다.
- 산출물: `D:\BedrockDevTools\gt-rpg-sword-display-sensei-2026-12-04\reproducible-build\GT-RPG-Sword-Client-Test-0.1.1.mcaddon`. 상세 증거/재현 명령: D:의 `reports\headless-display-sensei-sword-2026-12-04.md`.
- `ENGINE_PASS`는 이번 0.1.1에서 확인하지 않았다. 이전 0.1.0 BDS 시험은 서버 시작/종료와 BP 로딩은 확인했으나 Content Log 파일 수집이 실패해 불완전 기록이며 클라이언트 attachable 검증이 아니다. 0.1.1 BDS 재실행은 하지 않았다.
- 커스텀 공격 clip은 보존·export했지만 근접 공격을 안정적으로 감지하는 공식 attachable trigger를 확인하지 못해 자동 재생하지 않는다. `minecraft:swing_duration`은 시각적 swing 길이만 변경한다. 월드 드롭 변환 및 실제 플레이어 손 위치는 클라이언트 시험 대상이다.
- AI는 여러 방향과 공격 시점의 **모델 단독** 렌더를 직접 검수했다. 손 rig가 없어 실제 grip, 1인칭 화면 크기, 3인칭 clipping은 미확인이다.
- `CLIENT_NOT_RUN`: PC/모바일 Minecraft에서 아이콘·이름·드롭·손 장착·이동/점프/달리기·기본 팔 swing 확인이 남아 있다.
- `USER_APPROVAL_PENDING`: 사용자가 새 임시 Creative 월드(cheats ON, experiments OFF)에서 시험하고 승인하기 전에는 정식 GT RPG 무기로 판정하지 않는다. GitHub main 기록 커밋 `bbecc365230ccd171e5351d1b80b052e479cc310`, Actions `GT RPG validation` run #7은 성공했다.
