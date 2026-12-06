# companion-navi ("Hey! Listen!")

반려 AI 오케스트레이터 데몬. **두뇌(LLM)는 API로 빌리고, 살아있음·기억·인격은 데몬이 만든다.**
집 안 상시 기기에서 도는 Python 데몬 + 마이크/스피커. 해자는 데몬 + 누적 기억 DB.

## 항상 지킬 것

- 인격·기억·목소리의 연속성은 100% 데몬 소유 — 벤더 종속 설계 금지 (모든 외부 API는 어댑터 뒤로)
- "언제 말할까"는 결정론적 규칙, "무엇을 말할까"만 모델 — 수면/DND 게이트는 절대 LLM에 맡기지 않음
- 사용자 오버라이드("더 잘래")는 항상 자동 판단을 이김
- 전 구간 스트리밍, 첫 오디오 ~1초 목표
- **발화 언어는 페르소나(레퍼런스 음성)를 따른다** — "한국어 퍼스트"는 폐지. 단 **재료·내부 표현은
  한국어 고정**(수집은 배치라 어느 카드가 말할지 모른다 — feed.md §3.3)
- 결정 사항은 D번호로 추적, 결정 근거는 문서·커밋에 기록

## 문서 맵 (필요할 때 참조)

| 문서 | 내용 | 언제 읽나 |
| :-- | :-- | :-- |
| [docs/progress.md](./docs/progress.md) | Phase별 진행 기록·구현 중 결정·운영 메모(환경 상태) | **새 세션 시작 시 맥락 복원** |
| [docs/checklist.md](./docs/checklist.md) | 남은 작업만 추린 실행 체크리스트(H 확장 / G 서비스화 / A 실기 잔여 / B Phase 3 본류 / C D8 동결 / D 백로그) | **다음에 뭘 할지 고를 때** |
| [docs/design/plan.md](./docs/design/plan.md) | 로드맵(Phase 0–5)·원칙 전체·기술 스택과 선정 이유 | **전체 진행 상황·방향을 파악해야 할 때** |
| [docs/design/architecture.md](./docs/design/architecture.md) | 모듈 인터페이스(계약)·데이터 모델·모드 상태머신·보류 결정 D1~D16 | 구현 작업 시 |
| [docs/design/aliveness.md](./docs/design/aliveness.md) | 동적 거동 — 턴 메타데이터(D14)·능동성 3층·상태 진화(기억). **§3.3 = D9 친밀도 폐기 사유** | 능동성·기억·감정 구현 시 |
| [docs/design/vendor_cost.md](./docs/design/vendor_cost.md) | 벤더 가격 비교·원가 시뮬레이션·안전 규제 조사 | 벤더 결정·원가 검토 시 |
| [docs/design/gui.md](./docs/design/gui.md) | 최소 GUI 설계·구현 계획(PR 3분할)·목업([gui_mockup.html](./docs/design/gui_mockup.html)) | Stage 15 GUI 구현 시 |
| [docs/design/service.md](./docs/design/service.md) | 서비스화 설계 — 서버 코어 + 엣지 음성, 결정 D18~D31, 공백·취약점 검토 | 서버·클라이언트 분리 작업 시 |
| [docs/design/protocol.md](./docs/design/protocol.md) | 클라이언트-서버 프로토콜 v1 — 메시지·오류 코드·턴 확정·끊김(D22). 실행법은 [server/README.md](./server/README.md) | 서버 턴 스트림·클라이언트 연결 모드를 건드릴 때 |
| [docs/design/memory.md](./docs/design/memory.md) | Phase 4 기억 계층 — 계약 변경·PR 분할, **구현된 형태와 실호출 결과(§4.1~§4.3)** | 기억·사실 추출·조립 주입을 건드릴 때 |
| [docs/design/extensions.md](./docs/design/extensions.md) | 가져올 구조(S1~S5)·확장 기능(X1~X10)·순서 | 감정·기억·안전·턴테이킹·아바타 확장을 설계할 때 |
| [docs/research/tts_pivot.md](./docs/research/tts_pivot.md) | Supertonic→Zero-shot 보이스 클로닝 전환 및 아키텍처 검토 | D3 배경 파악 시 |

## 커밋 컨벤션 (Conventional Commits)

```
type(scope): 제목 (한국어, 50자 내)

본문: 무엇을 했는지보다 왜 했는지. 결정 사항은 D번호 참조.
```

