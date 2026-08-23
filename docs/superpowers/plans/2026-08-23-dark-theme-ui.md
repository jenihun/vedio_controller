# 다크 테마 UI 리디자인 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** CutFlow의 3개 화면 전체를 "프로 다크 + 민트(#2DD4BF) 액센트" 테마로 재도색하고, 흩어진 색 정의를 `ui/theme.py` 단일 모듈로 집중한다.

**Architecture:** 색 상수와 전역 QSS를 담은 `ui/theme.py`를 신설하고, `main.py`(팔레트+전역 QSS), `ui/main_window.py`(인라인 스타일 ~48곳), `ui/timeline_widget.py`(QPainter 색), `ui/help_dialog.py`(HTML)가 이를 참조하도록 바꾼다. 레이아웃·위젯 구조·로직은 절대 변경하지 않는다 (재도색만).

**Tech Stack:** Python 3.9 (`X | Y` 유니온 문법 금지), PyQt6, pytest

**스펙:** `docs/superpowers/specs/2026-08-23-dark-theme-ui-design.md`

---

## 주의사항 (모든 태스크 공통)

- Python 3.9 호환 문법만 사용 (`Optional[X]`, f-string OK).
- 이 작업은 **재도색만** 한다. 위젯 생성/배치/시그널 연결 코드는 건드리지 않는다.
- QSS 문법 오류는 Qt가 조용히 무시한다 — 각 태스크 후 실행 육안 확인이 필수.
- 전역 QSS로 비네이티브 렌더링을 강제하는 기존 방식(0.7.0의 macOS 위젯 사라짐 버그 대응)을 유지한다. 전역 QSS에서 위젯 타입 셀렉터를 삭제하지 말 것.

---

### Task 1: `ui/theme.py` 테마 모듈 신설

**Files:**
- Create: `ui/theme.py`
- Test: `tests/test_theme.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_theme.py`:

```python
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
    'AI_ACCENT', 'AI_ACCENT_DIM',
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
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `python3 -m pytest tests/test_theme.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'ui.theme'` (또는 ImportError)

- [ ] **Step 3: `ui/theme.py` 구현**

```python
"""CutFlow 다크 테마 — 색 상수와 전역 QSS의 단일 소스.

모든 UI 색은 이 모듈에서 가져온다. 하드코딩 금지.
(스펙: docs/superpowers/specs/2026-08-23-dark-theme-ui-design.md)
"""

# ── 배경 ──────────────────────────────────────────────────────────
BG         = '#141414'   # 창 배경
PANEL      = '#1D1D20'   # 카드/그룹 패널
PANEL_DEEP = '#141416'   # 패널 안 리스트·로그 배경
FIELD      = '#27272B'   # 입력란·콤보박스·비활성 배지 배경
BORDER     = '#3F3F46'   # 테두리, 슬라이더 트랙

# ── 텍스트 ────────────────────────────────────────────────────────
TEXT        = '#D4D4D8'  # 기본
TEXT_STRONG = '#E4E4E7'  # 제목·강조
TEXT_SUB    = '#A1A1AA'  # 보조 설명
TEXT_DIM    = '#71717A'  # 비활성·힌트

# ── 액센트 (민트) ─────────────────────────────────────────────────
ACCENT       = '#2DD4BF'  # 주 버튼, 진행 배지, 슬라이더 채움, 체크
ACCENT_HOVER = '#5EEAD4'
ACCENT_DIM   = '#14B8A6'  # pressed
ACCENT_TEXT  = '#0B3B35'  # 민트 배경 위 텍스트
ACCENT_TINT  = 'rgba(45, 212, 191, 0.15)'  # 선택 배경 등 옅은 민트

# ── 타임라인 ──────────────────────────────────────────────────────
KEEP      = ACCENT       # 유지 구간
REMOVE    = '#7F1D1D'    # 제거 구간
SUB_LANE  = '#FACC15'    # 자막 레인
HIGHLIGHT = '#FF6D00'    # 자막 클릭 강조 / 호버 (기존 주황 유지)

