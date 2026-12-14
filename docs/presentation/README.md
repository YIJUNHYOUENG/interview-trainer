# 발표 준비 인수인계 (이준형, 2026-12-14)

기말 발표(5분, 이준형 혼자 발표) 자료와, 남은 일인 시연 영상 다시 찍기를 집 PC에서 이어 하기 위한 메모.
저장소 전체 인수인계는 레포 맨 위 `HANDOFF.md`, 이 파일은 발표·영상만 다룬다.

## 지금 상태

- 덱 15장 완성. 장마다 발표자 노트에 시간과 대본이 있고 합계 300초.
- 시연 영상은 **임시본**(79.7초)이 들어가 있다. 답변을 글자로 쳐서 넣은 영상이라, 음성 답변으로 다시 찍어 바꿔 넣어야 한다.
- 역할 분담 장은 "시연 영상 촬영·편집 = 이준형"으로 바꿨다(이기건 칸은 개념 콘텐츠 검수만). 발표 전에 이기건과 맞출 것.

## 파일

| 경로 | 내용 |
| --- | --- |
| 덱 원본 | https://claude.ai/artifact/H2YU9CxYtuLU1EPfcwtADd — 같은 Claude 계정으로 열린다. **고칠 때는 여기를 고친다** |
| `발표자료_개발자면접트레이너.pptx` | 덱을 그림으로 옮긴 PowerPoint. 8번 장에 시연 영상이 들어 있고 노트에 대본이 있다. 글자는 못 고친다 |
| `대본.md` | 15장 대본 모음 (덱 노트와 같음) |
| `deck/` | 덱 원본 파일 복사본(2026-12-14, 덱 버전 1797235823-29bc). `project/slides/*.html` 이 장별 내용과 노트, `project/deck.css` 가 모양, `blob/` 이 앱 화면 그림 |
| `video/시연영상_임시_텍스트답변.mp4` | 지금 덱에 들어 있는 임시 시연 영상 |
| `tools/render_slides.py` | `deck/` 을 PNG 로 그린다 (playwright + Chrome) |
| `tools/make_pptx.py` | 그린 PNG + 노트 + 영상으로 PPTX 를 만든다 (python-pptx) |
| `tools/video/` | 영상 녹화·편집 도우미: `adb_ui.py`(에뮬레이터 조작), `contact_sheet.py`(1초 단위 장면 모음), `edit_demo.py`(자르기·배속·단계 이름 띠) |

덱의 그림 주소 `/_blob/<id>` 는 `deck/blob/<id>.png` 와 같은 그림이다. 시연 영상 `/_blob/420815562b8f83becf7b763c093d7a5e` 는 `video/시연영상_임시_텍스트답변.mp4` 다.

## 덱 구성 (15장)

표지 → 개발 배경 → 앱 구성 → 기능 1 CS 개념 학습 → 기능 2 AI 모의 면접 → AI 면접관이 하는 일 → 기능 3 음성 답변과 GitHub 분석 → 시스템 구조 → 시연(80초) → 문제 해결 1. AI 연동 → 문제 해결 2. 음성 인식 → AI 에이전트팀 구조 → 에이전트별 역할과 제한 → 역할 분담 → 마무리

## 덱을 고칠 때 지킬 것

- 모양: 남색 제목 띠 + 그 아래 요점 한 줄. 화면 글은 짧은 개조식(~함, ~가능 같은 끝맺음). AI가 만든 티가 나는 장식(그라데이션, 이모지, 과한 아이콘)은 쓰지 않는다.
- 대본: 정중한 발표용 합니다체("~고요", "~랑", "~거든요" 같은 반말 섞인 말투는 쓰지 않는다). 본인은 "저는", 팀원은 "이기건 학생". 어려운 용어는 쉬운 말로 푼다.
- "수업 내용 적용" 장은 넣지 않는다(2026-12-14 사용자가 뺌).
- 학번은 표지에만. 역할 분담 표는 이름만.
- 에이전트 장은 2장: "AI 에이전트팀 구조"(흐름과 사람이 쥐는 승인 관문), "에이전트별 역할과 제한"(맡은 일, 결과물, 하지 않는 것). 내용은 `.claude/agents/*.md`, `.claude/skills/team-dev/SKILL.md` 그대로. 언제부터 썼는지는 화면·대본에 적지 않았다(팀 파일은 12-07 커밋 a8f87dc 에 처음 들어감).
- 앱 안에서 AI가 하는 일(질문 생성, 별점 평가, 리포트, 코드 분석)은 "AI 면접관이 하는 일" 장에 자세히 보여 준다. 근거는 `server/claude_ai.py`(프롬프트와 응답 형식), `server/repo_ai.py`.
- 한 일을 지어내지 않는다. 숫자는 아래 근거에 있는 것만 쓴다.
- 시간은 5분. 장이나 대본을 늘리면 다른 곳을 줄인다. 대본은 1초에 5자 안팎이 말하기 편하다.
- 마무리 장의 "한계·개선 방향"은 남긴다(기능 명세서와 다르게).

