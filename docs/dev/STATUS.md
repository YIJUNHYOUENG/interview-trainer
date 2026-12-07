# 진행 상태 (2026-12-07 기준)

## 지금 상태
- 작업 브랜치: `fix/interview-stability`. main 미병합 (origin/main 대비 8파일)
- 1차 검수: 코드 리뷰 합쳐도 됨 (🔴 0), 앱 빌드·단위 테스트 통과, 서버 단위 테스트 40개 PASS, 가짜 응답 모드 API 흐름 PASS
- 2차 검증(전체 코드 + 진짜 서버·에뮬레이터 실사용): 핵심 흐름 전부 정상. 새 🔴 1건(면접용 claude 작업 폴더) 발견, 같은 날 수정·재확인 (§3)
  - 진짜 서버: claude CLI sonnet, faster-whisper medium. 에뮬레이터: Pixel_8 API 37
  - 정상 확인: 혼합 면접 API, 음성 인식·지표·리포트, GitHub 분석, 앱 홈·퀴즈·면접·리포트·히스토리
- 에이전트팀 도입: `.claude/agents/`, `/team-dev` 스킬, `.claude/settings.json`, `CLAUDE.md`
- 개념 `concepts.json` 60개 검수 완료. 구조 문제 없음, 내용 오류는 아래 할 일에 정리
- 상세: `docs/dev/LOG.md` §1(1차), §2(2차), §3(작업 폴더 수정)

## 다음 할 일
- [x] 에이전트팀 구성 (2026-12-07)
- [x] 1차 검수: 브랜치 통합 시험·코드 리뷰, 개념 60개 (2026-12-07)
- [x] 2차 검증: 전체 코드 리뷰 + 실서버 실사용 (2026-12-07)
- [x] 🔴 면접용 claude 작업 폴더를 레포 밖으로 (CLAUDE.md 섞임) (2026-12-07, LOG §3)
- [ ] 수정 후보 (2차 검증에서 확인된 것)
  - [ ] 🟠 면접 상태 복원: `InterviewActivity.kt` onSaveInstanceState 추가 (다크모드·글꼴 변경·프로세스 종료 뒤 복원 시 면접이 사라짐)
  - [ ] 🟡 `net/ApiClient.kt:73` JSONException 을 ApiException 으로 감싸기 (잘못된 서버 주소에서 앱 종료)
  - [ ] 🟡 `server/repo_ai.py:38-41` PC_PATH_RE 가 `https://` 의 `s:/` 에 걸림
  - [ ] 🟡 `concept/LearningRepository.kt:152-155` 자정 넘겨 푼 퀴즈 답 저장 안 됨
- [ ] 개념 콘텐츠 수정 (담당 gigeon, DESIGN 8장 역할 분담 합의)
  - [ ] os-4 explanation 마지막 문장: 안전 상태면 데드락 없음이 맞음 (🔴)
  - [ ] sec-4 explanation 글자 `\n\n` 을 실제 줄바꿈으로 (에뮬레이터 화면에서 확인됨)
  - [ ] web-4 quizzes[1] 해설 "첫 번째 오답" → 실제 순서에 맞게
  - [ ] web-6 스케일 아웃 "이론상 확장 한계가 낮고" 뜻 반대
  - [ ] db-1 "최左단" 한자 오타
  - [ ] algo-1 quizzes[0] 오답 보기 "O(n²+n)" 이의 소지
  - [ ] net-2 "웹은 TCP" 단정 (HTTP/3 은 QUIC, UDP)
  - [ ] (확인필요) web-2/sec-6 질문 중복, db-2/db-3 퀴즈 시나리오 중복, android-6 resolveActivity 와 `<queries>`, lang-1 static 변수 저장 위치 표현
