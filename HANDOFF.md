# 인수인계 (이준형, 2026-12-01)

집 PC에서 이어서 작업하기 위한 메모. 프로젝트 설명은 `docs/DESIGN.md`(8장에 역할·Git 규칙·구현 현황), 서버 사용법은 `server/README.md`를 본다.

## 저장소

- GitHub: https://github.com/YIJUNHYOUENG/interview-trainer
- `main`: gigeon이 구현한 기능 전체(마지막 커밋 6fe794f)
- `fix/interview-stability`: 내 수정 2개. main에 아직 안 합침, PR도 아직 안 만듦
  - b38e400 면접 진행 안정성(무음 판정, 중복 답변, 뒤로가기, 리포트 실패 처리)
  - 9c07dd8 음성 인식 개선(작은 소리 보정, 질문·용어 힌트, 에뮬레이터 마이크 안내)
- Git 규칙(DESIGN 8장): 각자 브랜치에서 작업하고, 상대가 한 번 본 뒤 main에 합친다. 작업 전에 항상 `git pull`로 gigeon 커밋부터 받는다.

```powershell
git clone https://github.com/YIJUNHYOUENG/interview-trainer.git
cd interview-trainer
git switch fix/interview-stability
```

## 집 PC 준비

1. Android Studio. `android` 폴더를 연다. `local.properties`(SDK 경로)는 Android Studio가 만든다.
2. Python 3.10 이상
3. Claude Code CLI: `npm install -g @anthropic-ai/claude-code` 후 `claude`를 한 번 실행해 로그인
4. git

명령으로 빌드할 때(`android` 폴더에서, JDK는 Android Studio에 든 것):

```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"; .\gradlew.bat assembleDebug
```

## 실행 순서

1. 서버: `server\run.bat` (진짜 AI). 처음 켤 때 음성 모델(약 1.5GB)을 내려받느라 몇 분 걸린다. 화면만 시험할 때는 `run_fake.bat`.
   - 확인: 브라우저에서 http://localhost:8787/health
   - PowerShell에서 켤 때는 `& .\server\run.bat`
2. 에뮬레이터를 켜고 앱 실행. 서버 주소 기본값 `10.0.2.2:8787`. 처음 연결 때 "로컬 네트워크" 권한을 허용한다.
3. 음성 답변을 쓰려면 에뮬레이터를 켤 때마다 마이크를 다시 켠다: Extended controls(…) → Microphone → "Virtual microphone uses host audio input" (또는 `adb emu avd hostmicon`).
4. 한글 입력: 새 에뮬레이터는 Gboard에 한국어가 없다. 설정 → 시스템 → 키보드 → 화면 키보드 → Gboard → 언어 → 키보드 추가 → 한국어(두벌식). 처음 쓸 때 한글 데이터를 내려받으니 인터넷이 되는 망이어야 한다.

## 남은 일

| 일 | 상태 / 메모 |
| --- | --- |
| `fix/interview-stability` PR 만들기 | 아직 안 함. gigeon이 본 뒤 main에 합친다 |
| 실제 목소리로 음성 답변 시험 | 합성 음성으로만 시험함(작은 소리 글자 오류율 53% → 38%) |
| 시연 영상 녹화(약 80초) | 지원 정보 → 질문 → 음성 답변 → 인식 결과 수정 → 꼬리질문 → 리포트 → 낮은 점수 개념 학습 순서. 분담표상 gigeon 담당, 미리 맞출 것 |
| 발표 자료 | 아래 링크. 5번 장에 시연 영상 넣기, 8번 장 역할 분담을 gigeon과 확인 |
| 개념 콘텐츠 60개 검수 | gigeon 담당(분담표) |
| 리포트 실패 시 기록을 DB에 먼저 저장(SCREENS 11.1) | 손대지 않음 |

## 발표 자료

- 덱: https://claude.ai/artifact/H2YU9CxYtuLU1EPfcwtADd (같은 Claude 계정으로 로그인하면 열린다. 지금은 나만 볼 수 있음)
- 9장, 약 4분 35초. 각 장 발표자 노트에 시간과 대본이 있다.
- .pptx가 필요하면 덱 화면 Share → Export → PowerPoint. 글꼴(Noto Sans KR)이 없는 PC에서는 줄바꿈이 조금 달라질 수 있어 발표 PC에서 한 번 열어 본다.
- 역할 분담 요약: 설계와 품질은 이준형, 구현은 gigeon이 주도. 마무리는 이준형 발표, gigeon 시연 영상·개념 검수.

## 알아 둘 함정

- targetSdk 37이라 `ACCESS_LOCAL_NETWORK` 권한을 허용하지 않으면 서버 연결이 오류 없이 타임아웃만 난다.
- 에뮬레이터는 켤 때마다 PC 마이크 연결이 꺼진 상태로 시작한다. 녹음이 무음이면 이것부터 본다. 서버 창의 `[stt] 녹음 …초, … 가장 큰 구간 …dB` 줄과 `server/logs/audio/`의 WAV로 소리가 들어왔는지 확인할 수 있다.
- `adb shell am start`로 내부 화면은 바로 못 연다(exported=false). 홈에서 눌러서 들어간다.
- 서버를 다시 켜면 진행 중이던 면접은 사라진다.
- claude 응답이 느리거나 사용량 한도에 걸리면 면접이 멈춘다. 발표 때는 녹화 영상을 쓰고, 대비책으로 `run_fake.bat`.
