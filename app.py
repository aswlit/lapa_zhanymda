"""Лапа жанымда — жоғалған және табылған жануарлар қосымшасы (PySide6 + SQLite).

v2.0: жаңа басты бет, жарық/қараңғы тақырып, жылдам пернелер, CSV экспорт,
контекстік мәзір, тікелей (live) ЖИ іздеу.
"""
import sys
import datetime as dt
from PySide6.QtCore import Qt, QDate, QRectF, QSettings, QVariantAnimation, QEasingCurve, Signal
from PySide6.QtGui import QColor, QPainter, QFont, QKeySequence, QShortcut, QGuiApplication
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFormLayout, QGridLayout, QFrame,
    QPushButton, QLabel, QLineEdit, QComboBox, QTableWidget, QTableWidgetItem, QStackedWidget, QDialog,
    QDateEdit, QTextEdit, QMessageBox, QSlider, QHeaderView, QAbstractItemView, QScrollArea, QMenu,
    QFileDialog, QGraphicsDropShadowEffect)
import core

# ----------------------------------------------------------------------------------------------
# Тақырыптар (түстер)
# ----------------------------------------------------------------------------------------------
THEMES = {
    "light": dict(bg="#fbf5e9", card="#ffffff", text="#23301f", muted="#6f7a69", primary="#1f5a2e",
                  hero1="#1f5a2e", hero2="#3f9d57", sel="#2f7a42", accent="#f4511e", accent2="#d84315",
                  border="#e8dec6", alt="#f7f1e3", side="#17421f", input="#ffffff", lost_bg="#fde4dc",
                  found_bg="#dff0d8", found_fg="#1f5a2e", ok_bg="#e8f2d9", danger="#d32f2f", chart2="#8bb58f"),
    "dark": dict(bg="#101a15", card="#1a2a21", text="#eaf2e6", muted="#9db39f", primary="#5cc57a",
                 hero1="#1d5a30", hero2="#2f8a4a", sel="#2f8a4a", accent="#ff7043", accent2="#ff8a65",
                 border="#2c4234", alt="#213328", side="#0b120e", input="#14221b", lost_bg="#3d2219",
                 found_bg="#1f3d29", found_fg="#7fd491", ok_bg="#1f3a29", danger="#ff6b6b", chart2="#3d6b4a"),
}
T = dict(THEMES["light"])  # ағымдағы тақырып (барлық виджет осыдан оқиды)
EMOJI = {"Мысық": "🐱", "Ит": "🐶", "Тоты құс": "🦜", "Басқа": "🐾"}


