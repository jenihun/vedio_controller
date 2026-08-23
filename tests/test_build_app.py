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
    assert plist['CFBundleShortVersionString'] == '0.10.0'
    assert plist['NSHighResolutionCapable'] is True

    # 런처 스크립트
    launcher = contents / 'MacOS' / 'CutFlow'
    assert launcher.exists()
    assert os.access(launcher, os.X_OK), '실행 권한 필요'

    text = launcher.read_text()
    assert 'exec' in text, 'exec 없으면 Dock에 Python으로 표시됨'
    assert '-arm64' in text, 'arm64 강제 없으면 open 실행 시 Rosetta로 기동돼 PyQt6 로드 실패'
    assert 'PyQt6.QtWidgets' in text, '최상위 PyQt6 임포트는 아키텍처 불일치를 못 잡음'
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
