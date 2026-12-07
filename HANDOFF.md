# 인수인계 (이준형, 2026-12-07)

집 PC에서 이어서 작업하기 위한 메모. 이 파일을 먼저 읽고, 할 일 목록은 `docs/dev/STATUS.md`를 본다.
프로젝트 설명은 `docs/DESIGN.md`(8장에 역할·Git 규칙), 서버 사용법은 `server/README.md`.

## 저장소

- GitHub: https://github.com/YIJUNHYOUENG/interview-trainer
- `main`: 이기건(gigeon)이 구현한 기능 전체. 직접 커밋하지 않는다
- `fix/interview-stability`: 내 작업. main에 아직 안 합침, PR도 아직 안 만듦
  - b38e400 면접 진행 안정성(무음 판정, 중복 답변, 뒤로가기, 리포트 실패 처리)
  - 9c07dd8 음성 인식 개선(작은 소리 보정, 질문·용어 힌트, 에뮬레이터 마이크 안내)
  - 9467557 인수인계 문서(이 파일의 첫 판)
  - a8f87dc 에이전트팀 구성, 1차 검수 기록, 서버 단위 테스트 40개
  - d40bd07 면접용 claude 작업 폴더를 레포 밖으로 옮김, 2차 검증 기록
- Git 규칙(DESIGN 8장): 각자 브랜치에서 작업하고, 상대가 본 뒤 main에 합친다. 작업 전에 항상 `git fetch`로 이기건 커밋과 겹치는지 먼저 본다.

처음 받을 때:

```powershell
git clone https://github.com/YIJUNHYOUENG/interview-trainer.git
cd interview-trainer
git switch fix/interview-stability
```

이미 받아 둔 PC라면:

```powershell
git switch fix/interview-stability
git pull
git fetch origin
git log --oneline HEAD..origin/main
```

마지막 줄에 뭔가 나오면 이기건이 main에 새로 올린 것이다. 내 파일과 겹치는지 보고 시작한다.

## 집 PC 준비

1. Android Studio. `android` 폴더를 연다. `local.properties`(SDK 경로)는 Android Studio가 만든다.
2. Python 3.10 이상
3. Claude Code: `npm install -g @anthropic-ai/claude-code` 후 `claude`를 한 번 실행해 로그인. 서버의 면접관 AI와 에이전트팀 둘 다 이걸 쓴다.
4. git

명령으로 빌드·시험할 때:

```powershell
cd android
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
.\gradlew.bat assembleDebug
.\gradlew.bat testDebugUnitTest
```

서버 단위 테스트(claude 호출 없음, 40개):

```powershell
cd server
python -m unittest discover -s tests -t .
```

## 실행 순서

1. 서버: `server\run.bat` (진짜 AI). 처음 켤 때 음성 모델(약 1.5GB)을 내려받느라 몇 분 걸린다. 화면만 시험할 때는 `run_fake.bat`.
   - 확인: 브라우저에서 http://localhost:8787/health
   - PowerShell에서 켤 때는 `& .\server\run.bat`
2. 에뮬레이터를 켜고 앱 실행. 서버 주소 기본값 `10.0.2.2:8787`. 처음 연결 때 "로컬 네트워크" 권한을 허용한다.
3. 음성 답변을 쓰려면 에뮬레이터를 켤 때마다 마이크를 다시 켠다: Extended controls(…) → Microphone → "Virtual microphone uses host audio input" (또는 `adb emu avd hostmicon`).
4. 한글 입력: 새 에뮬레이터는 Gboard에 한국어가 없다. 설정 → 시스템 → 키보드 → 화면 키보드 → Gboard → 언어 → 키보드 추가 → 한국어(두벌식). 회사망에서는 한글 조합이 깨졌는데 집에서는 정상일 것이다.

## 에이전트팀 (12-07에 추가)

- 레포에 들어 있어서 따로 설치할 것은 없다: `CLAUDE.md`, `.claude/agents/`(analyst·implementer·tester·reviewer·scribe), `.claude/skills/team-dev/`, `.claude/settings.json`
- 레포 폴더에서 `claude`를 켜면 `CLAUDE.md`를 읽고 시작한다. 기능을 고칠 때는 `/team-dev 고칠 내용`
- 흐름: analyst가 분석 → 내가 승인 → implementer 구현 → tester·reviewer 동시 → scribe가 `docs/dev/STATUS.md`·`LOG.md` 정리
- 커밋·push는 자동으로 하지 않는다. 직접 정한다