def build_style(t):
    return f"""
* {{ font-family: "Segoe UI", "Inter", "Noto Sans", Arial, sans-serif; }}
QMainWindow, QDialog, QMessageBox {{ background:{t['bg']}; }}
QWidget#page, QScrollArea {{ background:{t['bg']}; }}
QScrollArea {{ border:none; }}
QLabel {{ color:{t['text']}; }}
QToolTip {{ background:{t['card']}; color:{t['text']}; border:1px solid {t['border']}; padding:4px; }}

/* --- сайдбар --- */
QWidget#side {{ background:{t['side']}; }}
QLabel#logoName {{ color:white; font-size:19px; font-weight:bold; }}
QLabel#logoSub {{ color:#a9c9b0; font-size:11px; }}
QLabel#logoIcon {{ font-size:34px; color:white; }}
QPushButton#nav {{ color:#e6f0e3; background:transparent; text-align:left; padding:12px 16px;
                  border:none; border-radius:10px; font-size:14px; }}
QPushButton#nav:hover {{ background:rgba(255,255,255,26); }}
QPushButton#nav:checked {{ background:rgba(255,255,255,46); color:white; font-weight:bold; }}

/* --- мәтін --- */
QLabel#h1 {{ font-size:24px; font-weight:bold; color:{t['primary']}; }}
QLabel#h2 {{ font-size:16px; font-weight:bold; color:{t['text']}; }}
QLabel#muted {{ color:{t['muted']}; font-size:12px; }}
QLabel#statNum {{ font-size:28px; font-weight:bold; color:{t['text']}; }}
QLabel#petName {{ font-size:15px; font-weight:bold; color:{t['text']}; }}
QLabel#err {{ color:{t['danger']}; font-weight:bold; }}
QLabel#info {{ background:{t['ok_bg']}; color:{t['text']}; border-radius:10px; padding:12px; }}

/* --- карточкалар --- */
QFrame#card {{ background:{t['card']}; border:1px solid {t['border']}; border-radius:14px; }}
QFrame#petcard {{ background:{t['card']}; border:1px solid {t['border']}; border-radius:12px; }}
QFrame#petcard:hover {{ border:1px solid {t['primary']}; background:{t['alt']}; }}
QLabel#petIcon {{ background:{t['alt']}; border-radius:23px; font-size:22px; }}
QLabel#statIcon {{ border-radius:12px; font-size:22px; }}
QLabel#statIcon[tone="all"] {{ background:{t['ok_bg']}; }}
QLabel#statIcon[tone="lost"] {{ background:{t['lost_bg']}; }}
QLabel#statIcon[tone="found"] {{ background:{t['found_bg']}; }}
QLabel#badgeLost {{ background:{t['lost_bg']}; color:{t['accent']}; border-radius:9px;
                    padding:3px 10px; font-weight:bold; font-size:11px; }}
QLabel#badgeFound {{ background:{t['found_bg']}; color:{t['found_fg']}; border-radius:9px;
                     padding:3px 10px; font-weight:bold; font-size:11px; }}

/* --- hero --- */
QFrame#hero {{ border-radius:20px; background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
               stop:0 {t['hero1']}, stop:1 {t['hero2']}); }}
QLabel#heroTitle {{ color:white; font-size:34px; font-weight:bold; }}
QLabel#heroSmall {{ color:#cfe8d3; font-size:13px; font-weight:600; }}
QLabel#heroSub {{ color:#e4f2e6; font-size:14px; }}
QLabel#heroArt {{ color:white; font-size:88px; }}
QPushButton#heroPrimary {{ background:white; color:#1f5a2e; border:none; border-radius:10px;
                           padding:11px 20px; font-weight:bold; font-size:14px; }}
QPushButton#heroPrimary:hover {{ background:#fff3e0; }}
QPushButton#heroGhost {{ background:rgba(255,255,255,36); color:white; border:1px solid rgba(255,255,255,120);
                         border-radius:10px; padding:11px 20px; font-weight:bold; font-size:14px; }}
QPushButton#heroGhost:hover {{ background:rgba(255,255,255,70); }}

/* --- батырмалар --- */
QPushButton#main {{ background:{t['accent']}; color:white; border:none; border-radius:10px;
                    padding:10px 18px; font-weight:bold; }}
QPushButton#main:hover {{ background:{t['accent2']}; }}
QPushButton#alt {{ background:{t['card']}; color:{t['primary']}; border:1px solid {t['border']};
                   border-radius:10px; padding:10px 16px; font-weight:600; }}
QPushButton#alt:hover {{ border:1px solid {t['primary']}; background:{t['alt']}; }}
QPushButton#danger {{ background:{t['card']}; color:{t['danger']}; border:1px solid {t['border']};
                      border-radius:10px; padding:10px 16px; font-weight:600; }}
QPushButton#danger:hover {{ border:1px solid {t['danger']}; background:{t['alt']}; }}
QPushButton#link {{ background:transparent; color:{t['primary']}; border:none; font-weight:bold; padding:4px; }}
QPushButton#link:hover {{ color:{t['accent']}; }}

/* --- енгізу өрістері --- */
QLineEdit, QComboBox, QTextEdit, QDateEdit {{ background:{t['input']}; color:{t['text']};
    border:1px solid {t['border']}; border-radius:8px; padding:7px 10px; selection-background-color:{t['sel']}; }}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QDateEdit:focus {{ border:1px solid {t['primary']}; }}
QComboBox QAbstractItemView {{ background:{t['card']}; color:{t['text']}; border:1px solid {t['border']};
    selection-background-color:{t['sel']}; selection-color:white; }}

/* --- кесте --- */
QTableWidget {{ background:{t['card']}; color:{t['text']}; border:1px solid {t['border']}; border-radius:12px;
    gridline-color:transparent; alternate-background-color:{t['alt']};
    selection-background-color:{t['sel']}; selection-color:white; }}
QTableWidget::item {{ padding:6px; }}
QHeaderView::section {{ background:{t['hero1']}; color:white; padding:9px; border:none; font-weight:bold; }}
QTableCornerButton::section {{ background:{t['hero1']}; border:none; }}

/* --- слайдер --- */
QSlider::groove:horizontal {{ height:6px; background:{t['border']}; border-radius:3px; }}
QSlider::sub-page:horizontal {{ background:{t['sel']}; border-radius:3px; }}
QSlider::handle:horizontal {{ background:{t['accent']}; width:16px; height:16px; margin:-5px 0; border-radius:8px; }}

/* --- мәзір, scrollbar, status --- */
QMenu {{ background:{t['card']}; color:{t['text']}; border:1px solid {t['border']}; padding:6px; border-radius:8px; }}
QMenu::item {{ padding:8px 22px; border-radius:6px; }}
QMenu::item:selected {{ background:{t['sel']}; color:white; }}
QScrollBar:vertical {{ background:transparent; width:11px; margin:2px; }}
QScrollBar::handle:vertical {{ background:{t['border']}; border-radius:4px; min-height:30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:transparent; height:11px; margin:2px; }}
QScrollBar::handle:horizontal {{ background:{t['border']}; border-radius:4px; min-width:30px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width:0; }}
QStatusBar {{ background:{t['card']}; color:{t['muted']}; border-top:1px solid {t['border']}; }}
"""


def apply_theme(name):
    T.clear()
    T.update(THEMES.get(name, THEMES["light"]))
    QApplication.instance().setStyleSheet(build_style(T))


# ----------------------------------------------------------------------------------------------
# Көмекші функциялар
# ----------------------------------------------------------------------------------------------
def shadow(w, blur=24, dy=4, alpha=40):
    e = QGraphicsDropShadowEffect(w)
    e.setBlurRadius(blur)
    e.setOffset(0, dy)
    e.setColor(QColor(0, 0, 0, alpha))
    w.setGraphicsEffect(e)


def button(text, name, cb=None, tip=None):
    b = QPushButton(text)
    b.setObjectName(name)
    b.setCursor(Qt.PointingHandCursor)
    if tip:
        b.setToolTip(tip)
    if cb:
        b.clicked.connect(lambda _=False: cb())
    return b


def card():
    f = QFrame()
    f.setObjectName("card")
    return f


def page_header(title, sub=""):
    w = QWidget()
    l = QVBoxLayout(w)
    l.setContentsMargins(0, 0, 0, 0)
    l.setSpacing(2)
    h = QLabel(title)
    h.setObjectName("h1")
    l.addWidget(h)
    if sub:
        s = QLabel(sub)
        s.setObjectName("muted")
        s.setWordWrap(True)
        l.addWidget(s)
    return w


def clear_layout(lay):
    while lay.count():
        it = lay.takeAt(0)
        w = it.widget()
        if w is not None:
            w.setParent(None)
            w.deleteLater()
        elif it.layout() is not None:
            clear_layout(it.layout())


def scrolled(widget):
    s = QScrollArea()
    s.setWidgetResizable(True)
    s.setFrameShape(QFrame.NoFrame)
    s.setWidget(widget)
    return s


