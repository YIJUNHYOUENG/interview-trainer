# 개발자 면접 트레이너

Android 앱(`android/`, Kotlin + XML, Room)과 PC 서버(`server/`, FastAPI + claude CLI + faster-whisper). 앱은 PC 서버만 호출한다.

## 먼저 읽을 것
- 설계: `docs/DESIGN.md` (4장 기능, 6장 데이터, 7장 API, 8장 역할·Git 규칙)
- 화면: `docs/SCREENS.md`
- 진행 상태: `docs/dev/STATUS.md` (있으면). `docs/dev/LOG.md` 는 통독하지 말고 필요한 절만

## 작업 방식
- 기능 수정·추가는 `/team-dev` 스킬로: analyst → (승인) → implementer → tester ∥ reviewer → scribe
- 에이전트 정의: `.claude/agents/`
- 작업 전 `git fetch` 로 팀원 커밋과 겹치는지 확인
- 각자 브랜치에서 작업, 상대가 검토한 뒤 `main` 에 합친다. 커밋·push 는 사람이 정한다

## 실행
- 서버: `server\run.bat` (진짜), `server\run_fake.bat` (가짜 응답, claude 없이 시험)
- 확인: http://localhost:8787/health
- 앱 빌드: `cd android; $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"; .\gradlew.bat assembleDebug`
- 앱 단위 테스트: 같은 위치에서 `.\gradlew.bat testDebugUnitTest`
