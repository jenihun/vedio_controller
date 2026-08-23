"""ui/theme.py 테마 상수 검증."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ui import theme

_HEX = re.compile(r'^#[0-9A-F]{6}$')

_REQUIRED = [
    'BG', 'PANEL', 'PANEL_DEEP', 'FIELD', 'BORDER',
    'TEXT', 'TEXT_STRONG', 'TEXT_SUB', 'TEXT_DIM',
    'ACCENT', 'ACCENT_HOVER', 'ACCENT_DIM', 'ACCENT_TEXT',
    'KEEP', 'REMOVE', 'SUB_LANE', 'HIGHLIGHT',
    'DANGER', 'DANGER_DIM', 'SUCCESS', 'SUCCESS_DIM',
    'AI_ACCENT', 'AI_ACCENT_DIM', 'AI_ACCENT_TEXT',
]


def test_all_constants_exist_and_are_hex():
    for name in _REQUIRED:
        value = getattr(theme, name)
        assert _HEX.match(value), f'{name}={value!r} 는 #RRGGBB 형식이 아님'


def test_accent_is_mint():
    assert theme.ACCENT == '#2DD4BF'
    assert theme.KEEP == theme.ACCENT


def test_global_qss_uses_dark_bg():
    assert theme.BG in theme.GLOBAL_QSS
    assert theme.TEXT in theme.GLOBAL_QSS
    # 라이트 테마 잔재가 없어야 함
    assert '#111111' not in theme.GLOBAL_QSS
    assert 'background: white' not in theme.GLOBAL_QSS


def test_accent_tint_is_rgba():
    assert theme.ACCENT_TINT.startswith('rgba(')
    assert '45, 212, 191' in theme.ACCENT_TINT  # ACCENT #2DD4BF 의 RGB


def test_global_qss_brace_balance():
    assert theme.GLOBAL_QSS.count('{') == theme.GLOBAL_QSS.count('}')
