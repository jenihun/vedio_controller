# 런처 .app 패키징 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 더블클릭으로 실행되는 `dist/CutFlow.app`을 생성하는 빌드 스크립트를 만든다 (개인 사용, 서명/번들링 없음).

**Architecture:** `scripts/build_app.py`(표준 라이브러리만)가 Info.plist + 셸 런처로 구성된 최소 .app 번들을 생성한다. 런처는 `exec`로 PID를 유지해 Dock에 "CutFlow"로 표시되게 하고, GUI 앱이 상속받지 못하는 Homebrew PATH를 보강하며, 실패 시 osascript 다이얼로그를 띄운다.

**Tech Stack:** Python 3.9 표준 라이브러리 (`plistlib`, `pathlib`, `shutil`, `stat`), pytest

**스펙:** `docs/superpowers/specs/2026-08-23-launcher-app-packaging-design.md`

---

### Task 1: 빌드 스크립트 + 테스트

**Files:**
- Create: `scripts/build_app.py`
- Test: `tests/test_build_app.py`
- Modify: `.gitignore` (`dist/` 추가)

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_build_app.py`:

```python
"""scripts/build_app.py 가 생성하는 .app 번들 구조 검증."""
import os
import plistlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.build_app import build_app

# build_app 이 repo_dir 을 resolve() 하므로 여기서도 resolve() 해야 경로 비교가 일치
REPO = Path(__file__).resolve().parent.parent


def test_build_creates_valid_bundle(tmp_path):
    app = build_app(repo_dir=REPO, dist_dir=tmp_path)

    assert app == tmp_path / 'CutFlow.app'
    contents = app / 'Contents'

    # Info.plist
    with open(contents / 'Info.plist', 'rb') as f:
        plist = plistlib.load(f)
    assert plist['CFBundleName'] == 'CutFlow'
    assert plist['CFBundleExecutable'] == 'CutFlow'
    assert plist['CFBundlePackageType'] == 'APPL'
    assert plist['CFBundleShortVersionString'] == '0.9.0'
    assert plist['NSHighResolutionCapable'] is True

    # 런처 스크립트
    launcher = contents / 'MacOS' / 'CutFlow'
    assert launcher.exists()
    assert os.access(launcher, os.X_OK), '실행 권한 필요'

    text = launcher.read_text()
    assert 'exec' in text, 'exec 없으면 Dock에 Python으로 표시됨'
    assert '/opt/homebrew/bin' in text, 'PATH 보강 없으면 ffmpeg 호출 실패'
    assert str(REPO / 'main.py') in text, '레포 절대경로가 삽입돼야 함'
    assert 'osascript' in text, '실패 시 다이얼로그 필요'

    # Resources 디렉토리 존재
    assert (contents / 'Resources').is_dir()


def test_build_replaces_existing_bundle(tmp_path):
    build_app(repo_dir=REPO, dist_dir=tmp_path)
    stale = tmp_path / 'CutFlow.app' / 'Contents' / 'stale.txt'
    stale.write_text('old')
    build_app(repo_dir=REPO, dist_dir=tmp_path)
    assert not stale.exists(), '재빌드 시 기존 번들이 완전히 교체돼야 함'


def test_build_fails_without_main_py(tmp_path):
    bad_repo = tmp_path / 'empty'
    bad_repo.mkdir()
    try:
        build_app(repo_dir=bad_repo, dist_dir=tmp_path / 'dist')
        assert False, 'main.py 없는 경로면 실패해야 함'
    except FileNotFoundError:
        pass
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `python3 -m pytest tests/test_build_app.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'scripts.build_app'` (또는 ImportError)

- [ ] **Step 3: `scripts/` 패키지 준비 및 구현**

Run: `touch scripts/__init__.py` (없으면 생성. `scripts/` 디렉토리도 함께 생성)

`scripts/build_app.py`:

