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
from pathlib import Path

VERSION = '0.10.0'

# GUI 앱은 로그인 셸 PATH를 상속받지 않으므로 Homebrew 경로를 직접 보강한다.
# exec 로 PID를 유지해야 LaunchServices가 이 프로세스를 CutFlow.app으로
# 인식한다 (Dock 에 "Python" 대신 "CutFlow" 표시).
# arch -arm64 강제: open 으로 실행하면 유니버설 python3 가 x86_64(Rosetta)로
# 기동될 수 있어 arm64 전용 PyQt6 로드가 실패한다 (터미널 실행과의 차이점).
# 사전 체크는 PyQt6.QtWidgets 로 — 최상위 PyQt6 는 Qt 라이브러리를 로드하지
# 않아 아키텍처 불일치를 잡지 못한다.
_LAUNCHER_TEMPLATE = '''#!/bin/bash
LOG="$HOME/Library/Logs/CutFlow.log"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
PY="/usr/bin/python3"
ARCH="/usr/bin/arch"

if ! "$ARCH" -arm64 "$PY" -c "import PyQt6.QtWidgets" >>"$LOG" 2>&1; then
    osascript -e 'display dialog "CutFlow 실행 실패: PyQt6를 불러올 수 없습니다.\\n\\n터미널에서 pip3 install -r requirements.txt 를 실행하세요.\\n로그: ~/Library/Logs/CutFlow.log" buttons {{"확인"}} with icon stop with title "CutFlow"'
    exit 1
fi

echo "=== CutFlow 시작 $(date) ===" >>"$LOG"
exec "$ARCH" -arm64 "$PY" "{main_py}" >>"$LOG" 2>&1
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