def make_table(headers):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setAlternatingRowColors(True)
    t.setShowGrid(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.horizontalHeader().setHighlightSections(False)
    t.verticalHeader().hide()
    t.verticalHeader().setDefaultSectionSize(38)
    return t


def cell(text, center=False, color=None, bold=False):
    it = QTableWidgetItem(str(text))
    if center:
        it.setTextAlignment(Qt.AlignCenter)
    if color:
        it.setForeground(QColor(color))
    if bold:
        f = it.font()
        f.setBold(True)
        it.setFont(f)
    return it


# ----------------------------------------------------------------------------------------------
# Хабарландыру қосу / өзгерту терезесі
# ----------------------------------------------------------------------------------------------
COLORS = ["ақ", "қара", "сұр", "сары", "қызыл", "жасыл", "қоңыр"]
DISTRICTS = ["Есіл", "Сарыарқа", "Алматы", "Байқоңыр"]


def editable_combo(items, placeholder):
    c = QComboBox()
    c.setEditable(True)
    c.addItems(items)
    c.setCurrentIndex(-1)
    c.lineEdit().setPlaceholderText(placeholder)
    return c


class PetDialog(QDialog):
    def __init__(self, parent=None, pet=None):
        super().__init__(parent)
        self.setWindowTitle("Хабарландыруды өзгерту" if pet else "Жаңа хабарландыру")
        self.setMinimumWidth(480)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(14)
        lay.addWidget(page_header("✏️ Өзгерту" if pet else "🐾 Жаңа хабарландыру",
                                  "Мәліметті нақты толтырыңыз — ЖИ дәл осыларды салыстырады"))

        self.kind = QComboBox()
        self.kind.addItems(core.KINDS)
        self.status = QComboBox()
        self.status.addItems(core.STATUSES)
        self.name = QLineEdit()
        self.name.setPlaceholderText("Белгісіз болса бос қалдырыңыз")
        self.color = editable_combo(COLORS, "мысалы: сұр")
        self.district = editable_combo(DISTRICTS, "мысалы: Есіл")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.date.setDisplayFormat("yyyy-MM-dd")
        self.date.setMaximumDate(QDate.currentDate())
        self.desc = QTextEdit()
        self.desc.setFixedHeight(84)
        self.desc.setPlaceholderText("Белгілері: жағасы, жолақтары, мінезі… (кемінде 5 таңба)")
        self.contact = QLineEdit()
        self.contact.setPlaceholderText("87011112233")

        form = QFormLayout()
        form.setSpacing(10)
        for t, w in (("Жануар түрі", self.kind), ("Мәртебесі", self.status), ("Аты", self.name),
                     ("Түсі", self.color), ("Аудан", self.district), ("Күні", self.date),
                     ("Сипаттама", self.desc), ("Байланыс", self.contact)):
            form.addRow(t, w)
        lay.addLayout(form)

        self.err = QLabel()
        self.err.setObjectName("err")
        self.err.setWordWrap(True)
        self.err.hide()
        lay.addWidget(self.err)

        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(button("Бас тарту", "alt", self.reject))
        row.addWidget(button("💾 Сақтау", "main", self.check))
        lay.addLayout(row)

        if pet:
            self.kind.setCurrentText(pet["kind"])
            self.status.setCurrentText(pet["status"])
            self.name.setText(pet["name"])
            self.color.setCurrentText(pet["color"])
            self.district.setCurrentText(pet["district"])
            self.contact.setText(pet["contact"])
            self.date.setDate(QDate.fromString(pet["date"], "yyyy-MM-dd"))
            self.desc.setPlainText(pet["description"])

    def data(self):
        return {"kind": self.kind.currentText(), "status": self.status.currentText(),
                "name": self.name.text().strip() or "Атаусыз", "color": self.color.currentText(),
                "district": self.district.currentText(), "date": self.date.date().toString("yyyy-MM-dd"),
                "description": self.desc.toPlainText(), "contact": self.contact.text()}

    def check(self):
        err = core.validate(self.data())
        if err:
            self.err.setText("⚠️ " + err)
            self.err.show()
        else:
            self.accept()


# ----------------------------------------------------------------------------------------------
# Басты бет виджеттері
# ----------------------------------------------------------------------------------------------
class StatCard(QFrame):
    """Санау анимациясы бар статистика карточкасы."""
    def __init__(self, icon, title, tone):
        super().__init__()
        self.setObjectName("card")
        shadow(self, 18, 3, 28)
        l = QHBoxLayout(self)
        l.setContentsMargins(16, 14, 16, 14)
        l.setSpacing(14)
        ic = QLabel(icon)
        ic.setObjectName("statIcon")
        ic.setProperty("tone", tone)
        ic.setFixedSize(48, 48)
        ic.setAlignment(Qt.AlignCenter)
        col = QVBoxLayout()
        col.setSpacing(0)
        self.num = QLabel("0")
        self.num.setObjectName("statNum")
        cap = QLabel(title)
        cap.setObjectName("muted")
        col.addWidget(self.num)
        col.addWidget(cap)
        l.addWidget(ic)
        l.addLayout(col)
        l.addStretch()
        self._v = 0
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(700)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(lambda v: self.num.setText(str(int(v))))

    def set_value(self, n, replay=False):
        if replay:
            self._v = 0
        self.anim.stop()
        self.anim.setStartValue(self._v)
        self.anim.setEndValue(n)
        self._v = n
        self.anim.start()


class PetCard(QFrame):
    """Басуға болатын хабарландыру карточкасы."""
    clicked = Signal(int)

    def __init__(self, pet):
        super().__init__()
        self.pid = pet["id"]
        self.setObjectName("petcard")
        self.setCursor(Qt.PointingHandCursor)
        l = QHBoxLayout(self)
        l.setContentsMargins(14, 12, 14, 12)
        l.setSpacing(12)
        ic = QLabel(EMOJI.get(pet["kind"], "🐾"))
        ic.setObjectName("petIcon")
        ic.setFixedSize(46, 46)
        ic.setAlignment(Qt.AlignCenter)
        col = QVBoxLayout()
        col.setSpacing(1)
        n = QLabel(pet["name"])
        n.setObjectName("petName")
        s = QLabel(f"{pet['kind']} · {pet['color']} · {pet['district']}")
        s.setObjectName("muted")
        col.addWidget(n)
        col.addWidget(s)
        right = QVBoxLayout()
        right.setSpacing(4)
        lost = pet["status"] == "Жоғалған"
        b = QLabel(pet["status"])
        b.setObjectName("badgeLost" if lost else "badgeFound")
        b.setAlignment(Qt.AlignCenter)
        d = QLabel(pet["date"])
        d.setObjectName("muted")
        d.setAlignment(Qt.AlignRight)
        right.addWidget(b, 0, Qt.AlignRight)
        right.addWidget(d)
        l.addWidget(ic)
        l.addLayout(col, 1)
        l.addLayout(right)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.pid)
        super().mousePressEvent(e)


