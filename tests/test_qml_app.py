"""Smoke tests for the QML interface (PySide6)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def app():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtGui import QGuiApplication

    application = QGuiApplication.instance() or QGuiApplication([])
    yield application


def test_main_qml_loads_without_qml_errors(app, monkeypatch, tmp_path):
    """The whole QML scene (pages + Components/Theme modules) must load cleanly."""
    from PySide6.QtCore import qInstallMessageHandler
    from PySide6.QtQml import QQmlApplicationEngine

    from backend import (
        BASE, NewsStore, VersionStore, AppDataStore, ModdingStore, GameStore,
        AuthStore,
    )
    from backend.stores import app_data_store as ads

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))

    messages = []

    def handler(_mode, _context, message):
        messages.append(str(message))

    previous = qInstallMessageHandler(handler)
    try:
        app_data = AppDataStore()
        version_store = VersionStore(app_data)
        modding = ModdingStore(app_data)
        game = GameStore(app_data)
        ms_auth = AuthStore(app_data)
        store = NewsStore()

        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("official_news", store)
        engine.rootContext().setContextProperty("appData", app_data)
        engine.rootContext().setContextProperty("versionStore", version_store)
        engine.rootContext().setContextProperty("modding", modding)
        engine.rootContext().setContextProperty("game", game)
        engine.rootContext().setContextProperty("msAuth", ms_auth)
        engine.addImportPath(BASE)
        engine.load(os.path.join(BASE, "Main.qml"))
        app.processEvents()
        roots = engine.rootObjects()
        if roots:
            from PySide6.QtCore import QObject

            loader = roots[0].findChild(QObject, "contentLoader")
            if loader is not None:
                for page in ("Profile.qml", "Options.qml", "Versions.qml"):
                    loader.setProperty("source", page)
                    app.processEvents()
            game.crashReport.emit("Rapport de crash de test")
            app.processEvents()
    finally:
        qInstallMessageHandler(previous)

    assert roots, "Main.qml did not create any root object"
    errors = [m for m in messages
              if any(k in m for k in ("ReferenceError", "TypeError",
                                      "Unable to assign", "is not a type",
                                      "Cannot assign"))]
    assert not errors, "\n".join(errors)
    assert roots[0].property("title") == "OnlyLauncher"
    engine.deleteLater()