```python
"""CutFlow 런처 .app 빌더.

사용법:
    python3 scripts/build_app.py            # dist/CutFlow.app 생성

생성되는 .app은 기존 환경(시스템 Python + pip 패키지 + Homebrew ffmpeg)으로
main.py를 실행하는 얇은 런처다. 의존성 번들링 없음 — 개인 사용 전용.
(스펙: docs/superpowers/specs/2026-08-23-launcher-app-packaging-design.md)
"""
import plistlib
import shutil
import stat
import sys
from pathlib import Path

VERSION = '0.9.0'

# GUI 앱은 로그인 셸 PATH를 상속받지 않으므로 Homebrew 경로를 직접 보강한다.
# exec 로 PID를 유지해야 LaunchServices가 이 프로세스를 CutFlow.app으로
# 인식한다 (Dock 에 "Python" 대신 "CutFlow" 표시).
_LAUNCHER_TEMPLATE = '''#!/bin/bash
LOG="$HOME/Library/Logs/CutFlow.log"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

if ! /usr/bin/python3 -c "import PyQt6" >>"$LOG" 2>&1; then
    osascript -e 'display dialog "CutFlow 실행 실패: PyQt6를 찾을 수 없습니다.\\n\\n터미널에서 pip3 install -r requirements.txt 를 실행하세요.\\n로그: ~/Library/Logs/CutFlow.log" buttons {{"확인"}} with icon stop with title "CutFlow"'
    exit 1
fi

echo "=== CutFlow 시작 $(date) ===" >>"$LOG"
exec /usr/bin/python3 "{main_py}" >>"$LOG" 2>&1
'''


def build_app(repo_dir: Path, dist_dir: Path) -> Path:
    """dist_dir/CutFlow.app 을 생성하고 경로를 반환한다."""
    repo_dir = Path(repo_dir).resolve()
    main_py = repo_dir / 'main.py'
    if not main_py.exists():
        raise FileNotFoundError(f'main.py 가 없습니다: {repo_dir}')

    app = Path(dist_dir) / 'CutFlow.app'
    if app.exists():
        shutil.rmtree(app)

    macos_dir = app / 'Contents' / 'MacOS'
    resources_dir = app / 'Contents' / 'Resources'
    macos_dir.mkdir(parents=True)
    resources_dir.mkdir(parents=True)

    plist = {
        'CFBundleName': 'CutFlow',
        'CFBundleDisplayName': 'CutFlow',
        'CFBundleIdentifier': 'com.hwangwon.cutflow',
        'CFBundleExecutable': 'CutFlow',
        'CFBundlePackageType': 'APPL',
        'CFBundleShortVersionString': VERSION,
        'CFBundleVersion': VERSION,
        'LSMinimumSystemVersion': '12.0',
        'NSHighResolutionCapable': True,
    }
    with open(app / 'Contents' / 'Info.plist', 'wb') as f:
        plistlib.dump(plist, f)

    launcher = macos_dir / 'CutFlow'
    launcher.write_text(_LAUNCHER_TEMPLATE.format(main_py=main_py))
    launcher.chmod(launcher.stat().st_mode
                   | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    return app


def main():
    repo_dir = Path(__file__).resolve().parent.parent
    app = build_app(repo_dir=repo_dir, dist_dir=repo_dir / 'dist')
    print(f'생성 완료: {app}')
    print('실행: open dist/CutFlow.app  (Applications 폴더로 복사해도 됨)')


if __name__ == '__main__':
    main()
```

주의: `_LAUNCHER_TEMPLATE`은 `.format()`을 쓰므로 osascript의 AppleScript 리터럴 중괄호는 `{{ }}`로 이스케이프돼 있다. 수정 시 유지할 것.

- [ ] **Step 4: 테스트 통과 확인**

Run: `python3 -m pytest tests/test_build_app.py -v`
Expected: 3 passed

- [ ] **Step 5: `.gitignore`에 dist/ 추가**

`.gitignore` 끝에 한 줄 추가 (이미 있으면 생략):

```
dist/
```

- [ ] **Step 6: 커밋**

```bash
git add scripts/__init__.py scripts/build_app.py tests/test_build_app.py .gitignore
git commit -m "feat: 런처 .app 빌드 스크립트 추가 (scripts/build_app.py)"
```

---

### Task 2: 실제 빌드 + 수동 검증

**Files:** 없음 (검증만)

- [ ] **Step 1: 빌드 실행**

Run: `python3 scripts/build_app.py`
Expected: `생성 완료: /Users/hwang-won/CutFlow/dist/CutFlow.app` 출력

- [ ] **Step 2: 더블클릭 실행 검증**

Run: `open dist/CutFlow.app`
확인 목록 (스펙 검증 절차):
- 터미널 없이 CutFlow 창이 뜸
- Dock 에 "CutFlow" 이름으로 표시됨 ("Python" 이면 런처의 `exec` 누락 — 스크립트 확인)
- 클립 1개를 드롭하고 분석 시작 → VAD 컷 감지가 정상 동작 (ffmpeg PATH 보강 검증)

- [ ] **Step 3: 실패 다이얼로그 검증 (선택)**

런처의 PyQt6 임포트 체크가 동작하는지 확인하려면:

Run: `sed 's/import PyQt6/import __no_such_module__/' dist/CutFlow.app/Contents/MacOS/CutFlow > /tmp/lt && cat /tmp/lt > dist/CutFlow.app/Contents/MacOS/CutFlow && open dist/CutFlow.app`
Expected: "CutFlow 실행 실패" 다이얼로그 표시.
확인 후 원복: `python3 scripts/build_app.py` (재빌드로 원복)

- [ ] **Step 4: CHANGELOG 갱신**

`docs/CHANGELOG.md`의 `[0.10.0]` 항목(다크 테마 작업에서 추가됨)에 아래를 추가. 항목이 없으면 새로 만든다:

```markdown
### 추가
- **런처 .app 빌드** — `python3 scripts/build_app.py` 로 `dist/CutFlow.app` 생성. 더블클릭 실행(터미널 불필요), Dock 에 CutFlow 표시, Homebrew PATH 자동 보강, 실행 실패 시 다이얼로그 + `~/Library/Logs/CutFlow.log` 기록. 의존성 번들 없는 개인용 런처.
```

- [ ] **Step 5: README 실행 방법 갱신**

`README.md`의 실행 방법 섹션에 추가 (기존 `python3 main.py` 안내는 유지):

```markdown
### 더블클릭 실행 (.app)

```bash
python3 scripts/build_app.py   # dist/CutFlow.app 생성 (최초 1회)
open dist/CutFlow.app          # 또는 Applications 폴더로 복사 후 더블클릭
```

- 코드를 수정해도 재빌드 불필요 (런처가 항상 현재 소스를 실행)
- 실행 로그: `~/Library/Logs/CutFlow.log`
```

- [ ] **Step 6: 전체 테스트 + 커밋**

Run: `python3 -m pytest tests/ -v`
Expected: all passed

```bash
git add docs/CHANGELOG.md README.md
git commit -m "docs: 런처 .app 빌드 사용법 추가"
```