# ── 의미 색 ───────────────────────────────────────────────────────
DANGER      = '#F87171'  # 취소 텍스트/테두리
DANGER_DIM  = '#EF4444'  # 취소 hover
SUCCESS     = '#34D399'
SUCCESS_DIM = '#10B981'
AI_ACCENT     = '#A78BFA'  # 자막 복사 등 보라 버튼
AI_ACCENT_DIM = '#8B5CF6'

# ── 전역 QSS ──────────────────────────────────────────────────────
# 위젯 타입 셀렉터를 유지해야 macOS 네이티브 렌더링 버그(0.7.0 참고)를
# 계속 회피할 수 있다. 셀렉터 삭제 금지 — 색만 다크 값.
GLOBAL_QSS = f"""
    QWidget          {{ color: {TEXT}; background: {BG}; }}
    QLabel           {{ color: {TEXT}; background: transparent; }}
    QCheckBox        {{ color: {TEXT}; background: transparent; }}
    QRadioButton     {{ color: {TEXT}; background: transparent; }}
    QGroupBox        {{ color: {TEXT}; }}
    QComboBox        {{ color: {TEXT}; background: {FIELD};
                        border: 1px solid {BORDER}; border-radius: 6px; padding: 2px 8px; }}
    QComboBox QAbstractItemView {{ color: {TEXT}; background: {PANEL};
                        selection-background-color: {FIELD}; }}
    QListWidget      {{ color: {TEXT}; background: {PANEL_DEEP};
                        border: 1px solid {BORDER}; border-radius: 8px; }}
    QListWidget::item          {{ color: {TEXT}; }}
    QListWidget::item:selected {{ color: {TEXT_STRONG}; background: {ACCENT_TINT}; }}
    QLineEdit        {{ color: {TEXT}; background: {FIELD};
                        border: 1px solid {BORDER}; border-radius: 6px; padding: 3px 6px; }}
    QTextEdit        {{ color: {TEXT}; background: {PANEL_DEEP}; }}
    QProgressBar     {{ color: {TEXT}; text-align: center; }}
    QToolTip         {{ color: {TEXT_STRONG}; background: {FIELD}; border: 1px solid {BORDER}; }}
    QScrollBar:vertical         {{ background: {BG}; width: 8px; }}
    QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 4px; }}
    QScrollArea      {{ border: none; }}
    QDialog          {{ background: {BG}; }}
    QMessageBox      {{ background: {PANEL}; }}
    QPushButton      {{ color: {TEXT}; background: {FIELD};
                        border: 1px solid {BORDER}; border-radius: 6px; padding: 4px 10px; }}
    QPushButton:hover {{ background: {BORDER}; }}
"""
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `python3 -m pytest tests/test_theme.py -v`
Expected: 3 passed

- [ ] **Step 5: 커밋**

```bash
git add ui/theme.py tests/test_theme.py
git commit -m "feat: 다크 테마 색 상수·전역 QSS 모듈(ui/theme.py) 추가"
```

---

### Task 2: `main.py` 다크 팔레트 전환

**Files:**
- Modify: `main.py:11-40`

- [ ] **Step 1: 팔레트·QSS 교체**

`main.py`의 palette/stylesheet 블록(11~40행)을 아래로 교체 (import에 `from ui import theme` 추가):

```python
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from ui.main_window import MainWindow
from ui import theme


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("CutFlow")

    # 시스템 테마와 무관하게 다크 팔레트 고정
    palette = app.palette()
    palette.setColor(QPalette.ColorRole.WindowText,   QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.Text,          QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.ButtonText,    QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.BrightText,    QColor(theme.TEXT_STRONG))
    palette.setColor(QPalette.ColorRole.ToolTipText,   QColor(theme.TEXT_STRONG))
    palette.setColor(QPalette.ColorRole.Window,        QColor(theme.BG))
    palette.setColor(QPalette.ColorRole.Base,          QColor(theme.PANEL_DEEP))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(theme.PANEL))
    app.setPalette(palette)

    app.setStyleSheet(theme.GLOBAL_QSS)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
```