| 덱의 숫자 | 근거 |
| --- | --- |
| 10개 분야, 개념 60개, 퀴즈 180문제, 하루 3문제 | `android/app/src/main/assets/concepts.json`, `LearningRules.DAILY_COUNT` |
| 복습 간격 1·2·4·7·15일 | `docs/DESIGN.md` 4.1 |
| 말 빠르기 250~350음절/분, 멈춤 3회 이하, 군말 분당 4회 이하 | `docs/DESIGN.md` 4.3 (초안 기준) |
| 글자 오류율 53% → 38%, 깨끗한 소리 17% → 12% | 커밋 9c07dd8 메시지 (합성 음성 6문장: 17.4→11.5%, 작은 소리 53.0→37.7%) |
| 음성: 최대 20배 증폭, small→medium·탐색 폭 1→5, 마이크 2초 지연·0.7초 더 녹음, -45dB 무음 판정 | 커밋 9c07dd8, eb55a4c, 6fe794f, b38e400 메시지와 `server/stt.py` |
| GitHub 분석 보안(50MB·5분, 설정 파일 삭제, 읽기 도구만, 유출 시험) | `docs/DESIGN.md` 4.4 보안 표와 시험 결과(2026-11-11), `server/repo_ai.py` |
| 서버 테스트 40개, 개념 오류 7건, 코드 문제 5건(1건 바로 수정) | `docs/dev/LOG.md` §1·§2, `STATUS.md` |
| reviewer 12개 항목 | `.claude/agents/reviewer.md` |
| 별점 1~5, 총점 0~100, 강점·개선점 2~4개, 모범 답안 3~5문장, 예상 질문 8개, 혼합 면접의 약 1/3 | `server/claude_ai.py` 의 응답 형식·프롬프트, `server/repo_ai.py` |
| 개념 60개·퀴즈 180문제 초안을 AI로 생성 | `server/tools/gen_concepts.py`, `docs/DESIGN.md` 4.1 |
| 버그 5건 수정 | 커밋 b38e400: 무음 판정이 앞 절반만 봄, 같은 답변 두 번 처리, 실패 시 음성 지표 사라짐, 화면 꺼지면 녹음 취소, 리포트 실패 시 화면 닫힘 |

## 남은 일

1. 시연 영상을 음성 답변으로 다시 찍기 (아래 순서)
2. 덱 8번 장 영상 바꾸기, 목록·대본을 새 영상에 맞추기
3. PPTX 다시 만들기
4. 이기건과 역할 분담 장 확인
5. 타이머 켜고 5분 리허설

## 시연 영상 다시 찍기

### 준비

1. 서버: `& .\server\run.bat` (진짜 AI). 확인 http://localhost:8787/health
2. 에뮬레이터 켜고 앱 실행, "로컬 네트워크" 권한 허용
3. 마이크 켜기: `adb emu avd hostmicon` (에뮬레이터를 켤 때마다 꺼져 있다)
4. 탭 위치 표시: `adb shell settings put system show_touches 1`
5. 면접 설정(임시본과 같게 하면 비교가 쉽다)
   - 회사: 샘플테크 / 직무: 안드로이드 앱 개발자
   - 채용 공고: `[주요 업무] 안드로이드 앱 개발과 유지보수, 서버 API 연동` / `[자격 요건] Kotlin 사용 경험, Room 등 로컬 DB 이해, Git 협업 경험`
   - 이력서: `docs/samples/sample_resume.txt` 내용 붙여넣기
   - 혼합 · 주제 2 · 꼬리질문 1 · **음성**
   - 한글 붙여넣기는 `python tools/video/adb_ui.py "paste 글자"` 로 해도 된다

