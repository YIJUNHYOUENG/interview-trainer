# 진행 상태 (2026-12-07 기준)

## 지금 상태
- 작업 브랜치: `fix/interview-stability`. main 미병합 (origin/main 대비 8파일)
- 1차 검수 결과: 코드 리뷰 합쳐도 됨 (🔴 0), 앱 빌드·단위 테스트 통과, 서버 단위 테스트 40개 PASS, 가짜 응답 모드 API 흐름 PASS
- 에이전트팀 도입: `.claude/agents/`, `/team-dev` 스킬, `.claude/settings.json`, `CLAUDE.md`. 이번 검수가 첫 사용
- 개념 `concepts.json` 60개 검수 완료. 구조 문제 없음, 내용 오류는 아래 할 일에 정리
- 상세: `docs/dev/LOG.md` §1

## 다음 할 일
- [x] 에이전트팀 구성 (2026-12-07)
- [x] 1차 검수: 브랜치 통합 시험·코드 리뷰, 개념 60개 (2026-12-07)
- [ ] 개념 콘텐츠 수정 (담당 gigeon, DESIGN 8장 역할 분담 합의)
  - [ ] os-4 explanation 마지막 문장: 안전 상태면 데드락 없음이 맞음 (🔴)
  - [ ] sec-4 explanation 글자 `\n\n` 을 실제 줄바꿈으로
  - [ ] web-4 quizzes[1] 해설 "첫 번째 오답" → 실제 순서에 맞게
  - [ ] web-6 스케일 아웃 "이론상 확장 한계가 낮고" 뜻 반대
  - [ ] db-1 "최左단" 한자 오타
  - [ ] algo-1 quizzes[0] 오답 보기 "O(n²+n)" 이의 소지
  - [ ] net-2 "웹은 TCP" 단정 (HTTP/3 은 QUIC, UDP)
  - [ ] (확인필요) web-2/sec-6 질문 중복, db-2/db-3 퀴즈 시나리오 중복, android-6 resolveActivity 와 `<queries>`, lang-1 static 변수 저장 위치 표현
- [ ] 🟠 리포트 요청 실패 뒤 입력창 처리 여부 결정 (아래 알려진 문제)
- [ ] 에뮬레이터 확인
  - [ ] 뒤로가기 확인 창
  - [ ] 응답 대기 중 종료
  - [ ] 전송 실패 시 텍스트 복원, 말풍선 중복 없음
  - [ ] 서버 꺼짐 / 지연 안내 구분
  - [ ] 리포트 실패 창
  - [ ] 실제 목소리 녹음, 작은 소리, 무음
  - [ ] 2분 30초 녹음
- [ ] `fix/interview-stability` 를 팀원 검토 후 main 병합
- [ ] 시연 영상

## 알려진 문제
- 🟠 `InterviewActivity.kt:471`: 리포트 요청이 앱에서 시간 초과됐는데 서버는 리포트를 이미 만든 경우, [나중에] 가 입력창을 다시 열고 답변을 보내면 409. [종료] 를 다시 누르면 저장된 리포트가 나와 복구는 됨
- 🟡 `main.py:309-311`: 시간 초과 뒤 고친 답변을 같은 turn 으로 재전송하면 첫 답변 기준 결과가 옴 (드문 경로)
- 🟡 `main.py:237-239`: voice_transcribe 가 session_lock 없이 상태를 씀 (앱이 busy 로 막아 정상 사용에서는 안 생김)
- 🟡 `InterviewActivity` 다이얼로그 문구 하드코딩 (기존 코드도 같은 방식)
- ❓ `stt.py:150-155`: 노이즈 구간 필터가 작은 목소리를 버리는지 실녹음 확인 필요
- ❓ `WavRecorder.kt:44-45`: VOICE_RECOGNITION 무음 기기 대체 여부
- 시험 못 한 것: 실제 Whisper 인식, 실제 claude 호출, /voice/* 정상 경로, 앱 화면

## 하지 말 것
- main 에 직접 커밋
- 테스트에 진짜 claude 호출
- 같이 쓰는 파일 무단 수정
