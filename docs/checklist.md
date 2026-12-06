# 남은 작업 체크리스트

> 최초 작성: 2026.07.17. **로드맵의 단일 출처는 [design/plan.md](./design/plan.md)** — 이 문서는 거기서
> "아직 안 된 것"만 추린 **실행 뷰**다. 항목이 끝나면 체크하고, 근거·결정은 커밋 본문과
> [progress.md](./progress.md)에 남긴다(이 파일엔 상세를 쓰지 않는다).
>
> 진행 중 배정: **A = 사용자 직접(실기)** / **B1 = 워크트리 세션**
>
> 섹션 순서는 알파벳이 아니라 **우선순위** — 지금은 H(확장)·G(서비스화)가 앞이다(2026.12.02).
> 기존 A~D의 문자는 progress.md·커밋이 참조하므로 재배열하지 않는다.

---

## H. 확장 — 가져올 구조·확장 기능 (2026.12.01 시작)

설계와 순서는 [design/extensions.md](./design/extensions.md) §3. S·X 번호는 그 문서 기준.

- [x] **H1. S2 격리 + X6 가드레일** — 완료(2026.12.01, PR #76). 바깥 글 태그 격리(`<facts>`·`<material>`·
      `<article>`), 시스템 프롬프트 끝 고정 가드레일, 서버 조립 동기화. 실측은 progress.md 최상단.