class Home(QWidget):
    def __init__(self, nav):
        super().__init__()
        self.setObjectName("page")
        self.nav = nav
        self.sug_id = None
        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 24)
        v.setSpacing(18)

        # --- hero ---
        hero = QFrame()
        hero.setObjectName("hero")
        shadow(hero, 30, 6, 55)
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(30, 26, 30, 26)
        left = QVBoxLayout()
        left.setSpacing(6)
        self.hello = QLabel()
        self.hello.setObjectName("heroSmall")
        title = QLabel("🐾 Лапа жанымда")
        title.setObjectName("heroTitle")
        sub = QLabel("Жоғалған және табылған үй жануарларын бір жерге жинап, жасанды интеллект көмегімен "
                     "иесіне тез қауыштырамыз.")
        sub.setObjectName("heroSub")
        sub.setWordWrap(True)
        btns = QHBoxLayout()
        btns.setSpacing(10)
        btns.addWidget(button("＋  Хабарландыру қосу", "heroPrimary", nav["add"], "Ctrl+N"))
        btns.addWidget(button("🤖  Сәйкестік табу", "heroGhost", nav["match"], "Ctrl+3"))
        btns.addStretch()
        left.addWidget(self.hello)
        left.addWidget(title)
        left.addWidget(sub)
        left.addSpacing(10)
        left.addLayout(btns)
        art = QLabel("🐕\n🐈")
        art.setObjectName("heroArt")
        art.setAlignment(Qt.AlignCenter)
        hl.addLayout(left, 1)
        hl.addWidget(art)
        v.addWidget(hero)

        # --- статистика ---
        row = QHBoxLayout()
        row.setSpacing(14)
        self.s_all = StatCard("📋", "Барлық хабарландыру", "all")
        self.s_lost = StatCard("🔍", "Жоғалған", "lost")
        self.s_found = StatCard("💚", "Табылған", "found")
        for s in (self.s_all, self.s_lost, self.s_found):
            row.addWidget(s, 1)
        v.addLayout(row)

        # --- ЖИ ұсынысы ---
        self.sug = card()
        sl = QHBoxLayout(self.sug)
        sl.setContentsMargins(18, 14, 18, 14)
        sl.setSpacing(14)
        ico = QLabel("🤖")
        ico.setStyleSheet("font-size:26px")
        self.sug_text = QLabel()
        self.sug_text.setWordWrap(True)
        sl.addWidget(ico)
        sl.addWidget(self.sug_text, 1)
        sl.addWidget(button("Толығырақ →", "alt", self.open_suggestion))
        v.addWidget(self.sug)

        # --- соңғы хабарландырулар ---
        head = QHBoxLayout()
        h2 = QLabel("Соңғы хабарландырулар")
        h2.setObjectName("h2")
        head.addWidget(h2)
        head.addStretch()
        head.addWidget(button("Барлығын көру →", "link", nav["listings"]))
        v.addLayout(head)
        self.recent = QVBoxLayout()
        self.recent.setSpacing(8)
        v.addLayout(self.recent)

        # --- қалай жұмыс істейді ---
        how = card()
        hw = QHBoxLayout(how)
        hw.setContentsMargins(18, 16, 18, 16)
        hw.setSpacing(18)
        for emo, t, d in (("1️⃣", "Хабарландыру қосыңыз", "Жоғалған не табылған жануар туралы жазыңыз"),
                          ("2️⃣", "ЖИ сәйкестікті табады", "Түрі, түсі, ауданы, күні және сипаттамасы салыстырылады"),
                          ("3️⃣", "Иесімен байланысыңыз", "Ең қолайлы нұсқаның телефонын көшіріп алыңыз")):
            c = QVBoxLayout()
            c.setSpacing(2)
            a = QLabel(f"{emo}  {t}")
            a.setObjectName("petName")
            b = QLabel(d)
            b.setObjectName("muted")
            b.setWordWrap(True)
            c.addWidget(a)
            c.addWidget(b)
            hw.addLayout(c, 1)
        v.addWidget(how)
        v.addStretch()

    def open_suggestion(self):
        if self.sug_id is not None:
            self.nav["suggest"](self.sug_id)

    def refresh(self, replay=False):
        h = dt.datetime.now().hour
        greet = "Қайырлы таң" if h < 12 else "Қайырлы күн" if h < 18 else "Қайырлы кеш"
        self.hello.setText(f"{greet}!  ·  {dt.date.today().strftime('%d.%m.%Y')}")
        pets = core.search()
        lost = [p for p in pets if p["status"] == "Жоғалған"]
        found = [p for p in pets if p["status"] == "Табылған"]
        self.s_all.set_value(len(pets), replay)
        self.s_lost.set_value(len(lost), replay)
        self.s_found.set_value(len(found), replay)

        clear_layout(self.recent)
        for p in pets[:5]:
            c = PetCard(p)
            c.clicked.connect(self.nav["open"])
            self.recent.addWidget(c)
        if not pets:
            e = QLabel("Әзірге хабарландыру жоқ. Бірінші болып қосыңыз 🐾")
            e.setObjectName("muted")
            self.recent.addWidget(e)

        self.sug.hide()
        self.sug_id = None
        if lost and found:
            l0 = lost[0]
            best = core.rank(l0, found)[0]
            self.sug_id = l0["id"]
            self.sug_text.setText(
                f"<b>ЖИ ұсынысы:</b> «{l0['name']}» (№{l0['id']}) үшін ең қолайлы табылған жануар — "
                f"<b>№{best['pet']['id']}</b>, сәйкестік <b>{best['score'] * 100:.0f}%</b>.")
            self.sug.show()