- [ ] **Step 2: 실행 육안 확인**

Run: `python3 main.py`
Expected: 창 배경이 다크(#141414)로 뜸. `main_window.py`의 인라인 라이트 스타일이 아직 남아 있어 **얼룩덜룩한 과도기 상태가 정상** — 크래시만 없으면 통과. 창을 닫는다.

- [ ] **Step 3: 커밋**

```bash
git add main.py
git commit -m "feat: 앱 전역 팔레트·QSS를 다크 테마로 전환"
```

---

### Task 3: `ui/timeline_widget.py` 색 교체

**Files:**
- Modify: `ui/timeline_widget.py`

- [ ] **Step 1: import 추가 및 QColor 교체**

파일 상단 import에 추가:

```python
from ui import theme
```

아래 표대로 정확히 교체한다 (행 번호는 현재 기준):

| 행 | 기존 | 변경 |
|----|------|------|
| 81 | `QColor('#aaa')` (빈 상태 안내) | `QColor(theme.TEXT_DIM)` |
| 105 | `QColor('#333')` (파일명 라벨) | `QColor(theme.TEXT_STRONG)` |
| 110 | `QColor('#ffd6d6')` (제거 구간 배경) | `QColor(theme.REMOVE)` |
| 116 | `QColor('#43a047')` (유지 구간) | `QColor(theme.KEEP)` |
| 119 | `QPen(QColor('#bbb'), 1)` (테두리) | `QPen(QColor(theme.BORDER), 1)` |
| 123 | `QColor('#1565c0')` (컷 점선) | `QColor(theme.ACCENT)` |
| 138 | `QColor('#ffb300')` (자막 레인) | `QColor(theme.SUB_LANE)` |
| 146 | `QColor('#ff6d00')` (강조 레인) | `QColor(theme.HIGHLIGHT)` |
| 147 | `QPen(QColor('#ff6d00'), 2)` | `QPen(QColor(theme.HIGHLIGHT), 2)` |
| 148 | `QColor(255, 109, 0, 45)` (강조 채움) | 유지 (HIGHLIGHT의 알파 버전 — 그대로 둠) |
| 155 | `QPen(QColor('#e65100'), 2)` (호버 선) | `QPen(QColor(theme.HIGHLIGHT), 2)` |
| 160 | `QColor('#e65100')` (호버 시간 텍스트) | `QColor(theme.HIGHLIGHT)` |

- [ ] **Step 2: 검증 — 하드코딩 색이 없어야 함**

Run: `grep -n "QColor('#" ui/timeline_widget.py`
Expected: 출력 없음 (exit 1)

- [ ] **Step 3: 기존 테스트 통과 확인**

Run: `python3 -m pytest tests/ -v`
Expected: all passed

- [ ] **Step 4: 커밋**

```bash
git add ui/timeline_widget.py
git commit -m "feat: 타임라인 색을 다크 테마 상수로 교체 (유지=민트, 제거=다크레드)"
```

---

### Task 4: `ui/help_dialog.py` 다크 대응

**Files:**
- Modify: `ui/help_dialog.py:59-63`

- [ ] **Step 1: import 추가 및 브라우저 스타일 교체**

파일 상단에 추가:

```python
from ui import theme
```

62행의 `browser.setStyleSheet(...)`을 교체:

```python
        browser.setStyleSheet(
            f'color: {theme.TEXT}; background: {theme.PANEL_DEEP}; '
            f'border: 1px solid {theme.BORDER}; border-radius: 8px; padding: 8px;'
        )
```

`_HELP_HTML`은 색을 지정하지 않으므로(순수 시맨틱 HTML) 수정 불필요 — `<h2>/<h3>/<b>` 색은 브라우저 위젯의 `color`를 상속한다.

- [ ] **Step 2: 육안 확인**

Run: `python3 main.py` → ❓ 버튼 클릭
Expected: 도움말 다이얼로그가 다크 배경 + 밝은 텍스트로 표시. 확인 후 종료.

- [ ] **Step 3: 커밋**

```bash
git add ui/help_dialog.py
git commit -m "feat: 도움말 다이얼로그 다크 테마 적용"
```

---

### Task 5: `ui/main_window.py` 인라인 스타일 전면 교체

가장 큰 태스크. `setStyleSheet` 호출 ~48곳의 라이트 색을 테마 상수 참조로 바꾼다.
**위젯 생성·배치·시그널 코드는 절대 건드리지 않는다. 문자열 안의 색/배경/테두리 값만 바꾼다.**

**Files:**
- Modify: `ui/main_window.py`

- [ ] **Step 1: import 추가**

```python
from ui import theme
```

- [ ] **Step 2: 색 매핑표에 따라 전체 교체**

각 `setStyleSheet('...')`를 f-string으로 바꾸고(`setStyleSheet(f'...')`), 아래 매핑표대로 치환한다. 매핑표는 파일 내 **모든** hex를 포괄한다 (`grep -o "#[0-9a-fA-F]\{3,6\}" ui/main_window.py | sort -u`로 확인된 전수):

| 기존 (라이트) | 변경 (테마 상수) | 용도 |
|---|---|---|
| `#111111` | `{theme.TEXT}` | 기본 텍스트 |
| `#333333`, `#333` | `{theme.TEXT_STRONG}` | 강조 텍스트 |
| `#444444`, `#555555`, `#555` | `{theme.TEXT_SUB}` | 보조 텍스트 |
| `#888`, `#999`, `#aaaaaa`, `#bbb` | `{theme.TEXT_DIM}` | 힌트·비활성 텍스트 |
| `#6b7785`, `#586471` | `{theme.TEXT_SUB}` | 회청색 보조 텍스트 |
| `#ccc`, `#ddd`, `#d0d0d0`, `#d8d8d8`, `#c8c8c8`, `#c0c0c0`, `#b0b0b0`, `#e0e0e0`, `#e2e2e2`, `#e4e4e4` | `{theme.BORDER}` | 테두리·구분선 |
| `#e8e8e8`, `#ececec` | `{theme.FIELD}` | 비활성 배지·버튼 배경 |
| `#f0f0f0`, `#f2f2f2`, `#f4f4f4`, `#f5f5f5`, `#f8f8f8`, `#fafafa` | `{theme.PANEL}` | 패널·박스 배경 |
| `white`, `#fff`, `#ffffff` (background 위치) | `{theme.PANEL_DEEP}` | 리스트·입력란 배경 |
| `white` (액센트 버튼 위 `color:` 위치) | `{theme.ACCENT_TEXT}` | 민트 버튼 텍스트 |
| `#0066cc` | `{theme.ACCENT}` | 주 액센트 (파랑→민트) |
| `#0055cc`, `#0099ff` | `{theme.ACCENT_HOVER}` | 액센트 hover |
| `#0055aa` | `{theme.ACCENT_DIM}` | 액센트 pressed |
| `#e8f0fe`, `#dde8ff`, `#f0f4ff`, `#99bbee` | `{theme.ACCENT_TINT}` | 옅은 액센트 배경(드롭존 활성 등) |
| `#28a745` | `{theme.SUCCESS}` | 성공/시작 계열 |
| `#218838` | `{theme.SUCCESS_DIM}` | 성공 hover |
| `#dc3545` | `{theme.DANGER}` | 취소·위험 |
| `#c82333` | `{theme.DANGER_DIM}` | 취소 hover |
| `#6f42c1`, `#7048e8` | `{theme.AI_ACCENT}` | 보라(자막 복사·AI) |
| `#5f3dc4`, `#5a32a3` | `{theme.AI_ACCENT_DIM}` | 보라 hover/pressed |
| `#17a2b8` | `{theme.ACCENT}` | 청록 버튼 → 민트 통합 |
| `#138496` | `{theme.ACCENT_DIM}` | 위 hover |
| `#fff3d6` | `{theme.FIELD}` | 옅은 노랑 배경 → 필드 |

주의:
- QSS 문자열이 이미 f-string이거나 `.format()`을 쓰는 곳(916행, 1011행)은 기존 포맷 방식과 충돌하지 않게 중괄호 이스케이프(`{{ }}`)를 확인한다.
- f-string으로 바꿀 때 QSS의 리터럴 중괄호는 `{{ }}`로 이스케이프해야 한다 (예: `QPushButton {{ color: {theme.TEXT}; }}`).
- 판단이 필요한 경계 사례(예: 같은 hex가 border와 background에 둘 다 쓰인 경우)는 위 표의 "용도" 열을 기준으로 문맥에 맞는 상수를 고른다.

- [ ] **Step 3: 검증 — 라이트 hex 잔재 0건**

Run: `grep -n "#[0-9a-fA-F]\{3,6\}" ui/main_window.py`
Expected: 출력 없음 (모든 색이 theme 상수 경유). 남아 있으면 매핑표로 돌아가 마저 교체.

- [ ] **Step 4: 문법 검증 + 기존 테스트**

Run: `python3 -c "import ast; ast.parse(open('ui/main_window.py').read())" && python3 -m pytest tests/ -v`
Expected: 문법 OK, all passed

- [ ] **Step 5: 실행 육안 확인**

Run: `python3 main.py`
확인 목록 (스펙 검증 절차):
- 설정 화면: 드롭존 점선/호버, 클립 목록, 슬라이더(민트 채움), 콤보박스, 체크박스, "작업 시작" 버튼(민트 채움 + 진녹 텍스트)
- 단계 표시줄: 활성=민트 pill, 비활성=회색
- 작업 화면: 진행바(민트), 일시정지/취소 버튼, 자막 로그(다크 배경 모노톤)
- 결과 화면: 내보내기 버튼 3종(민트 채움 / 민트 테두리 / 보라 테두리), 이벤트·프로젝트명 입력란
- AI 섹션 펼침: 입력란·버튼·리스트 가독성
- 분석 중 잠금 상태(비활성 위젯)가 다크 배경에서 구분되는지

- [ ] **Step 6: 커밋**

```bash
git add ui/main_window.py
git commit -m "feat: 메인 윈도우 인라인 스타일 전면 다크 테마 전환"
```

---

### Task 6: 스크린샷 재생성 + 최종 검증

**Files:**
- Modify: `docs/images/1_settings.png`, `docs/images/2_work.png`, `docs/images/3_result.png` (재생성)

- [ ] **Step 1: 스크린샷 생성기 확인**

Run: `grep -n "#[0-9a-fA-F]\{3,6\}" docs/make_screenshots.py`
Expected: 출력 없음이면 그대로 진행. 색이 있으면 위 매핑표대로 교체 후 진행.

- [ ] **Step 2: 스크린샷 재생성**

Run: `python3 docs/make_screenshots.py`
Expected: `docs/images/1_settings.png`, `2_work.png`, `3_result.png` 갱신. 각 파일을 열어 승인된 목업(`.superpowers/brainstorm/29735-1787485180/content/full-mockup.html`)과 느낌 대조.

- [ ] **Step 3: 전체 테스트**

Run: `python3 -m pytest tests/ -v`
Expected: all passed

- [ ] **Step 4: CHANGELOG 갱신**

`docs/CHANGELOG.md` 최상단(`---` 이후 첫 항목 위)에 추가:

```markdown
## [0.10.0] — 2026-08-23

### 변경
- **다크 테마 전환** — 전체 UI를 "프로 다크 + 민트(#2DD4BF) 액센트"로 재디자인. 색 정의를 `ui/theme.py` 단일 모듈로 집중(하드코딩 제거). 타임라인 유지=민트/제거=다크레드/자막=옐로우. 레이아웃·기능 변경 없음.
```

- [ ] **Step 5: 커밋**

```bash
git add docs/images/ docs/CHANGELOG.md
git commit -m "docs: 다크 테마 스크린샷 재생성 및 CHANGELOG 갱신"
```