- **type:** `feat`(기능) `fix`(버그) `docs`(문서) `refactor` `test` `chore`(설정·잡일) `research`(조사·평가·벤치마크)
- **scope(선택):** 모듈명 소문자 — `ear` `turntaking` `stt` `heartbeat` `memory` `conductor` `brain` `mouth` `schedule` `core` / 문서는 `plan` `arch` `cost`
- 예: `docs(arch): 턴테이킹 모듈 계약 추가 (D4 결정 반영)`, `feat(memory): 단기기억 SQLite 적재 구현`

## PR 규칙 (하이브리드 — 2026.06.13 합의, 크기 기준 2026.07.09 개정)

- **PR 1개 = 독립적으로 검증 가능한 작업 한 덩어리** — 모듈 1개 / D번호 결정 1개 / 거동을 바꾸는 튜닝 1건
- **PR 필수:** `feat` `fix` `refactor` `research`(결정 반영) / **main 직커밋 허용:** `docs` `chore` 단독 변경
- 크기: 커밋 1~6개. 줄 수 제한 없음 — 쪼개는 기준은 **검증 단위**. 독립 검증 가능한 덩어리가 2개 이상이면 쪼갠다 (기존 "~300줄" 기준은 13개 PR 전수가 초과·무해해 폐기)
- 머지 조건: 테스트 green + PR 본문에 이 단위의 **검증 방법**과 관련 D번호·완료 기준
- 브랜치명: `type/scope-요지` (예: `feat/ear-vad`, `research/d3-tts`)
- **PR 본문 섹션 헤딩:** `요약` `내용` `검증` `배경` `관련 결정` `다음 작업` 중 필요한 것만 사용. 없는 경우 같은 톤으로 명사형 제목 만들어도 무방. 구어체("무엇을" 등) 금지.

## 현재 상태 (2026.12.07)