# ----------------------------------------------------------------------------------------------
# Хабарландырулар беті
# ----------------------------------------------------------------------------------------------
class Listings(QWidget):
    def __init__(self, on_change, on_match, toast):
        super().__init__()
        self.setObjectName("page")
        self.on_change, self.on_match, self.toast = on_change, on_match, toast
        self.rows, self.by_id = [], {}
        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 20)
        v.setSpacing(12)
        v.addWidget(page_header("Хабарландырулар",
                                "Екі рет басу — өзгерту · оң жақ батырма — мәзір · Delete — жою"))

        top = QHBoxLayout()
        top.setSpacing(8)
        self.q = QLineEdit()
        self.q.setPlaceholderText("🔎  Іздеу: аты, түсі, ауданы…  (Ctrl+F)")
        self.q.setClearButtonEnabled(True)
        self.f = QComboBox()
        self.f.addItems(["Барлық мәртебе"] + core.STATUSES)
        self.k = QComboBox()
        self.k.addItems(["Барлық түр"] + core.KINDS)
        top.addWidget(self.q, 1)
        top.addWidget(self.f)
        top.addWidget(self.k)
        v.addLayout(top)

        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.count = QLabel()
        self.count.setObjectName("muted")
        bar.addWidget(self.count)
        bar.addStretch()
        bar.addWidget(button("⬇ CSV", "alt", self.export, "Көрінетін тізімді CSV-ге сақтау (Excel)"))
        bar.addWidget(button("🗑 Жою", "danger", self.remove, "Delete"))
        bar.addWidget(button("✏️ Өзгерту", "alt", self.edit))
        bar.addWidget(button("＋ Қосу", "main", self.add, "Ctrl+N"))
        v.addLayout(bar)

        self.t = make_table(["№", "Мәртебе", "Түрі", "Аты", "Түсі", "Аудан", "Күні", "Байланыс"])
        self.t.horizontalHeader().setSortIndicator(6, Qt.DescendingOrder)
        self.t.setContextMenuPolicy(Qt.CustomContextMenu)
        self.t.customContextMenuRequested.connect(self.menu)
        self.t.itemDoubleClicked.connect(lambda _: self.edit())
        v.addWidget(self.t, 1)

        self.empty = QLabel("Ештеңе табылмады 🐾\nІздеуді немесе сүзгіні өзгертіп көріңіз")
        self.empty.setObjectName("muted")
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.hide()
        v.addWidget(self.empty, 1)

        sc = QShortcut(QKeySequence("Delete"), self.t)
        sc.setContext(Qt.WidgetShortcut)
        sc.activated.connect(self.remove)

        self.q.textChanged.connect(self.refresh)
        self.f.currentTextChanged.connect(self.refresh)
        self.k.currentTextChanged.connect(self.refresh)

    def refresh(self):
        st = "" if self.f.currentIndex() == 0 else self.f.currentText()
        rows = core.search(self.q.text().strip(), st)
        if self.k.currentIndex() > 0:
            rows = [r for r in rows if r["kind"] == self.k.currentText()]
        self.rows, self.by_id = rows, {r["id"]: r for r in rows}
        self.count.setText(f"Көрсетілді: {len(rows)}")
        self.t.setVisible(bool(rows))
        self.empty.setVisible(not rows)

        self.t.setSortingEnabled(False)
        self.t.setRowCount(len(rows))
        for i, p in enumerate(rows):
            lost = p["status"] == "Жоғалған"
            idi = QTableWidgetItem()
            idi.setData(Qt.DisplayRole, p["id"])
            idi.setData(Qt.UserRole, p["id"])
            idi.setTextAlignment(Qt.AlignCenter)
            self.t.setItem(i, 0, idi)
            self.t.setItem(i, 1, cell("● " + p["status"], color=T["accent"] if lost else T["primary"], bold=True))
            self.t.setItem(i, 2, cell(f"{EMOJI.get(p['kind'], '🐾')} {p['kind']}"))
            for j, k in enumerate(("name", "color", "district", "date", "contact"), start=3):
                self.t.setItem(i, j, cell(p[k]))
        self.t.setSortingEnabled(True)

    # --- таңдалған жол ---
    def pet_at(self, row):
        it = self.t.item(row, 0)
        return self.by_id.get(it.data(Qt.UserRole)) if it else None

    def current(self, warn=True):
        r = self.t.currentRow()
        p = self.pet_at(r) if r >= 0 else None
        if p is None and warn:
            QMessageBox.information(self, "Таңдау", "Алдымен кестеден жолды таңдаңыз")
        return p

    def focus_pet(self, pid):
        self.q.setText("")
        self.f.setCurrentIndex(0)
        self.k.setCurrentIndex(0)
        self.refresh()
        for r in range(self.t.rowCount()):
            if self.pet_at(r) and self.pet_at(r)["id"] == pid:
                self.t.selectRow(r)
                self.t.scrollToItem(self.t.item(r, 0))
                break

    # --- әрекеттер ---
    def add(self):
        d = PetDialog(self)
        if d.exec():
            core.add(d.data())
            self.on_change()
            self.toast("✅ Хабарландыру қосылды")

    def edit(self):
        p = self.current()
        if p:
            d = PetDialog(self, p)
            if d.exec():
                core.update(p["id"], d.data())
                self.on_change()
                self.toast(f"✅ №{p['id']} жаңартылды")

    def remove(self):
        p = self.current()
        if p and QMessageBox.question(self, "Жою", f"№{p['id']} ({p['name']}) хабарландыруын жою керек пе?") == QMessageBox.Yes:
            core.delete(p["id"])
            self.on_change()
            self.toast(f"🗑 №{p['id']} жойылды")

    def copy_phone(self, p):
        QGuiApplication.clipboard().setText(p["contact"])
        self.toast(f"📋 Телефон көшірілді: {p['contact']}")

    def export(self):
        if not self.rows:
            QMessageBox.information(self, "CSV", "Сақтайтын жазба жоқ")
            return
        path, _ = QFileDialog.getSaveFileName(self, "CSV сақтау", "lapa_zhanymda.csv", "CSV (*.csv)")
        if path:
            try:
                n = core.export_csv(self.rows, path)
                self.toast(f"⬇ {n} жазба сақталды: {path}")
            except OSError as e:
                QMessageBox.warning(self, "Қате", f"Файлды сақтау мүмкін болмады:\n{e}")

    def menu(self, pos):
        it = self.t.itemAt(pos)
        if not it:
            return
        self.t.selectRow(it.row())
        p = self.pet_at(it.row())
        if not p:
            return
        m = QMenu(self)
        a_edit = m.addAction("✏️  Өзгерту")
        a_copy = m.addAction("📋  Телефонды көшіру")
        a_match = m.addAction("🤖  Сәйкестік іздеу") if p["status"] == "Жоғалған" else None
        m.addSeparator()
        a_del = m.addAction("🗑  Жою")
        act = m.exec(self.t.viewport().mapToGlobal(pos))
        if act is None:
            return
        if act is a_edit:
            self.edit()
        elif act is a_copy:
            self.copy_phone(p)
        elif a_match is not None and act is a_match:
            self.on_match(p["id"])
        elif act is a_del:
            self.remove()


