# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for OnlyLauncher (QML interface).

Two layouts are produced from this spec, selected by ``ONLYLAUNCHER_MODE``:

* ``onedir`` (default): ``dist/onedir/OnlyLauncher/`` — the folder packed into
  the AppImage. Startup is fast because nothing is extracted at runtime.
* ``onefile``: ``dist/onefile/OnlyLauncher`` — a single self-extracting binary.

The application is the PySide6/QML launcher: the root ``*.qml`` pages, the
``Components``/``Theme`` QML modules, the ``assets`` folder and the Python
``backend`` package. All of them are embedded so that ``main.py`` finds its
QML and assets through ``backend.config.BASE`` (``sys._MEIPASS`` when frozen).

The build is driven by ``packaging/build_release.py``; the environment
variables below are the only interface between the two.
"""

import os

from PyInstaller.utils.hooks import collect_submodules

ROOT = os.path.dirname(SPECPATH)

MODE = os.environ.get("ONLYLAUNCHER_MODE", "onedir").strip().lower()
NAME = os.environ.get("ONLYLAUNCHER_NAME", "OnlyLauncher")
CONSOLE = os.environ.get("ONLYLAUNCHER_CONSOLE", "1").strip() != "0"
#: Optional icon (``.ico`` on Windows, ``.png``/``.icns`` elsewhere).
#: A relative path is anchored on ``ROOT`` (the repository root), never on
#: ``SPECPATH``: PyInstaller resolves the ``icon=`` argument of ``EXE`` against
#: the spec directory, so a CI-provided ``packaging/icons/onlylauncher.ico``
#: was looked up as ``packaging/packaging/icons/onlylauncher.ico``.
ICON = os.environ.get("ONLYLAUNCHER_ICON") or None
if ICON and not os.path.isabs(ICON):
    ICON = os.path.normpath(os.path.join(ROOT, ICON))
if ICON and not os.path.isfile(ICON):
    print(f"[spec] icone ignoree (introuvable): {ICON}")
    ICON = None

ONEFILE = MODE == "onefile"


def _add_tree(source, destination):
    """Add every file under ``source`` to ``destination`` in the bundle."""
    for base, _dirs, files in os.walk(source):
        rel = os.path.relpath(base, source)
        target = destination if rel == "." else os.path.join(destination, rel)
        for filename in sorted(files):
            if filename.endswith((".pyc", ".pyo", ".xcf", ".webp")):
                continue
            datas.append((os.path.join(base, filename), target))


#: Files read at runtime with paths relative to the QML pages / ``BASE``.
datas = []
for _entry in sorted(os.listdir(ROOT)):
    if _entry.endswith(".qml"):
        datas.append((os.path.join(ROOT, _entry), "."))
_add_tree(os.path.join(ROOT, "Components"), "Components")
_add_tree(os.path.join(ROOT, "Theme"), "Theme")
_add_tree(os.path.join(ROOT, "assets"), "assets")

hiddenimports = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtQuickControls2",
    "PySide6.QtMultimedia",
    "PySide6.QtNetwork",
]
hiddenimports += collect_submodules("portablemc")

#: Python modules the launcher never touches.
excludes = [
    "PySide6.Qt3DAnimation",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DExtras",
    "PySide6.Qt3DInput",
    "PySide6.Qt3DLogic",
    "PySide6.Qt3DRender",
    "PySide6.QtBluetooth",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
    "PySide6.QtDesigner",
    "PySide6.QtHelp",
    "PySide6.QtNfc",
    "PySide6.QtPdf",
    "PySide6.QtPositioning",
    "PySide6.QtSerialPort",
    "PySide6.QtSql",
    "PySide6.QtTest",
    "PySide6.QtTextToSpeech",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.QtWebChannel",
    "PySide6.QtWebSockets",
    "tkinter",
    "pydoc_data",
]

a = Analysis(
    [os.path.join(ROOT, "main.py")],
    pathex=[ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

#: QML modules shipped by Qt that this launcher never loads (3D, charts,
#: WebEngine, test tooling...). Removing them keeps the AppImage smaller.
#: QtQuick, QtQuick.Controls, QtQuick.Layouts, QtQuick.Effects, QtQuick.Window,
#: QtMultimedia and Qt5Compat are required by the interface and MUST stay.
UNUSED_QML = (
    "Qt3D/",
    "QtDataVisualization/",
    "QtRemoteObjects/",
    "QtScxml/",
    "QtQuick3D/",
    "QtCharts/",
    "QtGraphs/",
    "QtGraphs2D/",
    "QtTest/",
    "QtSensors/",
    "QtTextToSpeech/",
    "QtLocation/",
    "QtPdf/",
    "QtWayland/",
    "QtWebView/",
    "QtWebEngine/",
    "QtWebEngineCore/",
    "QtWebChannel/",
    "QtWebSockets/",
    "QtQuick/VirtualKeyboard/",
    "QtQuick/Pdf/",
    "org/kde/",
    "Quickshell/",
    "SddmComponents/",
    "QmlTime/",
)


def _is_unused_qml(entry):
    """Return True for QML module entries listed in ``UNUSED_QML``.

    PyInstaller stores the QML plugins both in ``datas`` (qmldir, qmltypes...)
    and in ``binaries`` (the plugin shared libraries), so both TOCs are
    filtered. The tuple order differs between PyInstaller versions, so both
    the first two fields are inspected.
    """
    for part in entry[:2]:
        dest = str(part).replace("\\", "/")
        if "qml/" in dest:
            tail = dest.split("qml/", 1)[1]
            if any(tail.startswith(prefix) for prefix in UNUSED_QML):
                return True
    return False


a.datas = [entry for entry in a.datas if not _is_unused_qml(entry)]
a.binaries = [entry for entry in a.binaries if not _is_unused_qml(entry)]

pyz = PYZ(a.pure)

if ONEFILE:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name=NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=CONSOLE,
        disable_windowed_traceback=False,
        runtime_hooks=None,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=ICON,
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=CONSOLE,
        disable_windowed_traceback=False,
        runtime_hooks=None,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=ICON,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name=NAME,
    )
