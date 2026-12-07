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


## 2. 전체 코드 검증과 실사용 검증 (2026-12-07)

### 무엇을
- 앱·서버 전체 코드와 진짜 서버 연동을 한 번 더 확인. 소스 수정 없음
- 진행 방식: reviewer(앱 전체) ∥ reviewer(서버 전체) 병렬 + 메인 세션이 진짜 서버(claude CLI sonnet, faster-whisper medium)와 Pixel_8 에뮬레이터(API 37)로 실사용 검증

### 실사용 검증 결과 (전부 정상)
- API: 혼합 면접(이력서 샘플, 주제 2·꼬리 1)
  - 이력서 기반 질문, 주제·꼬리질문 수 규칙 준수
  - 답변 1회 약 6~8초, 리포트 약 19초, 리포트에 conceptId 연결
- 음성: Windows 합성 음성(16kHz) 16초 답변
  - 인식 19초, 글자 정확
  - 지표 계산: 분당 315음절, 군말 2회, 명료도 0.92, 음량 -21dB
  - 리포트 음성 총평 생성. 무음 녹음은 422 로 마이크 안내
- GitHub 분석: 이 프로젝트 레포 분석 성공 (요약·기술 스택·구조·예상 질문 8개)
- 앱(에뮬레이터, 진짜 서버)
  - 홈에 서버 연결 표시
  - 오늘의 퀴즈 3문제 (2/3), 오답노트 추가·복습일 표시·홈 숫자 반영
  - 면접 설정에서 GitHub 분석 → 첫 질문이 분석 결과에서 나옴
  - 답변 → 별점·코멘트·꼬리질문 1/2, 중간 종료 → 리포트 45점, 히스토리 1회

### 메인 세션이 확인한 새 문제
- 🔴 `server/claude_ai.py:21`: 면접용 claude 작업 폴더가 레포 안(`server/claude_work`). §1 에서 추가한 레포 루트 `CLAUDE.md` 를 면접관 AI 가 읽음 (같은 플래그로 claude 를 실행해 확인). 개발용 지침이 면접 프롬프트에 섞임. 조치안: 작업 폴더를 레포 밖(임시 폴더)으로
- 🟡 `server/repo_ai.py:38-41`: PC_PATH_RE 가 `https://` 의 `s:/` 에 걸림. 분석 결과에 URL 이 있으면 항목이 버려지고, 요약이면 분석 실패
- 🟡 `concepts.json` sec-4 의 `\n\n` 이 에뮬레이터 개념 화면에 글자 그대로 보임 (§1 항목 확인됨)
- 🟠 `InterviewActivity.kt`: onSaveInstanceState 없음 (136행은 savedInstanceState == null 일 때만 시작). 다크모드 전환·글꼴 변경·프로세스 종료 후 복원되면 진행 중 면접이 빈 화면이 되고 사라짐
- 🟡 `net/ApiClient.kt:73`: 200 응답이 JSON 이 아니면 JSONException 이 ApiException 으로 감싸지지 않음. 호출부(InterviewSettingsActivity 분석·폴링·이력서)가 ApiException 만 잡아 앱 종료. 서버 주소를 다른 웹서버로 잘못 넣으면 재현
- 🟡 `concept/LearningRepository.kt:152-155`: answerDaily 가 호출 시점 날짜로 세트를 찾아, 자정을 넘겨 풀면 답이 저장 안 됨

### reviewer 지적 중 메인 미확인 (확인필요)
- (확인필요) 앱: 로컬 네트워크 권한 거절 시 onResume 마다 재요청 반복 (`BaseActivity.kt:65-86`)
- (확인필요) 앱: 퀴즈 [결과 보기] 연타 시 중복 기록
- (확인필요) 앱: 마이크 권한 거절 후 재요청 없음, startRecording 예외 미처리 (`WavRecorder.kt:103`)
- (확인필요) 앱: fallbackToDestructiveMigration
- (확인필요) 서버: repo_ai `--setting-sources user` 로 사용자 설정 영향. 현재 PC 사용자 설정엔 Read 허용 규칙 없음 (메인 확인). 프로젝트 CLAUDE.md 는 안 읽음 (§3 확인)
- (확인필요) 서버: 동시 분석 수 제한 없음
- (확인필요) 서버: 업로드를 메모리에 다 읽은 뒤 크기 검사
- (확인필요) 서버: 타임아웃 시 자식 프로세스만 종료 (Windows 프로세스 트리)
- (확인필요) 서버: AI 응답 타입 방어 부족 (`claude_ai.py:282`, `306-326`)
- (확인필요) 서버: 세션·로그(이력서 포함) 만료 없음
- (확인필요) 서버: 인증 없는 0.0.0.0 바인딩

### 하지 못한 시험
- 실제 사람 목소리 (에뮬레이터 마이크)
- 실기기
- 권한 거절 흐름

## 3. 면접용 claude 작업 폴더를 레포 밖으로 (2026-12-07)

§2 의 🔴 조치.

### 바꾼 것
- `server/claude_ai.py`: `WORK_DIR` 를 `server/claude_work` 에서 임시 폴더의 `interview-trainer-claude` 로. 환경변수 `TRAINER_CLAUDE_DIR` 로 바꿀 수 있음. `mkdir(parents=True)`
- `docs/DESIGN.md` 3장, `server/README.md`: 작업 폴더 설명 갱신

### 확인
- 서버 단위 테스트 40개 PASS
- `call_claude` 로 직접 물어봄: 새 폴더에서는 CLAUDE.md 내용이 안 보임(sees=false). 같은 시험을 옛 폴더(`TRAINER_CLAUDE_DIR=server/claude_work`)로 돌리면 CLAUDE.md 를 인용함(sees=true). 시험 자체가 누출을 잡아낸다는 대조 확인
- GitHub 분석(`repo_ai.py`)은 클론 폴더가 레포 안(`server/repos`)이지만 `--setting-sources user` 라 프로젝트 CLAUDE.md 를 안 읽음 (같은 플래그로 `server/repos` 아래에서 실행해 확인). 수정 불필요

### 참고
- 수정 전에 시작한 면접은 `--resume` 이 옛 폴더 기준이라 서버를 다시 켜면 이어지지 않음. 서버 재시작 시 진행 중 면접은 원래도 사라지므로 영향 없음
- 옛 `server/claude_work` 폴더는 지워도 됨 (gitignore 대상)