### 녹화

에뮬레이터 화면 녹화는 소리가 안 들어간다. 영상은 소리 없이 만들고, 발표 때 대본으로 설명한다.

```powershell
adb shell screenrecord --bit-rate 8000000 --time-limit 180 /sdcard/c1.mp4
```

- 한 번에 최대 3분이라 c1, c2, c3 … 로 나눠 찍는다. 멈출 때는 다른 창에서 `adb shell pkill -INT screenrecord`
- 받아 오기: `adb pull /sdcard/c1.mp4 clips/c1.mp4`
- Git Bash 에서 실행하면 `/sdcard` 가 Windows 경로로 바뀌므로 앞에 `MSYS_NO_PATHCONV=1` 을 붙인다
- 찍을 순서: 지원 정보 입력 → 면접 시작 → 질문 듣기 → 음성으로 답변 → 인식된 글자 확인·수정 → 별점과 꼬리질문 → 두 번째 주제 → 리포트(종합, 질문별) → 점수가 낮은 개념 → 개념 학습 화면

### 편집

1. ffmpeg 설치: `winget install Gyan.FFmpeg` (또는 환경변수 `FFMPEG` 에 ffmpeg.exe 경로)
2. `clips/` 가 있는 폴더에서 `python <레포>\docs\presentation\tools\video\contact_sheet.py c1 c2 c3` → `frames/c1_sheet.png` 를 보고 남길 구간을 고른다 (`frames` 폴더를 먼저 만든다)
3. `edit_demo.py` 의 `EDL` 을 새 구간으로 바꾸고, 띠 문구 S3 을 "3  음성으로 답변" 처럼 고친다
4. `python edit_demo.py x --preview` 로 구간마다 한 장씩 확인 → `python edit_demo.py demo.mp4`
5. 목표: 80초 안팎, 20MB 이하, H.264 (기다리는 구간은 3~6배속)

### 덱에 넣기

- 덱 8번 장(`project/slides/demo.html`)의 `<img … data-video="…">` 를 바꾼다. 새 영상과 첫 화면 그림(포스터)을 덱에 올린 뒤 `data-video` 와 `src` 를 새 주소로 바꾼다.
- 집 PC 의 Claude Code 가 claude.ai 계정에 연결돼 있으면 "덱 8번 장 시연 영상을 이 파일로 바꿔 줘"로 맡길 수 있다. 덱 화면에서 직접 바꿔도 된다.
- 새 영상에 맞춰 8번 장 오른쪽 목록과 대본도 고친다(음성 답변, 인식 결과 확인·수정 단계가 들어가면 목록에 추가).

## PPTX 다시 만들기

덱을 고친 뒤에는 `deck/` 복사본부터 덱과 맞춘다(덱 파일을 다시 받아 덮어쓰기). 그다음:

```powershell
pip install playwright python-pptx pillow
python docs\presentation\tools\render_slides.py $env:TEMP\slides
python docs\presentation\tools\make_pptx.py $env:TEMP\slides docs\presentation\발표자료_개발자면접트레이너.pptx <새 시연 영상.mp4>
```

글자를 고칠 수 있는 PPTX 가 필요하면 덱 화면 Share → Export → PowerPoint. 글꼴(Noto Sans KR)이 없는 PC 에서는 줄바꿈이 조금 달라질 수 있으니 발표 PC 에서 한 번 열어 본다.

## 발표 때 대비

- 발표장에서는 녹화 영상을 쓴다. 서버·claude 가 느리거나 한도에 걸리면 실시간 시연이 멈춘다.
- 예상 질문이 나올 만한 곳: "버그 5건이 뭐냐"(위 근거 표), "에이전트가 실수하면 어떻게 막냐"(읽기 전용 역할, 승인 범위 밖 수정 금지, 커밋은 사람만), "음성 인식은 실제 목소리로 해 봤냐"(합성 음성으로 시험, 한계에 적음).