# ----------------------------------------------------------------------------------------------
# ЖИ іздеу беті
# ----------------------------------------------------------------------------------------------
class BarChart(QWidget):
    """Үздік нұсқалардың ұпайын көрсететін график."""
    def __init__(self):
        super().__init__()
        self.rows = []
        self.setMinimumHeight(190)

    def set_rows(self, rows):
        self.rows = rows[:5]
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.rows:
            p.setPen(QColor(T["muted"]))
            p.drawText(self.rect(), Qt.AlignCenter, "Нәтиже жоқ")
            return
        n = len(self.rows)
        h = self.height() / n
        x0 = 150
        wmax = max(40, self.width() - x0 - 70)
        for i, r in enumerate(self.rows):
            y, bh = i * h + 6, min(26, h - 12)
            p.setPen(QColor(T["text"]))
            p.drawText(QRectF(0, y, x0 - 12, bh), Qt.AlignVCenter | Qt.AlignRight,
                       f"№{r['pet']['id']} {r['pet']['district']}")
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(T["border"]))
            p.drawRoundedRect(QRectF(x0, y, wmax, bh), 6, 6)
            p.setBrush(QColor(T["sel"] if i == 0 else T["chart2"]))
            p.drawRoundedRect(QRectF(x0, y, max(6, wmax * r["score"]), bh), 6, 6)
            p.setPen(QColor(T["text"]))
            p.drawText(QRectF(x0 + wmax + 8, y, 56, bh), Qt.AlignVCenter, f"{r['score'] * 100:.0f}%")


