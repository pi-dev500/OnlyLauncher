"""Backend and packaging checks for the OnlyLauncher QML application."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_requirements_target_pyside6_not_pyqt_or_tk():
    text = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "PySide6-Essentials" in text
    assert "PySide6-Addons" in text
    assert "portablemc" in text
    for forbidden in ("PyQt6", "tkinterweb", "PyQt6-WebEngine"):
        assert forbidden not in text


def test_pyinstaller_spec_bundles_qml_assets_and_backend():
    spec = (ROOT / "packaging" / "onlylauncher.spec").read_text(encoding="utf-8")
    assert '"main.py"' in spec
    assert '"Components"' in spec
    assert '"Theme"' in spec
    assert '"assets"' in spec
    assert "PySide6.QtMultimedia" in spec
    assert "tkinterweb" not in spec and "PyQt6.QtWebEngineCore" not in spec
    assert '"QtMultimedia/"' not in spec  # must not be filtered out


def test_appdata_store_roundtrip(monkeypatch, tmp_path):
    """AppDataStore persists profiles/options in its JSON file."""
    from backend.stores import app_data_store as ads

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    store = ads.AppDataStore()
    store.addProfile("Alex")
    store.width = 1280
    store.memory = 2048

    reloaded = ads.AppDataStore()
    assert reloaded.profileNames == ["Steve", "Alex"]
    assert reloaded.width == 1280
    assert reloaded.memory == 2048


def test_qmly_globals_are_removed_from_branding():
    config = (ROOT / "backend" / "config.py").read_text(encoding="utf-8")
    assert ".onlylauncher" in config
    main = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "onlylauncher" in main
    assert "Qmly" not in main