- [ ] 🟠 리포트 요청 실패 뒤 입력창 처리 여부 결정 (아래 알려진 문제)
- [ ] 에뮬레이터 확인
  - [x] 홈 서버 연결 표시
  - [x] 오늘의 퀴즈 (오답노트·복습일·홈 숫자)
  - [x] 면접 진행 (별점·코멘트·꼬리질문), 중간 종료, 리포트, 히스토리
  - [x] 면접 설정에서 GitHub 분석 → 첫 질문 반영
  - [ ] 뒤로가기 확인 창
  - [ ] 응답 대기 중 종료
  - [ ] 전송 실패 시 텍스트 복원, 말풍선 중복 없음
  - [ ] 서버 꺼짐 / 지연 안내 구분
  - [ ] 리포트 실패 창
  - [ ] 실제 사람 목소리 녹음, 작은 소리 (합성 음성·무음은 확인됨)
  - [ ] 2분 30초 녹음
  - [ ] 마이크·로컬 네트워크 권한 거절 흐름
  - [ ] 실기기
- [ ] `fix/interview-stability` 를 팀원 검토 후 main 병합
- [ ] 시연 영상

## 알려진 문제
- ~~🔴 `server/claude_ai.py:21`: 면접용 claude 작업 폴더가 레포 안이라 루트 `CLAUDE.md` 를 면접관 AI 가 읽음~~ → 2026-12-07 수정 (LOG §3)
- 🟠 `InterviewActivity.kt`: onSaveInstanceState 없음 (136행). 복원되면 진행 중 면접이 빈 화면이 되고 사라짐
- 🟠 `InterviewActivity.kt:471`: 리포트 요청이 앱에서 시간 초과됐는데 서버는 리포트를 이미 만든 경우, [나중에] 가 입력창을 다시 열고 답변을 보내면 409. [종료] 를 다시 누르면 저장된 리포트가 나와 복구는 됨
- 🟡 `net/ApiClient.kt:73`: 200 응답이 JSON 이 아니면 JSONException 이 감싸지지 않아 호출부에서 앱 종료
- 🟡 `repo_ai.py:38-41`: PC_PATH_RE 가 URL 의 `s:/` 에 걸려 항목 버림 또는 분석 실패
- 🟡 `LearningRepository.kt:152-155`: answerDaily 가 호출 시점 날짜로 세트를 찾음 (자정 넘기면 답 저장 안 됨)
- 🟡 `main.py:309-311`: 시간 초과 뒤 고친 답변을 같은 turn 으로 재전송하면 첫 답변 기준 결과가 옴 (드문 경로)
- 🟡 `main.py:237-239`: voice_transcribe 가 session_lock 없이 상태를 씀 (앱이 busy 로 막아 정상 사용에서는 안 생김)
- 🟡 `InterviewActivity` 다이얼로그 문구 하드코딩 (기존 코드도 같은 방식)
- ❓ `stt.py:150-155`: 노이즈 구간 필터가 작은 목소리를 버리는지 실녹음 확인 필요
- ❓ `WavRecorder.kt:44-45`: VOICE_RECOGNITION 무음 기기 대체 여부
- (확인필요) 앱 (reviewer 지적, 메인 미확인)
  - 로컬 네트워크 권한 거절 시 onResume 마다 재요청 반복 (`BaseActivity.kt:65-86`)
  - 퀴즈 [결과 보기] 연타 시 중복 기록
  - 마이크 권한 거절 후 재요청 없음, startRecording 예외 미처리 (`WavRecorder.kt:103`)
  - fallbackToDestructiveMigration
- (확인필요) 서버 (reviewer 지적, 메인 미확인)
  - repo_ai `--setting-sources user` 로 사용자 설정 영향 (현재 PC 설정엔 Read 허용 규칙 없음)
  - 동시 분석 수 제한 없음
  - 업로드를 메모리에 다 읽은 뒤 크기 검사
  - 타임아웃 시 자식 프로세스만 종료 (Windows 프로세스 트리)
  - AI 응답 타입 방어 부족 (`claude_ai.py:282`, `306-326`)
  - 세션·로그(이력서 포함) 만료 없음
  - 인증 없는 0.0.0.0 바인딩
- 시험 못 한 것: 실제 사람 목소리(에뮬레이터 마이크), 실기기, 권한 거절 흐름

## 하지 말 것
- main 에 직접 커밋
- 테스트에 진짜 claude 호출
- 같이 쓰는 파일 무단 수정
