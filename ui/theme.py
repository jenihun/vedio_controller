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
AI_ACCENT_TEXT = '#FFFFFF'  # 보라 배경 위 텍스트
AI_ACCENT_TINT = 'rgba(167, 139, 250, 0.15)'  # AI_ACCENT 의 옅은 배경

# ── 전역 QSS ──────────────────────────────────────────────────────
# 위젯 타입 셀렉터를 유지해야 macOS 네이티브 렌더링 버그(0.7.0 참고)를
# 계속 회피할 수 있다. 셀렉터 삭제 금지 — 색만 다크 값.
GLOBAL_QSS = f"""
    QWidget          {{ color: {TEXT}; background: {BG}; }}
    QLabel           {{ color: {TEXT}; background: transparent; }}
    QCheckBox        {{ color: {TEXT}; background: transparent; }}
    QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid {BORDER};
                            border-radius: 3px; background: {FIELD}; }}
    QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
    QCheckBox::indicator:disabled {{ border-color: {FIELD}; background: {PANEL}; }}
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
    QScrollBar:horizontal         {{ background: {BG}; height: 8px; }}
    QScrollBar::handle:horizontal {{ background: {BORDER}; border-radius: 4px; }}
    QScrollArea      {{ border: none; }}
    QDialog          {{ background: {BG}; }}
    QMessageBox      {{ background: {PANEL}; }}
    QPushButton      {{ color: {TEXT}; background: {FIELD};
                        border: 1px solid {BORDER}; border-radius: 6px; padding: 4px 10px; }}
    QPushButton:hover {{ background: {BORDER}; }}
    QPushButton:pressed {{ background: {PANEL}; }}
"""