class Match(QWidget):
    MEDALS = ["🥇", "🥈", "🥉"]

    def __init__(self, toast):
        super().__init__()
        self.setObjectName("page")
        self.toast = toast
        self.lost, self.res = [], []
        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 24)
        v.setSpacing(14)
        v.addWidget(page_header("ЖИ арқылы сәйкестік іздеу",
                                "Жоғалған жануарды таңдаңыз — қолайлы табылғандар ұпаймен шығады. Салмақты өзгертсеңіз, нәтиже бірден жаңарады"))

        top = QHBoxLayout()
        top.setSpacing(10)
        self.combo = QComboBox()
        self.combo.setMinimumWidth(260)
        lab = QLabel("Жоғалған жануар:")
        lab.setObjectName("h2")
        top.addWidget(lab)
        top.addWidget(self.combo, 1)
        top.addWidget(button("🔍 Сәйкестікті табу", "main", self.run))
        v.addLayout(top)

        wc = card()
        wl = QVBoxLayout(wc)
        wl.setContentsMargins(18, 14, 18, 14)
        wh = QHBoxLayout()
        t = QLabel("⚖️ Критерийлердің салмағы")
        t.setObjectName("h2")
        wh.addWidget(t)
        sub = QLabel("шешім қабылдау: өлшенген қосынды әдісі (SAW)")
        sub.setObjectName("muted")
        wh.addWidget(sub)
        wh.addStretch()
        wh.addWidget(button("↺ Қалпына келтіру", "link", self.reset_weights))
        wl.addLayout(wh)
        sr = QHBoxLayout()
        sr.setSpacing(18)
        self.sl, self.lb = {}, {}
        for k, w in core.WEIGHTS.items():
            col = QVBoxLayout()
            lbl = QLabel(f"{core.LABELS[k]}: {w}")
            s = QSlider(Qt.Horizontal)
            s.setRange(0, 50)
            s.setValue(w)
            s.valueChanged.connect(lambda val, k=k: self.on_weight(k, val))
            self.sl[k], self.lb[k] = s, lbl
            col.addWidget(lbl)
            col.addWidget(s)
            sr.addLayout(col)
        wl.addLayout(sr)
        v.addWidget(wc)

        self.t = make_table(["Орын", "№", "Түрі", "Түсі", "Аудан", "Күн айырм.", "ЖИ ұқсастығы", "Ұпай"])
        self.t.setMinimumHeight(230)
        self.t.itemSelectionChanged.connect(self.show_expl)
        v.addWidget(self.t)

        cc = card()
        cl = QVBoxLayout(cc)
        cl.setContentsMargins(18, 14, 18, 14)
        ct = QLabel("📊 Үздік 5 нұсқа")
        ct.setObjectName("h2")
        self.chart = BarChart()
        cl.addWidget(ct)
        cl.addWidget(self.chart)
        v.addWidget(cc)

        self.info = QLabel("Жоғалған жануарды таңдаңыз.")
        self.info.setObjectName("info")
        self.info.setWordWrap(True)
        v.addWidget(self.info)
        self.copy_btn = button("📋 Таңдалған жануардың телефонын көшіру", "alt", self.copy_phone)
        v.addWidget(self.copy_btn, 0, Qt.AlignLeft)

        self.combo.currentIndexChanged.connect(lambda _: self.run(quiet=True))

    def on_weight(self, k, val):
        self.lb[k].setText(f"{core.LABELS[k]}: {val}")
        self.run(quiet=True)

    def reset_weights(self):
        for k, s in self.sl.items():
            s.blockSignals(True)
            s.setValue(core.WEIGHTS[k])
            s.blockSignals(False)
            self.lb[k].setText(f"{core.LABELS[k]}: {core.WEIGHTS[k]}")
        self.run(quiet=True)

    def refresh(self):
        keep = self.combo.currentData()
        self.lost = core.search(status="Жоғалған")
        self.combo.blockSignals(True)
        self.combo.clear()
        for p in self.lost:
            self.combo.addItem(f"{EMOJI.get(p['kind'], '🐾')} №{p['id']} {p['name']} — {p['color']}, {p['district']}", p["id"])
        i = self.combo.findData(keep)
        self.combo.setCurrentIndex(i if i >= 0 else 0)
        self.combo.blockSignals(False)
        self.run(quiet=True)

    def select_pet(self, pid):
        i = self.combo.findData(pid)
        if i >= 0:
            self.combo.setCurrentIndex(i)
            self.run(quiet=True)

    def clear_results(self, msg):
        self.res = []
        self.t.setRowCount(0)
        self.chart.set_rows([])
        self.info.setText(msg)
        self.copy_btn.setEnabled(False)

    def run(self, quiet=False):
        if not self.lost or self.combo.currentIndex() < 0:
            self.clear_results("Жоғалған жануар жоқ — алдымен «Хабарландырулар» бетінде қосыңыз.")
            if not quiet:
                QMessageBox.information(self, "Дерек жоқ", "Жоғалған жануар жоқ")
            return
        w = {k: s.value() for k, s in self.sl.items()}
        if sum(w.values()) == 0:
            if not quiet:
                QMessageBox.warning(self, "Қате", "Кемінде бір салмақ 0-ден жоғары болуы керек")
            return
        lost = next((p for p in self.lost if p["id"] == self.combo.currentData()), self.lost[0])
        cands = core.search(status="Табылған")
        if not cands:
            self.clear_results("Табылған жануарлар жоқ.")
            return
        self.res = core.rank(lost, cands, w)
        self.t.setRowCount(len(self.res))
        for i, r in enumerate(self.res):
            p = r["pet"]
            top = i == 0
            vals = (self.MEDALS[i] if i < 3 else str(i + 1), p["id"], p["kind"], p["color"], p["district"],
                    r["days"], f"{r['parts']['ai'] * 100:.0f}%", f"{r['score'] * 100:.0f}%")
            for j, val in enumerate(vals):
                self.t.setItem(i, j, cell(val, center=True, bold=top or j == 7,
                                          color=T["primary"] if (top and j == 7) else None))
        self.chart.set_rows(self.res)
        self.copy_btn.setEnabled(True)
        self.t.selectRow(0)
        b = self.res[0]
        self.info.setText(f"✅ Ең қолайлы нұсқа: №{b['pet']['id']} ({b['score'] * 100:.0f}%). "
                          f"Байланыс: {b['pet']['contact']}\n" + core.explain(b))

    def show_expl(self):
        r = self.t.currentRow()
        if 0 <= r < len(self.res):
            self.info.setText(f"№{self.res[r]['pet']['id']}: " + core.explain(self.res[r]))

    def copy_phone(self):
        r = max(self.t.currentRow(), 0)
        if self.res and r < len(self.res):
            ph = self.res[r]["pet"]["contact"]
            QGuiApplication.clipboard().setText(ph)
            self.toast(f"📋 Телефон көшірілді: {ph}")