## 남은 일

자세한 목록과 파일·줄 번호는 `docs/dev/STATUS.md`. 큰 것만:

| 일 | 상태 / 메모 |
| --- | --- |
| 시연 영상 녹화(약 80초) | 아직. 덱 5번 장(시연)에 넣을 칸이 비어 있다. 지원 정보 → 질문 → 음성 답변 → 인식 결과 수정 → 꼬리질문 → 리포트 → 낮은 점수 개념 학습 순서. 분담표상 이기건 담당, 미리 맞출 것 |
| 실제 목소리로 음성 답변 시험 | 합성 음성으로만 시험함(작은 소리 글자 오류율 53% → 38%). 집 PC 마이크로 해 볼 것 |
| 에뮬레이터 확인 남은 항목 | 뒤로가기 확인 창, 응답 대기 중 종료, 전송 실패 복원, 서버 꺼짐 안내, 리포트 실패 창, 2분 30초 녹음, 권한 거절 흐름 |
| 수정 후보 4건 | 🟠 면접 상태 복원(onSaveInstanceState), 🟡 ApiClient JSONException, 🟡 repo_ai URL 정규식, 🟡 자정 넘긴 퀴즈. 고칠지는 아직 안 정함 |
| 개념 콘텐츠 수정 | 이기건 담당. os-4 설명 오류(🔴) 등 7건 + 확인 필요 몇 건, STATUS에 정리됨. 이기건에게 전달할 것 |
| `fix/interview-stability` PR | 아직. 이기건이 본 뒤 main에 합친다 |

## 발표 자료

- 덱: https://claude.ai/artifact/H2YU9CxYtuLU1EPfcwtADd (같은 Claude 계정으로 로그인하면 열린다. 지금은 나만 볼 수 있음)
- 10장: 표지 → 개발 배경 → 주요 기능 → 시스템 구조 → 시연 → 문제 해결 과정 → AI 에이전트팀 활용 → 수업 내용 적용 → 역할 분담 → 마무리
- 각 장 발표자 노트에 시간과 대본이 있다. 문장은 평범한 개조식, 노트는 합니다체("저는", "이기건 학생")
- 표지에 학번: 2023531050 이준형 · 2023531040 이기건. 역할 분담 표는 이름만
- 에이전트팀 장(7번)은 "마무리 검수 단계에 썼다"로만 말한다. 개발 전체에 썼다고 하면 커밋 날짜와 안 맞는다
- 역할 분담 요약: 설계·품질은 이준형, 구현은 이기건 주도. 마무리는 이준형 발표, 이기건 시연 영상·개념 검수. 발표 전에 이기건과 맞출 것
- .pptx가 필요하면 덱 화면 Share → Export → PowerPoint. 글꼴(Noto Sans KR)이 없는 PC에서는 줄바꿈이 조금 달라질 수 있어 발표 PC에서 한 번 열어 본다

## 알아 둘 함정

- targetSdk 37이라 `ACCESS_LOCAL_NETWORK` 권한을 허용하지 않으면 서버 연결이 오류 없이 타임아웃만 난다.
- 에뮬레이터는 켤 때마다 PC 마이크 연결이 꺼진 상태로 시작한다. 녹음이 무음이면 이것부터 본다. 서버 창의 `[stt] 녹음 …초, … 가장 큰 구간 …dB` 줄과 `server/logs/audio/`의 WAV로 소리가 들어왔는지 확인할 수 있다.
- `adb shell am start`로 내부 화면은 바로 못 연다(exported=false). 홈에서 눌러서 들어간다.
- 서버를 다시 켜면 진행 중이던 면접은 사라진다.
- claude 응답이 느리거나 사용량 한도에 걸리면 면접이 멈춘다. 발표 때는 녹화 영상을 쓰고, 대비책으로 `run_fake.bat`.
- 면접관 claude는 레포 밖 임시 폴더(`%TEMP%\interview-trainer-claude`)에서 돈다. 레포 안에서 돌리면 개발용 `CLAUDE.md`가 면접 프롬프트에 섞인다. 다른 곳을 쓰려면 환경변수 `TRAINER_CLAUDE_DIR`. 예전 `server/claude_work/` 폴더가 남아 있으면 지워도 된다.
