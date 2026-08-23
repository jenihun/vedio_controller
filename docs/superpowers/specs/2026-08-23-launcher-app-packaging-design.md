# 런처 .app 패키징 설계

> 날짜: 2026-08-23
> 상태: 승인됨
> 배경: 개인 사용 목적으로 CutFlow를 터미널 없이 더블클릭으로 실행 가능한 macOS .app으로 만든다.

## 목표와 범위

- **목표**: `dist/CutFlow.app`을 생성하는 빌드 스크립트 하나. 더블클릭 시 기존 환경(시스템 Python 3.9 + pip 패키지 + Homebrew ffmpeg)으로 `main.py`를 실행한다.
- **성공 기준**: Dock/파인더에서 더블클릭 → 터미널 없이 앱이 뜨고, VAD 컷·Whisper 자막·FCPXML 내보내기 등 전체 기능이 동작. Dock에 "CutFlow"로 표시.
- **비배포 전제**: 사용자 본인 Mac 전용. 코드 서명·공증·의존성 번들링 없음.

## 구성 요소

### `scripts/build_app.py` (신규)

표준 라이브러리만 사용하는 빌드 스크립트. 실행하면 `dist/CutFlow.app`을 생성한다.

- 레포 루트에 `main.py`가 없으면 즉시 실패.
- 기존 `dist/CutFlow.app`이 있으면 삭제 후 재생성 (항상 깨끗한 상태).
- 빌드 시점의 레포 절대경로를 런처 스크립트에 삽입.

### 생성되는 .app 구조

```
dist/CutFlow.app/Contents/
├─ Info.plist        # CFBundleName=CutFlow, 번들 ID, 버전 0.9.0, NSHighResolutionCapable
├─ MacOS/CutFlow     # 셸 런처 스크립트 (실행 권한 755)
└─ Resources/        # 비어 있음 (아이콘은 범위 외)
```

`dist/`는 `.gitignore`에 추가한다.

## 런처 스크립트 핵심 동작

1. **`exec /usr/bin/python3 <레포>/main.py`** — `exec`로 PID를 유지해야 LaunchServices가 프로세스를 CutFlow.app으로 인식한다 (Dock에 "Python"이 아닌 "CutFlow" 표시).
2. **`PATH`에 `/opt/homebrew/bin` 추가** — GUI로 실행된 앱은 셸 PATH를 상속받지 않으므로, 코드의 `ffmpeg`/`ffprobe`/`ffplay` 호출이 실패하지 않도록 런처가 PATH를 보강한다. 터미널 실행과 더블클릭 실행의 유일한 실질적 차이.
3. **실패 시 다이얼로그** — 실행 실패 시(의존성 누락 등) `osascript display dialog`로 오류를 표시하고, stdout/stderr를 `~/Library/Logs/CutFlow.log`에 기록한다.

## 에러 처리

- 빌드 스크립트: 잘못된 레포 경로 즉시 실패, 재생성 시 기존 산출물 정리.
- 런처: python3 실행 실패 → 다이얼로그 + 로그. 조용히 죽는 경우 없음.

## 테스트

- **자동**: `tests/test_build_app.py` — 빌드 후 Info.plist 내용(이름·버전), 런처 스크립트 존재·실행권한·필수 내용(`exec`, PATH 보강, 레포 경로)을 검사.
- **수동 검증**: `open dist/CutFlow.app` → 창 표시, Dock 이름 "CutFlow" 확인, 더블클릭 실행 상태에서 클립 1개 실제 분석(ffmpeg PATH 검증).

## 범위 제외 (추후 별도 작업)

- 커스텀 아이콘 (.icns)
- 코드 서명 / 공증 / dmg
- PyInstaller 완전 번들 (1.0.0 공개 배포 시점에 검토)