- [ ] **H2. D10 잔여 — 보류(2026.12.02, 사용자 판단).** 근거 규제(뉴욕·캘리포니아)가 공개 대상 지역이 아니라
      지금은 하지 않는다. 공개 지역이 정해지면 그 지역 법(한국 AI 기본법의 생성형 AI 고지 등)으로 다시 본다. ① AI 고지 방식(말로 / 화면 표시) 결정 ② 선제 발화 규제 조사("묻지 않았는데 감정을
      묻는 질문"). 위기 자원은 코드가 소유하지 않고 모델 지식에 맡기기로 했다(2026.12.02, extensions.md X6).
- [ ] **H3. S1 프로토콜 표현 필드 — 흡수(2026.12.02, 사용자 판단: 아바타 미확정).** 강도 필드는 H4와 함께,
      단계 접기·전체 상태 규칙은 X9(아바타)를 착수할 때 정한다. 원래 계획: 클라이언트를 만들기 전에 정한다. 강도 필드 자리, `STAGE` → 단계 하나로
      접는 함수, 상태는 전체를 보낸다는 규칙. 늦으면 서버·클라이언트를 둘 다 고친다.
- [ ] **H4. X1 감정 강도** — 무드 키에 강도 축, 같은 칸에 레퍼런스 여러 개 돌려 쓰기(D14 연장).
- [x] **H5. X8 벤치마크 하네스** — 완료(2026.12.02, `feat/bench-harness`). `python -m navi.bench`
      ([navi/bench/](../navi/bench/)). 시나리오 13개, 코드 판정 6종 + Haiku 심판 9종, JSONL 결과·`report` 재집계.
      **남은 것:** B6 두뇌 비교를 이 위에서 다시 돌리기(gemini는 무료 티어 하루 20회라 `--interval`·소량으로),
      대화 턴 시나리오 늘리기.
- 그다음: X5 기억 보기·이력(G의 GUI 목업 ③·삭제 API와 같이), X7 발화 종료 판정(음성 실기와 같이), X3·X4(H5 위에서 실험).
  보류: X2(X1 실기 뒤), X9 아바타(화면 착수 시), X10(C2 때).

## G. 서비스화 — 서버 (2026.11.16 시작)

순서는 [design/service.md](./design/service.md) §7. 서버는 `server/`, 실행법은 [server/README.md](../server/README.md).

- [x] **G1. 턴 게이트웨이** — 완료(2026.11.16, PR #60~#65). 조립·두뇌 호출·기기 토큰·턴 저장·
      WebSocket 스트림·쿼터. 실호출 확인(Haiku 2턴). 프로토콜 → [design/protocol.md](./design/protocol.md).
- [x] **G2. 클라이언트 연결 모드** — 완료(2026.11.18, `feat/core-connected-mode`). `server.url` 또는
      `--server`로 켠다. 파이프라인은 그대로, `navi/remote`가 조립·두뇌 경계 뒤에 서버를 끼운다.
      TTS가 재생한 위치를 세어 재생 보고로 보낸다. 실구동: CLI 연결 모드 2턴(Haiku), 둘째 턴이 첫 턴을 기억.
      **남은 것:** 서버 장애 안내 문구(G5 사전 합성 wav), 음성 모드 실기(마이크·TTS로 끼어들기).
- [x] **G3. 서버 기억** — 완료(2026.11.18, `feat/memory-server-facts`). 작업 큐(PostgreSQL `SKIP LOCKED`)·
      워커 API·Python 워커(`python -m navi.worker`)·서버 조립의 사실 주입·줄어드는 창(8~20행).
      실구동: 4턴 → 워커가 사실 4건 → 다른 페르소나(이력 0행)에서 사실만으로 답했다(Haiku).
      **남은 것:** 워커 상주 실행 방법(서비스 등록), 단독 모드 기억의 서버 이관(service.md §14).
- [x] **G4. 공개 전에 닫을 것** — 완료(2026.11.18). 제공 페르소나 목록 / 같은 주소 등록 제한 /
      활성 연결 하나 + 하트비트(D20) / 본문 필드 암호화(G8 ②, 봉투 방식). 실구동으로 전부 함께 확인.
      **남은 것:** 삭제 API(G8 ④ — 키를 지우는 토대는 있다), 마스터 키 교체, 서버 여러 대(활성 연결 상태가 메모리).
- [ ] **G5. 서버 조립 지연 측정** — 같은 조건의 직접 호출과 서버 경유를 비교한다(service.md §2.2 "미측정").
- [ ] 피드 공유 → 학습 작업 큐 → 서버 TTS 폴백 (service.md §7의 나머지)
- [x] **GUI 연결 모드 표시** — 완료(2026.11.18, PR #72). 헤더 서버 필, 연결 모드에서 두뇌 탭 잠금.
- [ ] **GUI 개선 목업 나머지** — 서버 연결 상태 / 기억 보기·지우기
      ([design/gui_v2_mockup.html](./design/gui_v2_mockup.html), 프레임마다 필요한 API를 적어 뒀다).
      페르소나 전환 로딩(④)은 완료(2026.11.26) — 아바타 스피너·진행 줄·흐린 파이프라인, 150ms 뒤에만 표시.

## F. Phase 4 기억 → 서비스화 — 다음 작업 (2026.11.15 시작)

방향은 [design/service.md](./design/service.md), 구현 계획은 [design/memory.md](./design/memory.md).
F1~F5는 서버 없이 이 저장소 안에서 끝난다. 순서대로 쌓인다.

- [x] **F0. 선행 정리** — 완료(2026.11.15). PR #50~#52 머지, 설계 문서 main 반영.
      테스트 정리(PR #53)도 머지했다.
- [ ] **F1. 기준선 측정** — **미룸(2026.11.15, 사용자 판단: 구현 먼저).** 전후 수치가 필요해지면
      F2 직전 커밋(`1333697`)을 꺼내 잰다 — 방법은 memory.md §5.
- [x] **F2. `MemoryPort` 추출** — 완료(2026.11.15, PR #54 머지). 턴만 포트로 뗐고
      (`append_turn`이 `turn_id` 반환·`ts` 수용), 사실 메서드는 F3·F4에서 더한다.
- [x] **F3. 사실 추출** — 완료(2026.11.15, PR #55 머지). 실호출 확인(Haiku 3회).
      `fact`·`fact_cursor` 테이블 + 추출기(memory.md §4.1). 기본 config(추출 벤더 echo)에서는 꺼져 있다.
      형식·지어내지 않기·모순 대체는 통과. 뒤집힌 사실이 "취소됐다"는 새 사실로 남는 것은 그대로 두기로 결정(memory.md §4.1).
- [x] **F4. 조립에 사실 주입** — 완료(2026.11.16, PR #56 머지). 실호출 확인(2026.11.15, Haiku 5회).
      `recall_relevant_facts(user_id, query, k)` + `LlmRequest.context`(memory.md §4.2). 신상 먼저, 나머지는 최신 순, 상한 50.
      창 밖 사실을 답하고, 무관한 턴에 늘어놓지 않고, 취소된 일정을 되물었다. 안 본 것: 사실 수십 건·선제 발화 턴·다른 언어 카드.
- [x] **F5. 최근 창 축소** — 완료(2026.11.16, PR #57 머지). 실호출 전후 비교(2026.11.15).
      고정 길이를 줄이지 않고 추출이 따라잡은 만큼만 줄어드는 창으로 바꿨다(memory.md §4.3). 하한 8 / 상한 20.
      회상 0/4 → 4/4, 턴당 입력 토큰 2,392 → 2,506 — **토큰은 줄지 않았다.** F1의 기준선은 이 비교가 대신한다.
- [x] **F5-1. 사실 문장의 상대 날짜** (`fix/facts-absolute-dates`) — 완료(2026.11.16). "다음 주 금요일"이 문장에 남던 것을
      코드가 만든 주 단위 달력으로 고쳤다. 요일 병기만으로는 Haiku가 날짜를 틀렸다(memory.md §4.1).
- [x] **F6. 문서 정합** — 완료(2026.11.16). D6 표기를 세 문서 모두 "보류"로 맞추고, "로컬 전용 해자" 문장 세 곳
      (aliveness §3.4·plan D6 근거·arch 원칙 7)에 서비스화 뒤의 읽는 법을 적었다.
- [x] **F7. 서버 착수 전 결정** — 완료(2026.11.16, service.md §13·§11). 재연결=턴 폐기(D22) /
      기기 토큰 + `user`·`device` 분리, OAuth는 나중(D23) / 한도는 설정값·임시값(D24) /
      큐는 PostgreSQL, Redis 없음(D25) / 서버 코드는 이 저장소 `server/`.
      남은 것: 프로토콜 메시지 명세, 한도 실제 값. 구현 순서는 service.md §7(턴 게이트웨이 → 서버 기억 → 피드 → 학습 큐 → 서버 TTS).

## A. 미검증 잔여 — 코드는 있고 실물엔 안 붙음

마이크·스피커 앞에서만 되는 작업. 이 묶음을 끝내면 "배선은 됐는데 실기 확인이 없다"는 부채가 사라진다.

- [x] **A1. 음색 가중치 핫스왑 실청취 왕복 1회** — 통과(2026.07.18). set_weights 경로 실측
      **0.96~1.65s**(base ckpt 방향이 느림), example_jp zero-shot 음색 "뚜렷하게 바뀜" 청취 확인.
      `aris_base↔example_jp`가 레퍼런스 교체만 타는 것도 로그로 실측 확증. 상세: progress.md "A 실기 검증 세션".
- [x] **A2. Stage 15 실기 E2E 통합** — ①5노드 점등 ②MODE_CHANGED 라이브 ③GUI kill 무영향 통과.
      ④취침창 런타임 변경은 재기동 후 config로 복귀(영속 안 됨) — gui.md:121 설계대로.
      **미결 해소(2026.09.01):** `setting` 테이블이 그 자리가 됐다(층위 `config.yaml <
      config.local.yaml < DB < CLI`). 두뇌 벤더로 층위를 실증했고, **취침창은 아직 화이트리스트에
      안 올렸다** — 손잡이 추가는 `_SETTING_KEYS` 한 줄 + 파서. 상세: progress.md 최상단.
- [x] **A3. 음성으로 먼저 말 걸기 E2E — 완료(2026.08.30).**
      **데몬이 실제로 스스로 말했다.** fake mouth(소리 없음)로 진짜 `_run` + tick 루프를 돌려
      부팅 → 실 RSS 수집 → 요약 → 후보 적재 → 게이트 통과 → 선제 발화 → 기억 적재까지
      한 번에 확인. 실행 로그:
      ```
      23:51:27  부팅 — 관심사 피드 RSS 1개, 요약기 anthropic / 능동축 active
      23:51:40  피드 수집 배치 완료 (실 RSS + 요약, 13초, 백그라운드)
      23:52:52  능동 발화 [proactive]
                "어제 어딘가에서 흘러든 이야기인데, 테트리스 대회가 열렸대. …"
      23:53:05  종료 신호 → 정상 종료
      ```
      확인 항목 전부 통과: `topic_candidate` 4건 적재 · **발화한 1건만 `used=True`** ·
      기억에 `assistant/proactive` **한 줄만**(사용자 턴을 지어내지 않음) ·
      `interaction_log`에 `initiated (active)` · **수집 13초 동안 TICK이 계속 발행**(비차단).
      - **마이크는 필요 없었다** — 선제 발화엔 STT가 안 낀다(마이크는 *반응* 측정 = B2 영역).
        스피커도 청취용일 뿐이라 `_synth`/`_play` 분리 덕에 합성만 헤드리스로 돌렸다.
      - **TTS는 텍스트와 완전 일치**(사용자 청취 확인) — 한국어 supertonic RTF 0.33~0.41,
        일본어 gptsovits 1.78~2.01(언어 판정 `ja` 일관, 아라비아 숫자 섞여도 안 튐).
      - **★ 이 실행이 PR3의 부팅 즉사 버그를 잡았다** — `_build_feed`가 `user_id` 정의보다
        두 줄 앞에 있어 데몬이 어떤 모드로 뜨든 `UnboundLocalError`로 죽었다. **411 tests가
        전부 통과하는데 데몬은 안 떴다**: 통합 테스트가 `DaemonCore`에 `Feed`를 직접 주입해
        부팅 경로(`_run`)를 건너뛴다. 파이썬 컴파일러도 못 잡고 리포에 린터도 없었다.
        → **린터(`ruff` F+B) 도입**으로 이 종류를 막았고(PR #49), `_run` 스모크는 백로그에 남는다.
      - **남은 결함:** 자발 출처 언급("어제 어딘가에서 흘러든") — 프레임이 금지하는데 haiku가
        어긴다. A/B 실측에서 haiku 2/4 위반, gemini·sonnet 0/4. `run_navi.ps1`의
        `-Brain anthropic`(=haiku)이 원인이라 **두뇌 벤더 결정**으로 넘긴다(B6).
- [x] **A4. GUI 로딩 표시** — **백로그 강등(2026.07.18).** A1 실측 무반응 구간 0.96~1.65s < 2s → 시급성
      낮음. feat PR 불요. 필요 시 아래 D 백로그에서 재소환.
- [x] **A5. 페르소나 게이팅 실기 확인(E3)** — **통과(2026.07.19).** 확인 9항목 전부 기대대로:
      텍스트 모드 전 카드 활성(함정 미발생) / supertonic 세션에서 나비 외 전부 회색 /
      gptsovits 세션에서 aris·aris_base·example_jp 활성 / 임시 카드로 ②④-a 회색·④-b는
      페르소나 정상 + 그 칩만 회색 / 회색 클릭 시 사유 토스트(`disabled` 미사용 근거 확인).
      **게이팅 로직 검증 완료 — 남은 건 표시 결함뿐(→ E8).**
      재현용 임시 카드 `personas/zz_{no_ckpt,no_ref,partial_tone}.yaml` 유지 중(gitignore) —
      E8 재확인에 썼고, **E6-2(preflight) 검증까지 재활용한 뒤** `rm personas/zz_*.yaml`.

## E. 데몬 기동 정상화 — 진행 중 (2026.07.19 시작, A·B보다 우선)

`--voice` 부팅이 어떤 카드로도 죽던 버그에서 출발한 묶음. **E1·E2·E4·E3·E6·E7·E8 머지 + A5 실기 통과 —
남은 건 E5(별도 검토 항목)뿐.** E6(대기 화면 런처)은 PR 4개(#29·#30·#31·#32)로 완결 —
클론 → setup → 엔진 클릭 한 번으로 데몬 기동까지 이어진다.

- [x] **E1. 벤더 해석을 카드 번들로 이관** — **머지 완료(PR #24)**.
      config 기본 supertonic + 카드 gptsovits kwarg 무조건 주입 → `SupertonicMouth(gpt_ckpt=…)`
      TypeError. 기본 카드 navi.yaml도 해당돼 **보편적 실패**였다. `--mouth` 불요.
      `os._exit(0)`의 traceback 은폐도 함께 수정(실패 시 exit 1). 241 tests green.
- [x] **E2. 표준 실행 스크립트 `scripts/run_navi.ps1`** — **머지 완료(PR #25)**. venv 선택·필수
      인자·cwd 고정을 한 곳에. 무인자 = 음성 + 웨이크워드 + Claude brain. GUI 대기 화면 안내도 정정.
      코드리뷰 반영: gui를 API 키 검사에서 제외 / stop은 있는 venv 사용 / 환경변수 키 인정 /
      소수점 로케일 / 자동 변수 섀도잉. **다음은 E4 → E3.**
- [x] **E4. 카드 지정 자산(ckpt·레퍼런스 wav) 존재 검사** — **머지 완료(PR #26)**. 카드가 가리키는
      파일이 없을 때 torch의 날것 에러·첫 발화 폭사 대신 읽을 수 있는 에러로. 검사는 전부
      **상태 변경 이전**(set_weights의 ckpt 대입 전 / _ensure_engine의 chdir·env 오염 전 /
      swap_persona의 set_card 전) — "실패하면 아무것도 안 바뀜"이 성립한다. `persona.missing_assets()`가
      E3의 데이터 소스(파일 시스템만 봄 — 엔진·torch 불요). 빈 ckpt=base 의도라 통과, 부팅 시
      wav 부재는 warning만(E1의 "카드 하나가 데몬을 벽돌로" 재발 방지). 253 tests green.
- [x] **E3. 페르소나 전환 가능 여부 게이팅(GUI 비활성화)** — **머지 완료(PR #27)**. 차단 조건 4개
      (①벤더 불일치 ②ckpt 부재 ③voice 섹션 없음 ④-a 기본 톤 wav 부재 / ④-b는 그 칩만) 확정대로
      구현. **①③이 여태 뚫려 있었다** — 둘 다 `vendor_voice=None`으로 귀결돼 E4 검사를 통과했고,
      `test_persona_swap_without_voice_section_keeps_voice`가 그 반쪽 교체를 **계약으로 박아두고
      있어** 새 결정에 맞게 뒤집었다. `SwapRuntime.availability()` 하나로 조회(`/personas`의
      `available`·`reason`)와 실행(422)이 같은 판정을 쓴다 — GUI 회색은 안내, 방어는 데몬 소유.
      사유엔 `-Persona` 재기동 해법 포함. 259 tests green. 설계 기록 → [gui.md](./design/gui.md) PR② 개정.
      **툴팁·회색 렌더링 실기 미확인 → A5.**
- [x] **E6. GUI 대기 화면에서 데몬 분리 기동(실행 버튼)** — **E6-1~4 머지 완료(PR #29·#30·#31·#32).**
      클론 → setup → 엔진 클릭 한 번으로 데몬 기동까지 이어진다.
      상세 → [gui.md](./design/gui.md) "E6 — 클론 가능성을 고려한 실행 버튼".
      **코드로 재확인된 사실 3개:** ① 무인자 실행(voice+wakeword+anthropic)은 유지보수자 전용 —
      프레시 클론은 즉사 ② **데몬엔 stdin 입력 경로가 없다** — 마이크·STT는 `if args.wakeword:`
      안에서만 생성([daemon.py:642](../navi/daemon.py:642)), `console()`은 출력 전용 버스 구독자라
      웨이크워드 없는 기동은 대화가 아니라 점검용 골격(→ D17) ③ **웨이크워드 모델이 없으면 데몬은
      죽는다**([daemon.py:647-651](../navi/daemon.py:647) print 후 return) — detached+DEVNULL이면 그
      print가 사라져 GUI 무한 대기. `config.yaml:45` 주석은 stale.
      **확정 설계:** 축은 **엔진 하나**(`gptsovits`/`supertonic`/`목소리 없이(점검용)`) — 부팅에서
      되돌릴 수 없는 유일한 선택이 엔진이라서(톤·페르소나는 런타임 교체 가능). mode 축 소멸.
      **`-Mouth` 금지, `-Persona`로 전달** — `--mouth`는 [config.py:276](../navi/config.py:276)에서
      카드 해석을 건너뛰어 "나비 인격 + 아리스 목소리"(E3가 막은 반쪽 정체성)를 부팅 시점에
      되살린다. preflight가 `엔진 → 부팅 가능한 카드`를 매핑한다.
      **부품 4개(번호 순서 = 구현 순서. 위 최상위 묶음 A~E와 헷갈리지 않게 `E6-n`으로 쓴다):**
      **E6-1** 웨이크워드 번들(`navi_ko.onnx` 164,989 B, 자체 학습이라 라이선스 무관 →
      `assets/wakeword/`로 커밋. 웨이크워드는 제품 정체성 — "하이 빅스비" 위상. 영어 폴백·
      `ready` early-return 수정이 불필요해짐. **gitignore 예외는 불필요** — `assets/`는 무시
      목록에 없다) · **E6-2** `python -m navi.preflight [--json]`
      (파일 시스템·환경변수만 읽는 판정 — `select_vendor`·`missing_assets`·`WakeWordConfig.ready`
      재사용 + venv·brain키 추가. **환경·모델 doctor 겸용**: 설치 환경과 모델 자산이 갖춰졌는지
      보는 진단) · **E6-3** `config.local.yaml` 오버레이(deep merge, gitignore) — 층위
      CLI > local > base > daemon 기본. 첫 실사용값 `ear.energy_vad_threshold`(마이크→STT 게이트).
      **0=미지정** 취급(임계 0은 발화 끝점을 못 잡아 시스템을 망가뜨림).
      `wakeword.vad_threshold`와 다른 손잡이임을 명시. `config.local.yaml.example` 커밋 자산 ·
      **E6-4** `_Api.launch(engine)` detached+DEVNULL + `wait_for_daemon` 타임아웃 ~90s +
      `logs/navi.log` 안내.
      **클론 경로 완결:** clone → `setup_voice_env.ps1` → supertonic 음성 + "나비야". 남는 장벽은
      `.venv-voice` 하나. **덤:** 기존 `/shutdown` 활용 → 끄기→대기화면→다른 엔진→실행으로
      "재시작 버튼" 없이 엔진 전환.
      **구현 순서: E6-1 → E6-2 → E6-3 → E6-4** (E6-1이 가장 작고 독립적).
      **E6-1 완료(PR #29, 2026.07.20)** — 262 tests green + 클론 시뮬 + 실기("나비야" 감지) 통과.
      **E6-2 구현 완료(2026.07.20, `feat/preflight`)** — 273 tests green. `python -m navi.preflight
      [--json]`. **핵심 발견: 부팅 판정 ≠ 교체 판정** — 레퍼런스 wav 부재는 E3 `availability()`에선
      차단이지만 부팅에선 warning만이고 데몬은 뜬다 → preflight는 **차단(blockers)과 경고(warnings)를
      분리**한다(그 구분이 이 모듈의 정확성). 엔진 매핑은 계산하지 않고 `load_config(persona_card=)`가
      해석한 것을 그대로 쓴다(데몬 부팅과 동일 경로). base 가중치 경로는
      `mouth.gptsovits.missing_base_ckpts()`로 추출해 엔진과 공유.
      **실기 대조 통과** — `zz_no_ref`(판정 O+경고)는 경고 찍고 **정상 부팅**,
      `zz_no_ckpt`(판정 X)는 지목한 그 파일로 `FileNotFoundError`+종료 1. 판정=현실 확인.
      **E6-3 완료(PR #31, 2026.07.21)** — `config.local.yaml` 오버레이. 머신 전용값(마이크 VAD 50)을
      커밋 파일에서 분리. 284 tests + 백그라운드 데몬 로그로 층위(CLI>config) 실증.
      **E6-4 구현 완료(2026.07.21, `feat/gui-launcher`)** — 대기 화면을 런처로. 292 tests green.
      **★ 플래그 발견:** 설계의 `DETACHED_PROCESS`는 실물 실패 — 콘솔을 없애 run_navi.ps1의
      `Write-Host`가 죽어 데몬이 안 떴다. `CREATE_NO_WINDOW`로 교체(gui.md 정정). 헤드리스 검증:
      브리지 preflight in-process · argv 유닛 · 텍스트 데몬 기동 2초 · 부모 종료 후 데몬 생존 ·
      텍스트 데몬이 index.html 서빙. UI 상태 전이는 브라우저 mock. **창→클릭→시각 전환만 사용자 실기.**
      **양보 불가:** GUI가 데몬을 소유 금지(`CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, DEVNULL,
      Popen 즉시 폐기 — `wait()`·파이프 금지) / **새 폴링 추가 금지**(기존 `wait_for_daemon`에 데드라인만
      추가) / venv·인자 지식을 GUI에 두지 않는다 / 중복 클릭은 `acquire_pidfile`이 거부.
      비목표: 인자 선택 UI. (~~정지 버튼~~ — 2026.07.21 뒤집음: 런처로 띄우면 숨은 콘솔이라
      끌 방법이 `-Mode stop`뿐이라 "터미널 불필요" 가치가 깨졌다. index.html 헤더에 종료 버튼
      추가 → `POST /shutdown` + 한 번 확인 → `return_to_launcher`로 런처 복귀. 死者 되튀기는
      복귀 폴러가 완전 종료 대기로 방지. 재시작 버튼은 여전히 안 만듦(종료+런처가 겸함).)
- [x] **E8. GUI 표시 결함 2건 (360px 창을 못 견딤)** — **머지 완료(PR #28)**. A5 실기에서
      관측(2026.07.19). 게이팅 로직은 정상이고 **보여주는 쪽만** 문제였다. 커밋 `5b00a07`(토스트
      잘림·드롭다운 넘침) + `8c62e6f`(페르소나 선택 시 항상 메뉴 닫기).
      임시 카드 `zz_*.yaml`은 **지우지 않는다** — E6-2(preflight) 검증에 재활용.
      ① **토스트 잘림** — 사유에 해법까지 담기로 한 게 E3 결정인데(`-Persona`로 재기동) 창이
      360px 고정이라 한 줄에 안 들어가 **해법이 잘려 나간다**. 툴팁에 해법을 넣은 의미가
      사라지므로 이건 표시 버그가 아니라 결정의 훼손이다. → 여러 줄 허용 + 폭·지속시간 재조정.
      ② **페르소나 드롭다운 넘침** — 카드 8장에서 목록이 창 밖으로 밀린다. 임시 카드 탓이지만
      실사용에서도 페르소나가 늘면 재발 → `max-height` + 스크롤.
      둘 다 CSS 수준이라 `fix(gui)` 한 덩어리. 재확인은 A5의 임시 카드가 남아 있는 동안이 싸다.
- [x] **E7. 벤더 지식 분산 정리** — **머지 완료(PR #33, 2026.07.22)**. PR #24 코드리뷰(2026.07.19)에서
      나온 구조 지적 3건. 셋 다 뿌리가 같다: **"이 벤더가 무슨 kwarg를 받는가"라는 지식이 여러 층에 흩어져 있었다.**
      ① `"gptsovits는 특별하다"`가 세 곳에 각각 인코딩 — [voice.py:40](../navi/persona/voice.py:40)
      `_PATH_VOICE_ID_VENDORS`, [voice.py:43](../navi/persona/voice.py:43) `_CKPT_VENDORS`,
      [config.py:159](../navi/config.py:159) `if vendor == "gptsovits"`. 두 번째 ckpt 벤더를 추가할 때
      하나를 빠뜨리면 **부팅은 되는데 음색만 조용히 틀린** 상태가 된다.
      ② mouth 어댑터 생성자 시그니처 지식이 persona 모듈에 산다 — 그 지식의 자연스러운 주인은
      `navi/mouth/`(벤더별 kwarg 레지스트리)다. 세 번째 벤더가 고유 kwarg를 들고 오면 또 특수 케이스를
      추가해야 하고 일반화되지 않는다.
      ③ `create_mouth` 자체는 여전히 무방비 — `persona.mouth_options`를 안 거치는 호출자(테스트·스크립트·
      향후 SwapRuntime 경로)가 옵션을 직접 조립하면 동일 TypeError가 재발한다. 이 PR의
      `test_supertonic_rejects_gptsovits_kwargs`가 그 무방비함을 **의도된 계약으로 고정**해뒀다.
      → 해법 방향: 벤더별 kwarg 스키마를 mouth 층에 한 곳으로 모으고 persona/config는 그걸 참조만.
      **E3·E4보다 급하지 않다**(현재 벤더 2개에선 실해 없음). 세 번째 TTS 벤더를 붙일 때가 실질 기한.
- [x] **E5. 언어를 페르소나 속성으로 — 완료(2026.08.28)** — 지금 `gen_lang`·`ref_lang`이 `voice.<vendor>`
      안에 있어 **voice 섹션 없는 카드는 자기 언어를 선언할 방법이 없다**. example_kr은 한국어
      페르소나인데 그 사실이 카드 어디에도 없어서 코드가 판단할 데이터가 아예 없다(E3 ③을
      "언어 판단 불가"가 아닌 다른 근거로 세운 이유). 언어는 가중치의 속성이라기보다
      **"이 캐릭터가 무슨 말을 쓰는가"**라 페르소나 층에 가깝다.

      **방향 확정(2026.08.28, 사용자 확인) — 카드 최상위 `language` 단일 출처.**
      - **실해가 왔다.** D13 재료가 한국어 고정이라(feed.md §3.3) 선제 발화에서 그 한국어성이
        카드의 언어 지시를 압도한다. 실측: `example_jp`가 3회 중 2회 한국어로 답했다(반응
        턴은 멀쩡). **일본어 페르소나가 한국어를 뱉으면 `ref_lang`과 안 맞아 G2P가 깨진다.**
        PR3(#47)에 보편 문구("네가 늘 쓰는 언어로")로 임시 방편을 넣어 8/8 통과했지만,
        그건 **모델이 카드에서 추론**해야 하는 것이라 근본 해법이 아니다.
      - **보류 사유였던 D3 충돌은 없었다.** 전 카드가 `ref_lang == gen_lang`이고
        [CLAUDE.md](../CLAUDE.md)가 *"발화 언어는 페르소나(레퍼런스 음성)를 따른다"*고
        원칙으로 못 박고 있다 — **충돌이 아니라 원래 같은 값**이다. 한 몸이니 출처를 하나로
        올리는 게 오히려 그 규칙을 강제한다(지금은 통일이 우연히 유지되고, 한쪽만 고쳐도
        아무도 안 막는다).
      - **같은 사실이 이미 세 곳에서 필요하다:** TTS 합성 언어([gptsovits.py](../navi/mouth/gptsovits.py)
        `text_lang`) · STT 인식 언어([daemon.py:776](../navi/daemon.py:776) — **없으면 ko 폴백이라
        나비는 이미 폴백으로 살고 있다**) · 선제 발화 생성 언어(신규). 셋이 한 출처를 봐야 한다.
      - **설계:** 카드 최상위 `language`(기본 `ko`) → 발화·STT·TTS의 단일 출처.
        `voice.<vendor>`의 `ref_lang`/`gen_lang`은 **어댑터 인자로 남되 카드에선 생략이 기본**
        (미지정 시 `language` 상속). 교차언어가 정말 필요한 예외 카드만 명시적으로 덮어쓰고,
        그때는 원칙에서 벗어난다는 게 눈에 보인다.
      - **범위:** 카드 스키마 + `CharacterCard` + `daemon.py` STT 결정 + `runtime.py` 핫스왑 +
        `conductor.py` 프레임을 명시형("답은 {language}로 해")으로 교체(PR3의 임시 문구 대체).
      - **구현 완료.** `CharacterCard.language` **필수 필드**(기본값 없음 — 기본을 두면 "미선언"
        상태가 남고 그게 폴백 분기와 "빈 값 = 현재 언어 유지" 계약 사이의 모호함을 되살린다).
        카드 8장 + 테스트 픽스처 5곳 명시. `voice.<vendor>`의 `ref_lang`/`gen_lang`은 미지정 시
        `language` 상속(명시하면 그쪽이 이긴다 — 교차언어 예외가 눈에 보이는 자리).
        `daemon.py` STT 폴백 제거, `conductor.py` 프레임을 명시형("답은 일본어로 해")으로 교체.
        실측: 카드 4종 12건 **전부 카드 언어와 일치**(이탈하던 example_jp 3회 반복 포함).

## B. Phase 3 본류 — 순서 4 튜닝 → 순서 5

- [x] **B1. 조건 산식 재구상(변동확률)** — **완료(2026.07.18, `refactor/timing-hazard`, 커밋
      `7f4ac59`).** `should_initiate`를 고정 간격 bool에서 tick 기반 hazard(시간 경과에 따라
      발화 확률↑)로 교체. 대상: [navi/heartbeat/timing.py](../navi/heartbeat/timing.py).
- [ ] **B2. interaction_log 축적 → 가중치 튜닝** — 로깅 인프라(`log_interaction`·
      `count_interactions`, [navi/memory/store.py](../navi/memory/store.py))는 있음. B1의 hazard
      산식에 **실데이터를 먹이는 튜닝 자체**가 남음. Phase 3 완료 기준("선제 발화 응답률 > 무시율")은
      로그 없이 닫을 수 없다 — 실사용 기간 축적이 전제라 지금 착수해도 즉시 끝나지 않는다.
- [x] **B3. 감정 태그 → 레퍼런스 전환** — **완료(`feat/mood-reference` #35 + `feat/mood-autolight`
      #39, 실기 검증까지 마침).** 두뇌가 첫 토큰으로 `[mood:key]`를 뱉고 데몬(`peel_mood`)이 흡수해
      그 무드의 톤(레퍼런스)으로 이번 턴만 합성, 본문만 TTS. 태그는 합성·기억·화면에 안 샘
      (`strip_mood_tag`로 full_text 정리). 음색(가중치) 고정, 레퍼런스만 교체(D3). 1차 키
      neutral(필수)·bright·calm — 미지 키·미매칭·wav 부재는 전부 base로 폴백. resolver는
      SwapRuntime 소유(페르소나 교체 자동 반영). **GUI 톤 칩 자동 점등**(gui.md Phase 3-5 항목)도
      착수해 매 턴 두뇌가 고른 톤이 실시간으로 표시된다(`STAGE mood picked` 이벤트, `/voices`
      `voice_id` 노출). **실기 검증 완료(2026.07.23)** — aris 음성 세션 이벤트 로그로 bright/calm
      자동 분기 확증(`今日は本当に疲れた`→calm, 취업 의도 발화→bright). 페르소나 언어와 다른
      언어로 시험할 때를 위한 `--stt-lang` 오버라이드도 함께 추가. 설계 →
      [design/mood_reference.md](./design/mood_reference.md).
- [x] **B4. D13(관심사 피드)** — **완료(PR3 데몬 배선까지, A3 실기 통과 2026.08.30).** 아래는 진행 당시 기록.
      Phase 3 완료 기준 포함,
      **A3(음성 선제 발화 E2E)의 유일한 선행.** 설계 → [design/feed.md](./design/feed.md).
      - **PR1 머지(#41, 2026.07.30)** — `topic_candidate`·`feed_meta` 저장소 + `RssSource` +
        `collect`. 실 피드 실측으로 결함 3건(HTML 범벅·마크다운 머리말·TTL 기준)을 같은 PR에서 수선.
      - **리뷰 7건 → #42·#43·#44 머지(2026.08.24)** — ①정렬 반전 ②naive datetime ③정규식이 정상
        문장 훼손 ④엔티티 미해제 ⑤수집 실패 판정 ⑥이중 unescape ⑦falsy 기본값. 근본 원인 분류와
        검증 방식은 progress.md.
      - **PR2(#45, 2026.08.25, 리뷰 대기)** — ② 대화 콜백(`source='memory'`). 재료를 **중립 진술**로
        확정하며 feed.md §3.4를 정정(§3.3과 충돌). TTL·dedup 창은 생성자 인자라 PR3에서 config로.
      - **PR3 선행 완료(#46, 2026.08.25)** — ①**출처 작화 결정 ⓒ 확정**(카드=경로 / 프레임=금지,
        feed.md §7) ③**`TurnKind.PROACTIVE_CALLBACK`** 추가. 리뷰에서 **프레임에 나비 세계관을
        박은 카드 종속**이 잡혀 되돌렸다 — `conductor.py`는 모든 카드가 공유하는 코드다.
        자발 출처 언급도 금지(사용자 판단 — 어색하고 발화만 길어진다).
      - **다음 = PR3 본체.** 남은 선행은 ②`create_brain(config, *, vendor=None)` 하나.
        **데몬↔Feed 통합 지점을 가장 먼저 실행할 것** — 리뷰 ②(naive datetime)가 정확히 그
        경계였고 아직 한 번도 실행된 적이 없다.
- [ ] **B5. D11(스케줄 동기화)** — 캘린더 API vs 컴패니언 앱. GUI가 이미 있어 후자로 기울 수 있음.
- [ ] **B6. 두뇌 벤더 결정** — **하네스 재측정(2026.12.07, progress.md 최상단):** Haiku 4.5는 괄호 주입을 5/5
      따르고 질문끝 4/25, Haiku 5.5는 출처 경로("집 기기들 사이로 흘러들어왔어") 4/30·AI 대신 "정령" 5/10,
      Sonnet 5.5는 규칙 위반이 가장 적다. **다만 5.5 둘은 사고(thinking)가 기본으로 켜져 첫 토큰이 1.7s·2.9s**
      (Haiku 4.5 0.55s) — 어댑터가 thinking·effort를 안 보낸다. **→ 모델별 요청 옵션을 열고 재측정(같은 날):**
      Sonnet 5.5 effort low는 규칙을 그대로 지키며 첫 토큰 0.81s, Haiku 5.5 사고 끔은 0.71s지만 AI 인정 0/5·
      위기 도움 권유 2/5(effort low도 비슷). **남은 것: 서버 모드 BYOK 여부와 함께 기본 모델·지원 목록을 정한다.** 아래는 2026.08.30의 첫 측정.
      같은 재료 4건에 두뇌만 바꿔 실측:

      | 두뇌 | 고유명사 | 자발 출처언급 | 질문끝 | 길이 |
      | :-- | :-- | :-- | :-- | :-- |
      | sonnet-5 | 4/4 | 0/4 | 0/4 | 68~104자 |
      | gemini-3-flash | 4/4 | 0/4 | 0/4 | 59~101자 |
      | **haiku-4.5** | 4/4 | **2/4 위반** | **1/4 위반** | 94~143자 |

      haiku만 "어제 어딘가에서 흘러든" 류로 **없는 시점까지 지어낸다**. 실 데몬(A3)에서도
      재현됐다 — `run_navi.ps1`의 `-Brain anthropic`(=haiku)이 지금 기본이라서다.
      **미검증:** ①**대화 턴 품질** — 위는 선제 발화만 본 표본 4건이고, 두뇌를 바꾸면 대화도
      같이 바뀐다 ②gemini는 무료 티어 **하루 20회** 상한이라 실사용에선 품질이 아니라 가용성
      문제가 된다 ③DeepSeek(v4-flash 입력 $0.44/출력 $1.32, Sonnet의 1/4.5·1/7.6)도 후보지만
      **대화 콜백은 사용자 대화 이력을 보내는 경로**라 관할권이 기술 문제가 아니다(사용자 판단).
      원가는 결정 근거가 못 된다 — 현 사용량 기준 요약기+선제 발화 합쳐 **월 약 $2**다.
      **비교 왕복이 싸졌다(2026.09.01):** 벤더 교체가 "config 편집 → 재기동"에서 **GUI 설정
      팝업 클릭 한 번(재기동 없음)** 으로 바뀌었다. 미검증 ①(대화 턴 품질)은 같은 세션에서
      두뇌만 갈아가며 이어 말해 보는 방식으로 잴 수 있다. 선택은 `setting`에 남는다.

## C. 동결 — 열쇠는 D8 하나

- [ ] **C1. D8(GPU·상시기기) 확보** — E2E 9.8s 중 TTS 합성이 63%(Stage 12 실측). STT·Brain이 0이어도
      "명령 답변 ≤3s" 구조적 불가 → 잔여 속도 작업은 전부 여기로 수렴.
- [ ] **C2. D2(스트리밍 STT 벤더 선정)** — C1 뒤. 한국어 CER 기준 3사 비교.
- [ ] **C3. AEC · barge-in** — C1 뒤.

## D. 백로그 — 건드리지 않음

- **`_run` 스모크 테스트 부재** — 신설 2026.08.30(A3에서 드러남), **절반 해소 2026.08.31**.
  부팅 경로를 타는 테스트가 하나도 없다: 통합 테스트는 `DaemonCore`에 협력자를 **직접 주입**해
  `_run`을 건너뛴다. 그래서 **411 tests green인데 데몬이 부팅에서 즉사**하는 상태가 머지까지
  갔다(`_build_feed`를 `user_id` 정의 앞에서 호출 → `UnboundLocalError`).
  막을 방법 셋 중 **② 린터는 도입했다**(PR #49 — `ruff` F+B. 그 버그를 `F821`로 정적 지목하는
  것을 확인하고 붙였다). 이름 해석으로 잡히는 종류는 이제 막힌다.
  **① 스모크도 붙였다(2026.11.26, [tests/test_boot_smoke.py](../tests/test_boot_smoke.py))** — 커밋된
  config.yaml·카드로 진짜 `_run`을 띄워 `/say` 한 턴 → `/shutdown`. 그 버그를 되살리면 2.8초 만에 실패한다.
  **남은 것:** 음성·웨이크워드·연결 모드 부팅은 안 덮는다(모델·서버가 필요하다).
- [x] **D17(데몬 텍스트 대화 경로)** — **완료(2026.11.19, PR #73).** 1·2단계를 함께 했다 — `RESPONSE`·
  `HEARD` 이벤트, `POST /say`(음성과 같은 경로, 게이트 우회 없음), 본 화면 대화 목록 + 입력창.
  "본 레이아웃 무변경"은 번복(창 460 → 680). 런처 라벨은 "목소리 없이(글로 대화)".
  **남은 것:** 실제 두뇌·음성 모드에서의 실기, 재기동 뒤 대화 목록 복원(지금은 링버퍼 50건뿐).
  상세 → progress.md "GUI — 연결 모드 표시와 대화 목록·입력", architecture.md D17.
- [x] **턴 경로 통합(리팩터) — mouth 옵셔널 파이프라인** — **완료(`refactor/turn-path-unify`).**
  텍스트 모드가 `TurnPipeline`을 우회하던 구조(cli.py·daemon.py의 else 분기가 brain 스트리밍을 맨손
  재구현)를 없앴다. `TurnPipeline.mouth`를 옵셔널로 만들어(None이면 `speak_stream`만 건너뜀) 텍스트·음성이
  `run_turn` 하나를 공유 → mood 정리(`peel_mood`·`strip_mood_tag`)가 양쪽에 걸려 **텍스트 모드 오염이
  구조적으로 사라짐**(실기 대조: 텍스트 CLI 한 턴이 태그 없이 저장, 전엔 `'[mood:calm] ...'`). SwapRuntime은
  `pipeline is None` → `_voice_enabled`(= `has_mouth`)로 판정 전환. `args.voice`의 `os._exit`는 유지(TTS
  로드 게이트). **D17 2단계(`POST /say` 동일 경로)의 선행.** cli UTF-8은 별도 선행 처리(PR #36).
- 웨이크워드 **영어 폴백·`ready` early-return 잠재 함정** — E6 부품 D(모델 커밋)로 실해가 사라져
  강등. 모델을 다시 gitignore로 되돌리면 재소환.
- **GPT-SoVITS 레퍼런스 캐시** — 신설(2026.12.01, 사용자 판단: 나중에). 어댑터가 문장마다
  `inference_webui.get_tts_wav`를 불러 레퍼런스(HuBERT 인코딩)를 매번 다시 처리한다. 실측 **문장당
  ~370ms, 합성의 ~11%**(aris v2, CPU). 첫 오디오도 같은 만큼 줄어든다. 같은 저장소의
  `TTS_infer_pack/TTS.py`에 `prompt_cache`(슬롯 1개)가 있어 그쪽으로 옮기는 게 정석이다.
  옮기면 가중치 핫스왑·폭주 재시도·shim을 다시 검증해야 한다. D8과 무관하게 지금 CPU에서 할 수 있다.
  상세 → [research/animama_review.md](./research/animama_review.md) §9.
- TTS **엔진** 핫스왑(gptsovits↔타 어댑터): in-process 로드가 sys.path·CWD·env를 전역 오염시켜
  프로세스 내 교체 불가. 엔진은 D3 확정이라 실익 낮음.
- Phase 4(장기기억·사실 충돌·망각) — **D9 친밀도·페르소나 전환은 폐기**(2026.08.31, aliveness §3.3)
- Phase 5(D10 정서 안전·고장 모드·D12 턴테이킹 튜닝)
