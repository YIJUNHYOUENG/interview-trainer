# 작업 기록

추가만 한다. 정정은 새 섹션에 "§N 정정" 으로 적는다.

## 1. 에이전트팀 구성과 1차 검수 (2026-12-07)

### 무엇을
- 에이전트팀을 구성함
  - `.claude/agents/`: analyst, implementer, tester, reviewer, scribe
  - `.claude/skills/team-dev/SKILL.md` (`/team-dev` 스킬)
  - `.claude/settings.json`, `CLAUDE.md`
  - 오늘 처음 만들었고, 이번 검수가 첫 사용
- 검수 대상
  - 브랜치 `fix/interview-stability` (main 미병합, origin/main 대비 8파일): 통합 시험, 코드 리뷰
  - `android/app/src/main/assets/concepts.json` 개념 60개
- 진행 방식: tester ∥ reviewer(코드) ∥ reviewer(개념 ds·algo·os·net·db) ∥ reviewer(개념 lang·web·sec·design·android) 병렬
- 소스는 고치지 않음. 커밋 없음.

### 시험 결과 (tester)
| 항목 | 명령·방법 | 결과 |
|---|---|---|
| 앱 | `gradlew testDebugUnitTest compileDebugKotlin` | BUILD SUCCESSFUL, 실패 0 |
| 서버 단위 | 신규 `server/tests/test_stt.py`, `server/tests/test_main_flow.py` (unittest, pytest 미설치) | 40개 PASS (메인 세션이 재실행해 확인) |
| 서버 API 흐름 | 가짜 응답 모드(TRAINER_FAKE=1) | 아래 항목 전부 PASS |

가짜 응답 모드 API 흐름 (전부 PASS)
- /health → /interview/start (주제 2, 꼬리 1) → /answer 4회 (followup → next → followup → end)
- 같은 turn 재전송 시 같은 결과
- 끝난 면접에 답변 시 409
- /finish 2회 호출 시 같은 리포트
- 없는 세션 404
- 빈 답변 422
- turn 어긋남 409
- 답변 없이 finish 409
- 4바이트 녹음 422

### 코드 리뷰 결론
- 합쳐도 됨. 🔴 0.
- 🟠 `InterviewActivity.kt:471`: 리포트 요청이 앱에서 시간 초과됐는데 서버는 리포트를 이미 만든 경우, [나중에] 가 입력창을 다시 열고 답변을 보내면 409. [종료] 를 다시 누르면 저장된 리포트가 나와 복구는 됨. (메인 세션 확인)
- 🟡 `main.py:309-311`: 시간 초과 뒤 고친 답변을 같은 turn 으로 재전송하면 첫 답변 기준 결과가 옴 (드문 경로)
- 🟡 `main.py:237-239`: voice_transcribe 가 session_lock 없이 상태를 씀. 앱이 busy 로 막아 정상 사용에서는 안 생김
- 🟡 `InterviewActivity` 다이얼로그 문구 하드코딩 (기존 코드도 같은 방식)
- ❓ `stt.py:150-155`: 노이즈 구간 필터가 작은 목소리를 버리는지 실녹음 확인 필요
- ❓ `WavRecorder.kt:44-45`: VOICE_RECOGNITION 이 무음인 기기에서 대체 여부

### 개념 검수 (60개, 퀴즈 180개)
- 구조 문제 없음 (id 중복·빈 필드·정답 인덱스 이탈 없음). 퀴즈 정답 표시 오류 없음.

메인 세션이 원문으로 확인한 것
- 🔴 os-4 explanation 마지막 문장 "안전 상태라고 해서 데드락이 반드시 없는 것이 아니라…": 안전 상태면 데드락 없음이 맞음
- 🟡 sec-4 explanation 문단 구분이 실제 줄바꿈이 아니라 글자 `\n\n` (화면에 그대로 보일 수 있음)
- 🟡 web-4 quizzes[1] 해설 "첫 번째 오답은 Stampede": 실제로는 세 번째 보기
- 🟡 web-6 explanation 스케일 아웃 "이론상 확장 한계가 낮고": 뜻이 반대
- 🟡 db-1 "최左단 접두사 원칙" 한자 오타
- 🟡 algo-1 quizzes[0] 오답 보기 "O(n²+n)으로 표기" 도 수학적으로 틀리지 않아 이의 소지
- 🟡 net-2 "웹은 TCP" 단정: HTTP/3(QUIC, UDP)와 어긋남

(확인필요) 메인 세션 미확인
- web-2 / sec-6 면접 질문 중복
- db-2 / db-3 퀴즈 시나리오 중복
- android-6 resolveActivity 와 Android 11 패키지 가시성(`<queries>`)
- lang-1 static 변수 저장 위치 표현

### 하지 못한 시험
- 실제 Whisper 인식
- 실제 claude 호출
- /voice/* 정상 경로
- 앱 화면 (에뮬레이터 필요)