**두뇌·프롬프트를 숫자로 비교하는 하네스가 생겼다(PR #77, checklist H5).** `python -m navi.bench run`이
시나리오([navi/bench/scenarios.yaml](./navi/bench/scenarios.yaml), 13개)를 대상 두뇌마다 N번 돌려 판정 × 대상 표를
낸다. 요청은 데몬과 같은 `Conductor`가 조립한다. 셀 수 있는 규칙은 코드가, 뜻을 읽는 규칙은 Haiku 심판이 판정한다.
**심판에게는 한 질문에 한 조건만 준다** — 묶었더니 "트위터에서 봤는데"를 통과시켰다. 결과 줄마다 커밋을 적어
`report`로 프롬프트 버전을 비교한다. **정한 것:** 위기 상담 번호는 모델 지식에 맡긴다, H2(AI 고지·규제 조사)는
공개 지역이 정해질 때까지 보류, H3(프로토콜 표현 필드)는 H4·X9에 흡수. **다음 후보:** 하네스로 B6 두뇌 비교
재측정, H4 감정 강도([checklist.md](./docs/checklist.md) H 묶음). 상세 → [progress.md](./docs/progress.md) 최상단.

**이하는 2026.12.02 기준 기록이다.**

**프롬프트가 남의 글을 데이터로 다루고, 카드가 못 덮는 가드레일이 붙었다(PR #76, D10 일부).** RSS 요약·
사실·콜백 소재는 `<article>`·`<facts>`·`<material>` 태그로 감싸고 같은 태그를 이스케이프한다
([navi/prompt_safety.py](./navi/prompt_safety.py), Java는 `PromptSafety`). 시스템 프롬프트 맨 끝에 "지켜야 할 선".
**선제 프레임은 소재가 먼저, 지시가 뒤** — 순서를 뒤집으면 질문끝 위반이 늘었다. 그 앞에 부팅 스모크 테스트(#74)와
페르소나 전환 로딩 표시(#75)가 머지됐다. **다음은 [checklist.md](./docs/checklist.md) H 묶음** — D10 잔여(AI 고지·
선제 발화 규제 조사), S1 프로토콜 표현 필드, X1 감정 강도, X8 벤치마크 하네스([extensions.md](./docs/design/extensions.md) §3).

**이하는 2026.11.25 기준 기록이다.**

**GUI에서 글로 대화한다 — D17 완료(2026.11.19, #73).** 본 화면에 대화 목록 + 입력창. 입력은 `POST /say`로
음성과 **같은 턴 경로**(검문① 포함)를 탄다. 버스 이벤트 `HEARD`·`RESPONSE`가 목록을 그린다. 창 높이 680.
연결 모드면 헤더에 서버 필이 뜨고 두뇌 탭이 잠긴다(#72). **실제 두뇌·음성 모드 실기는 아직**, 대화 목록은
재기동하면 사라진다(링버퍼 50건). 다음 후보: [GUI 개선 목업](./docs/design/gui_v2_mockup.html)의 나머지(서버
연결 상태·기억 보기/지우기·페르소나 전환 로딩), G5 지연 측정. 상세 → [progress.md](./docs/progress.md) 최상단.

**이하는 2026.11.18 기준 기록이다 — G2~G4(#66~#71)는 2026.11.18에 전부 main에 머지됐다.**
- **연결 모드(G2):** `server.url` 또는 `--server`로 데몬·CLI가 턴을 서버에 맡긴다([navi/remote/](./navi/remote/),
  모드 분기는 [navi/backend.py](./navi/backend.py) 한 자리). **기본은 여전히 단독 모드.** 연결 모드는 로컬 DB에
  대화를 적지 않고 재생 보고를 보낸다. 선제 발화·로컬 피드·로컬 사실 추출은 꺼진다.
- **서버 기억(G3):** 서버가 사실을 주입하고 창을 줄인다. 추출은 Python 워커(`python -m navi.worker`)가
  작업 큐(PostgreSQL `SKIP LOCKED`)에서 가져가 한다. 워커 API → [protocol.md](./docs/design/protocol.md) §6.
- **공개 전 항목(G4):** 페르소나 목록제, 등록 제한, 활성 연결 하나 + 하트비트(D20), 본문 암호화(봉투 방식).
  **서버는 이제 `NAVI_DATA_KEY`(마스터 키) 없이 뜨지 않는다**(`bootRun`은 개발용 키를 넣는다).
- 남은 것: 삭제 API, 마스터 키 교체, 서버 여러 대, 음성 모드 실기. 상세 → [progress.md](./docs/progress.md) 최상단.

**이하는 2026.11.16 기준 기록이다.**

**서비스화의 첫 단계인 턴 게이트웨이가 생겼다(2026.11.16) — `server/`의 Java 서버.**
기기 토큰으로 WebSocket을 열고 발화 텍스트를 보내면 서버가 조립해(`카드 → 사실 → 최근 대화`)
서버 키로 두뇌를 부르고 응답을 스트리밍한다. 발화 길이·분당 턴·일일 토큰 한도를 서버가 건다.
**클라이언트(Python 데몬)는 아직 서버에 붙지 않는다** — 단독 모드는 그대로이고 `navi/` 코드는
바뀌지 않았다. **서버에는 사실 추출이 아직 없다**(사실 블록은 비어 간다, 최근 대화는 고정 20행).
조립은 Python 원본이 뜬 공유 픽스처([tests/assembly_fixtures.py](./tests/assembly_fixtures.py))와
문자 단위로 비교한다 — **조립이나 카드를 고치면 픽스처를 다시 떠야 한다**(안 뜨면 테스트가 깨진다).
서버 작업에는 **JDK 25와 켜진 Docker Desktop**이 필요하다. 다음은 [checklist.md](./docs/checklist.md) G 묶음
(클라이언트 연결 모드 → 서버 기억). 상세 → [progress.md](./docs/progress.md) 최상단,
[server/README.md](./server/README.md), [protocol.md](./docs/design/protocol.md).

**이하는 같은 날의 앞선 기록이다(Phase 4).**

**Phase 4(기억)의 텍스트 계층이 구현됐다(2026.11.16) — 나비가 대화 창 밖의 일을 기억한다.**
대화에서 사실을 뽑아 행으로 쌓고([navi/memory/facts.py](./navi/memory/facts.py)), 매 턴 요청에
`카드 → 사실 → 최근 대화` 순으로 넣는다([conductor.py](./navi/conductor.py), `LlmRequest.context`).
최근 대화 창은 추출이 따라잡은 만큼만 줄어든다(8~20행). 실호출 비교(Haiku)에서 창 밖 사실 회상이
0/4 → 4/4가 됐고 **턴당 입력 토큰은 줄지 않았다**(2,392 → 2,506). **기본 config에서는 추출이
꺼져 있다** — 추출 벤더가 echo면 띄우지 않는다. 켜려면 `config.local.yaml`에
`memory.facts.extractor.vendor`를 적는다. **텍스트 CLI는 추출기를 돌리지 않는다**(데몬 tick에서만 돈다).
**달력 계산은 모델에 맡기지 않는다** — 추출 프롬프트에 코드가 만든 주 단위 달력을 넣는다(요일만
줬을 때 Haiku가 날짜를 틀렸다). 벡터 검색(D6)은 보류. 남은 것은 [checklist.md](./docs/checklist.md)
F7(서버 착수 전 결정). 상세 → [memory.md](./docs/design/memory.md) §4.1~§4.3, [progress.md](./docs/progress.md) 최상단.

**이하는 2026.11.15 기준 기록이다.**

**서비스화 방향을 정했고, 다음 작업은 Phase 4(기억)다(2026.11.15).** 단일 사용자 데몬을
"서버 + 클라이언트"로 넓힌다 — **서버 코어 + 엣지 음성**(조립·기억·두뇌는 서버, 마이크·STT·TTS·
게이트는 클라이언트), 단독 모드는 개인용으로 남긴다. 설계는 [service.md](./docs/design/service.md),
코드는 아직 바뀌지 않았다. **지금 할 일은 [checklist.md](./docs/checklist.md) F 묶음** —
기준선 측정 → `MemoryPort` 추출 → 사실 추출 → 조립 주입 → 창 축소([memory.md](./docs/design/memory.md)).
벡터 검색은 미뤘다. **아래 "항상 지킬 것"의 원칙은 유지하되, "로컬 전용 저장이 해자"는
"개인정보 보안"으로 바뀌었다**(service.md §2.2.1 — 세 문서의 옛 문장은 2026.11.16에 개정했다).
상세 → [progress.md](./docs/progress.md) 최상단.

**이하는 2026.09.01 기준 기록이다.**

**두뇌를 GUI에서 갈아끼운다 — 재기동 없이, 선택은 남는다(2026.09.01).** 헤더 톱니 → 설정
팝업에서 벤더를 고르고 키를 넣으면 검증 후 교체된다([navi/control/runtime.py](./navi/control/runtime.py)
`swap_brain` + `/brain`). **설정 층위가 4층이 됐다** — `config.yaml < config.local.yaml <
DB(`setting` 테이블) < CLI`. 이로써 **gui.md:121의 구멍(런타임 변경이 재기동 시 config로 복귀)이
닫혔다**(A2가 취침창으로 실증했던 부채). **키는 `.env`에 남는다** — `navi.db`는 백업·이관 때
통째로 복사하는 기억 파일이라 비밀의 자리가 아니다. 교체는 **검증 성공 뒤에야 커밋**한다
(실패 시 `.env`·`setting`·기존 두뇌 전부 무변화). 요약기는 별도 인스턴스라 교체 대상이 아니다.
446 tests green. 상세 → [progress.md](./docs/progress.md) 최상단.

**D13 완료 — A3 실기(청취)만 남았다.** 나비가 먼저 말 걸 **재료**를 모아 실제로 쓴다
([navi/feed/](./navi/feed/) + [daemon.py](./navi/daemon.py)): RSS 수집 → 저가 LLM 요약 →
`topic_candidate` 적재 → tick이 후보를 뽑아 `candidate.source`로 kind를 고르고 발화.
대화 콜백(`source='memory'`)도 함께. 409 tests green.

**A3 통과 — 나비가 실제로 스스로 말했다(2026.08.30).** fake mouth로 진짜 `_run` + tick 루프를
돌려 부팅 → 실 RSS 수집 → 요약 → 후보 적재 → 게이트 통과 → 선제 발화 → 기억 적재를 한 번에
확인했다. **마이크는 필요 없었다** — 선제 발화엔 STT가 안 낀다(마이크는 *반응* 측정 = B2 영역).
TTS는 텍스트와 완전 일치(supertonic RTF 0.33~0.41 / gptsovits 1.78~2.01).

**★ 그 실행이 PR3의 부팅 즉사 버그를 잡았다.** `_build_feed`가 `user_id` 정의보다 두 줄 앞에
있어 데몬이 어떤 모드로 뜨든 죽었는데 **411 tests는 전부 green이었다** — 통합 테스트가
`DaemonCore`에 협력자를 직접 주입해 부팅 경로(`_run`)를 건너뛴다. **`_run` 스모크도 린터도
없다**(백로그 등록). 부품 검증과 조립 검증은 다르다.

**남은 것은 B6(두뇌 벤더 결정) 하나** — 선제 발화 실측에서 haiku만 자발 출처 언급 2/4·질문끝
1/4을 어긴다(sonnet·gemini 0/4). 대화 턴 품질은 미검증. **비교 왕복은 싸졌다** — 이제 같은
세션에서 GUI로 두뇌만 갈아가며 이어 말해 볼 수 있다(위 문단). 상세 →
[progress.md](./docs/progress.md) 최상단.

**PR3 선행은 #46에서 완료(2026.08.25).** 출처 작화(*"어제 뉴스에서 봤는데"*)는 **ⓒ 두 층**으로
닫았다 — 카드 `background`가 **경로**를(*"바깥 이야기가 흘러들어오되 어디서 왔는진 모른다"*),
`_PROACTIVE_FRAME`이 **보편 금지**를 맡는다(지어내지도, 굳이 밝히지도 말 것).
**프레임에 특정 카드의 세계관을 넣으면 안 된다** — `conductor.py`는 모든 카드가 공유하는 코드다
(한 번 넣었다가 되돌렸고 회귀 테스트로 잠갔다). 대화 콜백용 `TurnKind.PROACTIVE_CALLBACK`도 추가.
**남은 PR3 선행은 `create_brain(config, *, vendor=None)` 하나.**

**E 묶음(데몬 기동 정상화) — E5(검토 항목)만 남고 전부 완료.** 클론 → setup → 엔진 클릭 한 번으로
데몬 기동까지 이어진다(E6, PR #29~#32). 카드 자산이 없는 페르소나는 데몬이 422로 막고 GUI가
회색+사유로 미리 보여준다([navi/control/runtime.py](./navi/control/runtime.py) `availability()`).

**완성까지 남은 길은 [design/plan.md](./docs/design/plan.md) §2.1**에 정리돼 있다. 요지: **D8(GPU)이
단일 병목**이라 Phase 2 잔여와 Phase 5 절반이 거기 묶여 있고, **Phase 3 완료 기준은 코드로 못 닫는다**
(`interaction_log` 축적이 전제). Phase 4(기억·인격)는 텍스트 계층이라 D8과 무관해 먼저 갈 수 있다.


Phase 0·1 완료, **Phase 2(음성화) 배선 완결 — 속도만 D8(GPU) 대기로 동결**, **Phase 3(능동성) 진행 중 — 순서 4까지 구현 완료(Stage 13 데몬화 + Stage 14 모드 상태머신 + Stage 15 최소 GUI + Heartbeat 2·3층 배선) + **2층 hazard 교체·A 실기 검증 완료**. **순서 5(감정 태그→레퍼런스 전환, B3)도 실기까지 완료**(PR #35·#39). 다음 = D13 PR3(데몬 배선) → A3 실기.** 데몬: **표준 실행은 [scripts/run_navi.ps1](./scripts/run_navi.ps1)**(인자·venv는 그 스크립트 주석이 권위) — 이벤트 버스([navi/bus.py](./navi/bus.py)) + 데몬 코어([navi/daemon.py](./navi/daemon.py)), 종료는 `stop` 서브커맨드/Ctrl+C/POST /shutdown. 능동축: SLEEP/ACTIVE/DND/SNOOZE 상태머신([navi/heartbeat/mode.py](./navi/heartbeat/mode.py)) — 검문②=`can_speak_now`(취침창 23:00~07:00 config 기본값), 음성 명령은 검문① 확장([navi/gatekeeper.py](./navi/gatekeeper.py)), `mode_state` 영속화. **Heartbeat 2·3층(순서 4, PR #19):** 나비가 먼저 말 건다 — DaemonCore tick이 게이트 순서(ACTIVE→daily_cap→`should_initiate` [navi/heartbeat/timing.py](./navi/heartbeat/timing.py))를 통과하면 `pick_topic`([navi/heartbeat/topic.py](./navi/heartbeat/topic.py))→conductor→brain→mouth 발화 + `interaction_log` 기록(initiated/responded/ignored/overrode). **배선(scaffolding)이지 똑똑한 타이밍 아님** — 값은 config 대충값, 좋은 값은 로그 축적 뒤 튜닝(진행 원칙 2). **2층 산식은 tick 기반 hazard로 교체 완료**(2026.07.18, `refactor/timing-hazard`) — 구 "가중치+jitter"가 반복 샘플링으로 산포 붕괴(±20%→±4%, tick 빈도가 발화 성격을 바꿈)해 Weibull hazard로 교체, tick 빈도 중립·경과할수록 확률↑. 계약(bool)·게이트·로깅 무수정. Stage 15는 PR 3분할([docs/design/gui.md](./docs/design/gui.md)) — **PR ①·②·③ 완료**: ① 컨트롤 플레인(STAGE 계측 + HTTP/WS 서버 [navi/control/server.py](./navi/control/server.py), config `control:` 포트 8765), ② 페르소나·톤 런타임 교체([navi/control/runtime.py](./navi/control/runtime.py) SwapRuntime 파사드 + `/personas`·`/persona`·`/voices`·`/voice`) — **페르소나=카드+음색+톤 번들**(톤은 persona yaml `voice:` 섹션 소유 [navi/persona/voice.py](./navi/persona/voice.py)), **음색 가중치 핫스왑 구현**(2026.07.16 — ckpt 불일치 시 `set_weights`로 런타임 교체, 모델 로드는 to_thread + 턴 락으로 발화와 상호배제. 엔진 핫스왑은 여전히 안 함 — 같은 엔진 내 가중치 교체일 뿐. **실기 청취·전환 시간 검증 완료 2026.07.18 — 교체 0.96~1.65s**), ③ GUI 앱(`python -m navi.gui` — pywebview 창 + 단일 파일 프런트 [navi/gui/static/index.html](./navi/gui/static/index.html), 서빙은 컨트롤 플레인 `GET /`) + 다크/라이트 테마 토글(라이트=Claude 데스크톱 톤, localStorage 저장, PR #18). **A 실기 검증 완료(2026.07.18, 커밋 `a80b719`)** — gui.md PR③ 4항목 중 ①5노드 점등 ②MODE_CHANGED 라이브 ③GUI kill 무영향 통과, ④취침창 런타임 변경은 재기동 시 config 복귀(영속화는 데몬 소유 아님 — gui.md:121 결정의 실증, GUI 창 영구화는 후속). 음색 핫스왑 실측 0.96~1.65s → GUI 로딩 표시는 백로그 강등. **이 마이크는 `--vad-threshold 50` 필요**(기본 150은 발화가 STT로 안 넘어감). 남은 것: **선제 발화 E2E(A3)는 여전히 보류** — 3층 `pick_topic`의 `topic_feed`가 아직 빈 더미다. **재료를 만드는 쪽(D13 PR1·PR2)은 끝났고 데몬이 그걸 쓰는 배선(PR3)만 남았다.** 상세 → [docs/progress.md](./docs/progress.md) "A 실기 검증 세션".
Phase 1 산출물: Conductor + Brain 어댑터(Gemini 기본·Anthropic·Echo) + 단기기억(SQLite) + 캐릭터 카드([personas/navi.yaml](./personas/navi.yaml)) — CLI 텍스트 대화(`python -m navi.cli`).
D3(TTS 음색): **GPT-SoVITS fine-tune 확정.** 음색=가중치 안정, 톤=레퍼런스 제어. 어댑터: [navi/mouth/gptsovits.py](./navi/mouth/gptsovits.py).
음성 배선: **타이핑/마이크 → 나비 음성 답변 실동.** TurnPipeline([navi/pipeline.py](./navi/pipeline.py)) `--voice` + Ear 마이크 입력([navi/ear/](./navi/ear/)) `--listen`(PR #8). STT는 faster-whisper(`--input` 파일 / `--listen` 마이크).
검문①: **완료** — STT 출력을 LLM 전에 가로채 수면 명령 결정론 처리([navi/gatekeeper.py](./navi/gatekeeper.py), PR #9).
**D7(웨이크워드): 확정.** 엔진=**openWakeWord**(Vosk 폐기 — ASR 스팟팅은 진짜 KWS 아님, 피벗 경위 progress.md Stage 6·7). 한국어 "나비야" 모델은 livekit-wakeword(VoxCPM2 합성)로 학습 → **`assets/wakeword/navi_ko.onnx`(커밋 자산 — E6-1에서 secrets/에서 이관, 자체 학습물이고 없으면 `--wakeword` 기동이 죽는다)**(conv_attention, 다리 없이 기존 어댑터 그대로 로드) → **원어민 마이크 실측 통과**([navi/ear/wakeword.py](./navi/ear/wakeword.py)). 임계값 튜닝은 후순위.
두뇌: **Claude Haiku 4.5 실호출 검증 완료(Stage 12)** — TTFT 0.7~1.3s 안정, `--brain anthropic`으로 런타임 전환. D1은 보류 유지(검증된 대안 확보). E2E 실측 9.8s 중 **TTS(CPU)가 63% — 속도는 D8(GPU) 확보 시 재개.** 스트리밍 STT(D2)·AEC도 속도 트랙과 묶어 보류. 로드맵 현황·Phase 3 착수 순서 상세 → [docs/progress.md](./docs/progress.md) 상단 스냅샷.