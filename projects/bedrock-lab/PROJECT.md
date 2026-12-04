# Bedrock Lab — 베드락 실험실

- Slug: `bedrock-lab`
- 생성: 2026-12-04
- 목적: Minecraft Bedrock에서 신기한 능력, 물리, 시간·공간 기믹, 전투·이동, 시각·청각 연출, UI 등 작은 기능을 독립적으로 실험한다.
- 작업 방식: ChatGPT 채팅에서 기획·코드·재현 가능한 패키지를 만들고, 사용자가 실제 게임에서 확인할 수 있게 한다. 필요한 경우에만 별도 개발 도구를 사용한다.
- 현재 상태: EXP-001 Topdown Shooter v0.1.1: 모바일 카메라 및 버튼 외형 실기기 확인 후 조작감 문제로 탑다운 실험 종료. 소스는 독립 실험 기록으로 보존. EXP-002 VX-9 ORACLE v0.1.0 초기 구현 및 시험 패키지 제작; 실기기 검수 대기.

## 범위와 운영

- 대규모 게임 기획, 통합 성장 시스템, 공통 런타임, 공통 런처를 선행해서 만들지 않는다. 재미있는 기능 하나를 작게 만들고 검증한다.
- 실험은 각각 독립적인 애드온으로 구성한다. 다른 프로젝트나 기존 `status-window-lab`을 변경·이관하지 않는다.
- 기본은 자체 제작 리소스와 바닐라 기능 활용이다. 외부 에셋을 임의로 가져오지 않는다. 새로운 플레이 경험을 설계할 때 공용 품질 기준에 따라 실제 게임 사례를 조사한다.
- 실제 기능의 목표 버전, 안정 Script API, namespace, 팩 UUID, 버전, 설치 방법은 각 실험 구현 시 공식 자료를 확인하여 확정한다. 실험마다 UUID와 ID 충돌을 방지한다.
- 임시 실험 월드에서 먼저 시험하며, 월드/엔티티 변경의 범위·취소·복구와 멀티플레이어 간 간섭을 기능별로 고려한다.
- 테스트 결과와 사용자의 체감 피드백은 분리한다. 실패한 실험도 이유와 재현 조건을 남기고, 폐기·확장은 사용자 결정에 따른다.

## 구조

```text
projects/bedrock-lab/
  PROJECT.md
  STATUS.md
  experiments/
    README.md
    EXP-001-topdown-shooter/
      PROJECT.md
      STATUS.md
      BP/              # 필요한 경우
      RP/              # 필요한 경우
      assets/          # 자체 제작 원본
      tools/           # 재현 가능한 빌드 도구
      tests/           # 검사 코드 및 검증 기록
```

실험 목록은 [experiments/README.md](experiments/README.md)를 참고한다. 각 실험에 실제 소스 및 원본을 저장하고 필요 시 개별 `.mcaddon`을 배포한다. 빈 팩, 가짜 리소스, 미검증 CI를 먼저 만들지 않는다.

## 공용 규칙

- [저장소 AGENTS.md](../../AGENTS.md)
- [빌드 기준](../../docs/BUILD_STANDARD.md)
- [품질 기준](../../docs/QUALITY_STANDARD.md)
- [dev-playbook 최신 main](https://github.com/q93503128-a11y/dev-playbook/tree/main)

## 완료 판정

아이디어/기획, 소스 작성, 정적 검사, 패키징, 엔진 실행, 실제 시각·조작·멀티플레이 검수, 사용자 평가를 구분한다. 실제 실행하지 않은 항목은 NOT_RUN 또는 BLOCKED로 명시한다. 팩 표시 이름에는 실제 버전을 포함한다.

## 공용 개발 도구

- [Rig Lab](tools/rig-lab/README.md): 독립 장착 포즈 측정 팩 및 CPU 로컬 모델 미리보기. 게임 검증 전.