# ----------------------------------------------------------------------------------------------
# Жоба туралы
# ----------------------------------------------------------------------------------------------
class About(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("page")
        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 24)
        v.setSpacing(14)
        v.addWidget(page_header("Жоба туралы", "Лапа жанымда · нұсқа 2.0"))

        c1 = card()
        l1 = QVBoxLayout(c1)
        l1.setContentsMargins(20, 16, 20, 16)
        t = QLabel("<b>Мақсаты:</b> жоғалған үй жануарларын жылдам табу.<br><br>"
                   "<b>Пайдаланушылар:</b> жануар иелері, волонтерлер, тапқандар.<br><br>"
                   "<b>Деректер базасы:</b> SQLite (lapa.db).<br><br>"
                   "<b>Шешім қабылдау:</b> өлшенген қосынды әдісі (SAW).<br><br>"
                   "<b>ЖИ:</b> таңбалар триграммасы бойынша TF-IDF + косинустық ұқсастық "
                   "(қосымша сипаттамаларды талдайды, нәтижесін түсіндіреді, шектеуін көрсетеді).")
        t.setWordWrap(True)
        t.setTextFormat(Qt.RichText)
        l1.addWidget(t)
        v.addWidget(c1)

        c2 = card()
        l2 = QVBoxLayout(c2)
        l2.setContentsMargins(20, 16, 20, 16)
        h = QLabel("⌨️ Жылдам пернелер")
        h.setObjectName("h2")
        l2.addWidget(h)
        keys = QLabel("<b>Ctrl+N</b> — жаңа хабарландыру &nbsp;·&nbsp; <b>Ctrl+F</b> — іздеу<br>"
                      "<b>Ctrl+1…4</b> — беттер арасында ауысу &nbsp;·&nbsp; <b>Ctrl+T</b> — тақырыпты ауыстыру<br>"
                      "<b>Delete</b> — таңдалғанды жою &nbsp;·&nbsp; <b>Екі рет басу</b> — өзгерту")
        keys.setTextFormat(Qt.RichText)
        keys.setWordWrap(True)
        l2.addWidget(keys)
        v.addWidget(c2)
        v.addStretch()


# ----------------------------------------------------------------------------------------------
# Басты терезе
# ----------------------------------------------------------------------------------------------
class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("LapaZhanymda", "app")
        self.theme = self.settings.value("theme", "light")
        self.setWindowTitle("Лапа жанымда")
        self.resize(1180, 780)
        self.setMinimumSize(920, 620)

        root = QWidget()
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self.setCentralWidget(root)

        # --- сайдбар ---
        side = QWidget()
        side.setObjectName("side")
        side.setFixedWidth(226)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(12, 18, 12, 14)
        sv.setSpacing(4)
        lg = QHBoxLayout()
        lg.setContentsMargins(6, 0, 0, 0)
        li = QLabel("🐾")
        li.setObjectName("logoIcon")
        lc = QVBoxLayout()
        lc.setSpacing(0)
        ln = QLabel("Лапа жанымда")
        ln.setObjectName("logoName")
        ls = QLabel("жоғалған · табылған")
        ls.setObjectName("logoSub")
        lc.addWidget(ln)
        lc.addWidget(ls)
        lg.addWidget(li)
        lg.addLayout(lc)
        lg.addStretch()
        sv.addLayout(lg)
        sv.addSpacing(18)

        # --- беттер ---
        nav = {"add": self.new_pet, "match": lambda: self.go(2), "listings": lambda: self.go(1),
               "open": self.open_pet, "suggest": self.open_match}
        self.stack = QStackedWidget()
        self.home = Home(nav)
        self.list = Listings(self.refresh_all, self.open_match, self.toast)
        self.match = Match(self.toast)
        pages = [("🏠  Басты бет", scrolled(self.home)), ("📋  Хабарландырулар", self.list),
                 ("🤖  ЖИ іздеу", scrolled(self.match)), ("ℹ️  Туралы", scrolled(About()))]
        self.btns = []
        for i, (t, w) in enumerate(pages):
            b = QPushButton(t)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(f"Ctrl+{i + 1}")
            b.clicked.connect(lambda _=False, i=i: self.go(i))
            sv.addWidget(b)
            self.btns.append(b)
            self.stack.addWidget(w)
        sv.addStretch()
        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("nav")
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.setToolTip("Ctrl+T")
        self.theme_btn.clicked.connect(lambda _=False: self.toggle_theme())
        sv.addWidget(self.theme_btn)
        ver = QLabel("  нұсқа 2.0")
        ver.setObjectName("logoSub")
        sv.addWidget(ver)
        h.addWidget(side)
        h.addWidget(self.stack, 1)

        # --- жылдам пернелер ---
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(self.new_pet)
        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(self.focus_search)
        QShortcut(QKeySequence("Ctrl+T"), self).activated.connect(self.toggle_theme)
        for i in range(4):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self).activated.connect(lambda i=i: self.go(i))

        self.update_theme_btn()
        self.refresh_all()
        self.go(0)
        self.statusBar().showMessage("Қош келдіңіз! 🐾  Ctrl+N — жаңа хабарландыру", 5000)

    def go(self, i):
        self.stack.setCurrentIndex(i)
        for j, b in enumerate(self.btns):
            b.setChecked(j == i)
        if i == 0:
            self.home.refresh(replay=True)

    def refresh_all(self):
        self.home.refresh()
        self.list.refresh()
        self.match.refresh()

    def toast(self, msg):
        self.statusBar().showMessage(msg, 4500)

    def new_pet(self):
        self.go(1)
        self.list.add()

    def focus_search(self):
        self.go(1)
        self.list.q.setFocus()
        self.list.q.selectAll()

    def open_pet(self, pid):
        self.go(1)
        self.list.focus_pet(pid)

    def open_match(self, pid):
        self.go(2)
        self.match.select_pet(pid)

    def update_theme_btn(self):
        self.theme_btn.setText("☀️  Жарық тақырып" if self.theme == "dark" else "🌙  Қараңғы тақырып")

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        apply_theme(self.theme)
        self.settings.setValue("theme", self.theme)
        self.update_theme_btn()
        self.list.refresh()  # статус түстері жаңа тақырыпқа сай
        self.match.run(quiet=True)
        self.match.chart.update()


if __name__ == "__main__":
    core.init()
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    apply_theme(QSettings("LapaZhanymda", "app").value("theme", "light"))
    w = Main()
    w.show()
    sys.exit(app.exec())
