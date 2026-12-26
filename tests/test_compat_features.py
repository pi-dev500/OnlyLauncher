"""Tests for legacy config compatibility, crash reports, modpacks and Microsoft auth."""

from __future__ import annotations

import json
import os
import sys
import zipfile
from pathlib import Path
from types import SimpleNamespace


# ---------------------------------------------------------------------------
# Legacy configuration compatibility
# ---------------------------------------------------------------------------
def _legacy_config():
    return {
        "name": "Steve",
        "uuid": "top-level-uuid",
        "onlineaccount": None,
        "accounts": {
            "Steve": {"pseudo": "Steve",
                      "uuid": "11111111-1111-1111-1111-111111111111"},
            "Alex": {"pseudo": "Alex",
                     "uuid": "22222222-2222-2222-2222-222222222222"},
            "MSPlayer": {
                "username": "MSPlayer",
                "uuid": "ms-uuid",
                "access_token": "ms-access",
                "refresh_token": "ms-refresh",
                "client_id": "client-id",
                "app_id": "708e91b5-99f8-4a1d-80ec-e746cbb24771",
                "redirect_uri": "http://localhost:7969/code",
                "xuid": "123456",
                "type": "microsoft",
            },
        },
        "profiles": [
            {
                "name": "Fabric 1.21",
                "type": "fabric",
                "version": "1.21",
                "loader": "0.16.0",
                "isolated": True,
                "enable_demo": False,
                "enable_multiplayer": True,
                "enable_chat": True,
                "enable_quick_play": False,
                "quick_play": {},
            },
            "1.20.1",
            {
                "name": "Opti",
                "type": "optifine",
                "version": "1.20.1",
                "loader": "HD_U_I6",
                "isolated": False,
            },
        ],
        "selected_profile": {
            "name": "Fabric 1.21",
            "type": "fabric",
            "version": "1.21",
            "loader": "0.16.0",
            "isolated": True,
        },
        "sel_account": "Alex",
        "resolution": "1280x720",
        "memory": 2048,
        "customKey": "keep-me",
    }


def test_config_file_is_at_legacy_location():
    from backend import config

    assert config.CONFIG_FILE == os.path.join(config.MC_DIR,
                                             "mcLaunch_profiles.json")
    assert config.MC_DIR.endswith(".minecraft")


def test_legacy_config_is_loaded_and_saved_compatibly(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads

    config_file = tmp_path / "mcLaunch_profiles.json"
    monkeypatch.setattr(ads, "CONFIG_FILE", str(config_file))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE",
                        str(tmp_path / "appdata.json"))
    config_file.write_text(json.dumps(_legacy_config()), encoding="utf-8")

    store = ads.AppDataStore()

    assert store.profileNames == ["Steve", "Alex", "MSPlayer"]
    assert store.activeProfile == 1
    assert store.width == 1280 and store.height == 720
    assert store.memory == 2048
    assert store.profileType("MSPlayer") == "microsoft"
    assert store.profileType("Alex") == "offline"
    assert store.active_account()["uuid"] == (
        "22222222-2222-2222-2222-222222222222")

    versions = store.versions
    assert [v["name"] for v in versions] == ["Fabric 1.21", "1.20.1", "Opti"]
    assert versions[0]["modloader"] == "fabric"
    assert versions[0]["loaderVersion"] == "0.16.0"
    assert versions[0]["isolated"] is True
    assert versions[1]["modloader"] == "vanilla"
    assert versions[1]["version"] == "1.20.1"
    assert versions[2]["modloader"] == "optifine"
    assert versions[2]["loaderVersion"] == "HD_U_I6"
    assert store.activeVersion == 0

    store.width = 1024
    store.memory = 4096
    store.addProfile("NewOffline")
    store.upsertMicrosoftAccount({
        "username": "MSPlayer2",
        "uuid": "ms2",
        "access_token": "new-access",
        "refresh_token": "new-refresh",
        "client_id": "new-client",
        "app_id": "app",
        "redirect_uri": "",
        "xuid": "654321",
        "type": "microsoft",
    })
    assert store.selectVersionByName("Opti")

    saved = json.loads(config_file.read_text(encoding="utf-8"))
    assert saved["resolution"] == "1024x720"
    assert saved["memory"] == 4096
    assert saved["sel_account"] == "MSPlayer2"
    assert saved["customKey"] == "keep-me"
    assert saved["onlineaccount"] is None
    assert saved["accounts"]["Steve"]["pseudo"] == "Steve"
    assert saved["accounts"]["NewOffline"]["pseudo"] == "NewOffline"
    assert saved["accounts"]["MSPlayer2"]["type"] == "microsoft"
    assert saved["accounts"]["MSPlayer2"]["refresh_token"] == "new-refresh"
    assert saved["accounts"]["MSPlayer2"]["xuid"] == "654321"
    assert isinstance(saved["profiles"], list)
    assert saved["profiles"][0]["type"] == "fabric"
    assert saved["profiles"][0]["loader"] == "0.16.0"
    assert saved["profiles"][2]["type"] == "optifine"
    assert saved["selected_profile"]["name"] == "Opti"
    assert saved["selected_profile"]["type"] == "optifine"
    assert "versions" not in saved

    reloaded = ads.AppDataStore()
    assert reloaded.profileNames == ["Steve", "Alex", "MSPlayer", "NewOffline", "MSPlayer2"]
    assert reloaded.activeProfile == 4
    assert reloaded.width == 1024 and reloaded.height == 720
    assert reloaded.memory == 4096
    assert [v["name"] for v in reloaded.versions] == ["Fabric 1.21", "1.20.1", "Opti"]
    assert reloaded.activeVersion == 2
    assert "Modpack" not in " ".join(reloaded.profileNames)


def test_migrates_intermediate_qml_config_to_legacy_file(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads

    config_file = tmp_path / "mcLaunch_profiles.json"
    old_qml = tmp_path / "appdata.json"
    monkeypatch.setattr(ads, "CONFIG_FILE", str(config_file))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(old_qml))
    old_qml.write_text(json.dumps({
        "width": 1600,
        "height": 900,
        "memory": 3072,
        "profiles": [{"name": "Steve"}, {"name": "Alex"}],
        "activeProfile": 1,
        "versions": [{
            "name": "My Fabric",
            "version": "1.21.1",
            "modloader": "fabric",
            "loaderVersion": "0.16.14",
            "isolated": True,
        }],
        "activeVersion": 0,
        "curseforgeApiKey": "cf-key",
        "hideOnRun": False,
    }), encoding="utf-8")

    store = ads.AppDataStore()
    assert store.profileNames == ["Steve", "Alex"]
    assert store.activeProfile == 1
    assert store.width == 1600 and store.height == 900
    assert store.memory == 3072
    assert store.curseforgeApiKey == "cf-key"
    assert store.hideOnRun is False
    assert store.versions[0]["name"] == "My Fabric"
    assert config_file.exists()
    saved = json.loads(config_file.read_text(encoding="utf-8"))
    assert saved["accounts"]["Alex"]["pseudo"] == "Alex"
    assert saved["profiles"][0]["type"] == "fabric"
    assert saved["profiles"][0]["loader"] == "0.16.14"


# ---------------------------------------------------------------------------
# Crash report
# ---------------------------------------------------------------------------
def test_crash_report_formats_errors_and_log_tail():
    from backend.crash_report import LoggingStreamRunner, build_report

    runner = LoggingStreamRunner()
    runner.process_stream_event("plain line\n")
    runner.process_stream_event(SimpleNamespace(
        message="Game crashed", level="ERROR", throwable="Exception in thread"))
    runner.exit_code = 1
    report = runner.build_report(None)
    assert report.is_crash
    text = report.format_text()
    assert "code de sortie 1" in text
    assert "Game crashed" in text
    assert "Exception in thread" in text
    assert "plain line" in text

    ok = build_report(0, ["fine"], [])
    assert not ok.is_crash


def test_game_environment_strips_bundled_paths(monkeypatch):
    from backend.crash_report import game_environment

    monkeypatch.setattr(sys, "_MEIPASS", "/tmp/only-bundle", raising=False)
    monkeypatch.delenv("APPDIR", raising=False)
    monkeypatch.delenv("APPIMAGE", raising=False)
    monkeypatch.setenv("LD_LIBRARY_PATH",
                       "/tmp/only-bundle/lib:/usr/lib:/tmp/only-bundle/plugins")
    monkeypatch.setenv("PATH", "/tmp/only-bundle/bin:/usr/bin")
    env = game_environment()
    assert env["LD_LIBRARY_PATH"] == "/usr/lib"
    assert env["PATH"] == "/usr/bin"


# ---------------------------------------------------------------------------
# Modpack installer
# ---------------------------------------------------------------------------
def _make_mrpack(path: Path) -> None:
    index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": "1.0.0",
        "name": "Test Pack",
        "dependencies": {"minecraft": "1.21.1", "fabric-loader": "0.16.0"},
        "files": [
            {"path": "mods/a.jar", "downloads": ["https://example.test/a.jar"],
             "hashes": {"sha1": "aaa"}, "fileSize": 4},
            {"path": "mods/optional.jar",
             "downloads": ["https://example.test/optional.jar"],
             "env": {"client": "optional"}},
            {"path": "mods/server-only.jar",
             "downloads": ["https://example.test/server.jar"],
             "env": {"client": "unsupported"}},
            {"path": "../evil.jar",
             "downloads": ["https://example.test/evil.jar"]},
            {"path": "config/thing.cfg",
             "downloads": ["https://example.test/thing.cfg"]},
        ],
    }
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("modrinth.index.json", json.dumps(index))
        archive.writestr("overrides/config/overrides.txt", "override")
        archive.writestr("client-overrides/options.txt", "client")
        archive.writestr("overrides/../evil2.txt", "evil")


def test_modpack_archive_install_and_zip_slip_guard(tmp_path):
    from backend import modpack

    assert modpack._safe_relative_path("mods/a.jar") == os.path.join("mods", "a.jar")
    assert modpack._safe_relative_path("../evil.jar") is None
    assert modpack._safe_relative_path("/etc/passwd") is None
    assert modpack._safe_relative_path("C:/Windows/x") is None

    archive = tmp_path / "pack.mrpack"
    _make_mrpack(archive)
    instance = tmp_path / "instance"
    downloaded = []

    def downloader(url, destination, label, size, sha1):
        downloaded.append(url)
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        Path(destination).write_bytes(b"data")
        return True

    result = modpack.install_mrpack_archive(archive, instance,
                                            downloader=downloader)
    assert result["error"] is None
    assert result["name"] == "Test Pack"
    assert result["mc_version"] == "1.21.1"
    assert result["loader"] == "fabric"
    assert result["loader_version"] == "0.16.0"
    assert (instance / "config" / "overrides.txt").read_text() == "override"
    assert (instance / "options.txt").read_text() == "client"
    assert (instance / "mods" / "a.jar").read_bytes() == b"data"
    assert (instance / "config" / "thing.cfg").read_bytes() == b"data"
    assert sorted(downloaded) == [
        "https://example.test/a.jar",
        "https://example.test/optional.jar",
        "https://example.test/thing.cfg",
    ]
    assert not (instance / "mods" / "server-only.jar").exists()
    assert not (instance / "evil2.txt").exists()
    assert not (tmp_path / "evil.jar").exists()

    instance2 = tmp_path / "instance2"
    result2 = modpack.install_mrpack_archive(
        archive, instance2, selected_paths=["mods/a.jar"],
        downloader=downloader)
    assert result2["error"] is None
    assert (instance2 / "mods" / "a.jar").exists()
    assert not (instance2 / "mods" / "optional.jar").exists()
    assert "mods/optional.jar" in result2["skipped"]
    assert "config/thing.cfg" in result2["skipped"]


def test_parse_mrpack_index_and_resolve_modpack():
    from backend import modpack

    manifest = modpack.parse_mrpack_index({
        "name": "Pack",
        "dependencies": {"minecraft": "1.20.1", "forge": "47.2.0"},
        "files": [],
    })
    assert manifest["mc_version"] == "1.20.1"
    assert manifest["loader"] == "forge"
    assert manifest["loader_version"] == "47.2.0"
    assert modpack.resolve_modpack({
        "game_versions": ["1.21.1"], "loaders": ["fabric"],
    }) == ("1.21.1", "fabric", None)


# ---------------------------------------------------------------------------
# Microsoft authentication helpers
# ---------------------------------------------------------------------------
class _FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data
        self.text = json.dumps(data)

    def json(self):
        return self._data


def test_make_session_from_stored_legacy_account():
    from backend import accounts

    session = accounts.make_session({
        "username": "MSPlayer",
        "uuid": "ms-uuid",
        "access_token": "mc-token",
        "refresh_token": "ms-refresh",
        "client_id": "client-id",
        "app_id": "app-id",
        "redirect_uri": "http://localhost:7969/code",
        "xuid": "123456",
    })
    assert session.username == "MSPlayer"
    assert session.uuid == "ms-uuid"
    assert session.access_token == "mc-token"
    assert session.xuid == "123456"
    assert session.user_type == "msa"
    assert session.format_token_argument(False) == "mc-token"


def test_refresh_account_uses_modern_device_flow_endpoint(monkeypatch):
    from backend import accounts

    calls = []

    def fake_post(url, data=None, json=None, timeout=None, headers=None):
        calls.append((url, data))
        if "login.microsoftonline.com" in url:
            return _FakeResponse(200, {
                "access_token": "ms-access-new",
                "refresh_token": "ms-refresh-new",
            })
        raise AssertionError(f"unexpected POST {url}")

    monkeypatch.setattr(accounts.requests, "post", fake_post)
    monkeypatch.setattr(accounts, "_xbox_to_minecraft", lambda token: {
        "access_token": "mc-access-new",
        "username": "NewName",
        "uuid": "new-uuid",
        "xuid": "999",
    })
    updated = accounts.refresh_account({
        "type": "microsoft",
        "username": "OldName",
        "uuid": "old-uuid",
        "access_token": "old-mc",
        "refresh_token": "ms-refresh",
        "client_id": "client-id",
        "app_id": "708e91b5-99f8-4a1d-80ec-e746cbb24771",
        "redirect_uri": "",
        "xuid": "123",
    })
    assert updated["access_token"] == "mc-access-new"
    assert updated["refresh_token"] == "ms-refresh-new"
    assert updated["username"] == "NewName"
    assert updated["uuid"] == "new-uuid"
    assert updated["xuid"] == "999"
    assert updated["name"] == "NewName"
    assert calls and "login.microsoftonline.com" in calls[0][0]


def test_old_microsoft_account_refresh_falls_back_to_live_endpoint(monkeypatch):
    from backend import accounts

    calls = []

    def fake_post(url, data=None, json=None, timeout=None, headers=None):
        calls.append((url, data))
        if "login.microsoftonline.com" in url:
            return _FakeResponse(400, {"error": "invalid_grant"})
        if "login.live.com" in url and data.get("redirect_uri"):
            return _FakeResponse(200, {
                "access_token": "ms-old-new",
                "refresh_token": "ms-old-refresh",
            })
        return _FakeResponse(400, {"error": "bad"})

    monkeypatch.setattr(accounts.requests, "post", fake_post)
    monkeypatch.setattr(accounts, "_xbox_to_minecraft", lambda token: {
        "access_token": "mc", "username": "Legacy", "uuid": "u", "xuid": "1",
    })
    updated = accounts.refresh_account({
        "type": "microsoft", "username": "Legacy", "refresh_token": "ref",
        "app_id": "708e91b5-99f8-4a1d-80ec-e746cbb24771",
        "redirect_uri": "http://localhost:7969/code",
    })
    assert updated["access_token"] == "mc"
    assert any("login.live.com" in url for url, _ in calls)


def test_device_code_poll_pending_then_success(monkeypatch):
    from backend import accounts

    responses = [
        _FakeResponse(400, {"error": "authorization_pending"}),
        _FakeResponse(200, {"access_token": "ms-token",
                            "refresh_token": "ms-refresh"}),
    ]
    calls = []

    def fake_post(url, data=None, json=None, timeout=None, headers=None):
        calls.append((url, data))
        return responses.pop(0)

    monkeypatch.setattr(accounts.requests, "post", fake_post)
    monkeypatch.setattr(accounts.time, "sleep", lambda _s: None)
    tokens = accounts.poll_device_code("device-code", interval=1, expires_in=30)
    assert tokens["access_token"] == "ms-token"
    assert len(calls) == 2
    assert calls[0][0] == accounts.TOKEN_URL
    assert calls[0][1]["grant_type"] == (
        "urn:ietf:params:oauth:grant-type:device_code")


def test_game_store_uses_selected_account_and_resolution(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads
    from backend.stores import game_store as gs
    from backend.stores.game_store import GameStore

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    store = ads.AppDataStore()
    store.width = 1280
    store.height = 720
    store.addProfile("Alex")
    store.activeProfile = 1
    store.addVersion({"name": "Vanilla", "version": "1.21.1",
                      "modloader": "vanilla", "isolated": False})

    game = GameStore(store)
    env = game._build_environment(store.activeVersionDict)
    assert env.resolution == (1280, 720)
    assert env.auth_session.username == "Alex"

    # Microsoft account: the refresh happens in the worker and the session is
    # built from the refreshed tokens.
    store.upsertMicrosoftAccount({
        "username": "MSPlayer", "uuid": "ms-uuid",
        "access_token": "old", "refresh_token": "ref",
        "client_id": "cid", "app_id": "app", "redirect_uri": "",
        "xuid": "42", "type": "microsoft",
    })
    refreshed = {
        "type": "microsoft", "name": "MSPlayer", "username": "MSPlayer",
        "uuid": "ms-uuid", "access_token": "new-mc",
        "refresh_token": "new-ref", "client_id": "cid", "app_id": "app",
        "redirect_uri": "", "xuid": "42",
    }
    calls = []
    monkeypatch.setattr(gs.auth_accounts, "refresh_account",
                        lambda account: calls.append(dict(account)) or refreshed)
    monkeypatch.setattr(gs.auth_accounts, "make_session",
                        lambda account: SimpleNamespace(
                            username=account["username"],
                            access_token=account["access_token"]))
    env2 = game._build_environment(store.activeVersionDict)
    assert env2.auth_session.username == "MSPlayer"
    assert env2.auth_session.access_token == "new-mc"
    assert calls
    # Refreshed tokens were persisted in the legacy config.
    saved = json.loads(Path(ads.CONFIG_FILE).read_text(encoding="utf-8"))
    assert saved["accounts"]["MSPlayer"]["access_token"] == "new-mc"
    assert saved["accounts"]["MSPlayer"]["refresh_token"] == "new-ref"


def test_modding_store_installs_modpack_into_new_isolated_version(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads
    from backend.stores import modding_store as ms
    from backend.stores.modding_store import ModdingStore

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    monkeypatch.setattr(ms, "MC_ROOT", str(tmp_path / ".minecraft"))
    store = ads.AppDataStore()
    modding = ModdingStore(store)

    monkeypatch.setattr(ms.modpack, "get_project_data",
                        lambda pid: {"title": "Test Pack"})
    monkeypatch.setattr(ms.modpack, "get_available_project_versions",
                        lambda pid, *a, **k: [{
                            "game_versions": ["1.21.1"],
                            "loaders": ["fabric"],
                        }])

    def fake_install(project_id, instance_dir, progress=None, **kwargs):
        os.makedirs(os.path.join(instance_dir, "mods"), exist_ok=True)
        if progress:
            progress("Installation…", 0.5)
        return {
            "name": "Test Pack", "mc_version": "1.21.1", "loader": "fabric",
            "loader_version": "0.16.0", "installed": ["mods/a.jar"],
            "skipped": [], "error": None,
        }

    monkeypatch.setattr(ms.modpack, "install_modpack", fake_install)
    modpack = {"source": "modrinth", "id": "proj", "slug": "test-pack",
               "name": "Test Pack", "category": "modpacks"}

    assert modding.installModpack(modpack)
    # Run the worker synchronously: signals are delivered on this thread.
    modding._modpack_worker(modpack)
    versions = store.versions
    assert len(versions) == 1
    v = versions[0]
    assert v["name"] == "Test Pack"
    assert v["version"] == "1.21.1"
    assert v["modloader"] == "fabric"
    assert v["loaderVersion"] == "0.16.0"
    assert v["isolated"] is True
    assert store.activeVersion == 0
    assert modding.installBusy is False
    assert "Test Pack" in modding.installStatus
    assert modding.installError == ""

    # Unsupported CurseForge modpacks give a clear error instead of a raw file.
    assert not modding.installModpack({
        "source": "curseforge", "id": 1, "category": "modpacks"})
    assert "Modrinth" in modding.installError


def test_auth_store_saves_microsoft_account_and_code(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads
    from backend.stores import auth_store as ast

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    store = ads.AppDataStore()
    auth = ast.AuthStore(store)
    monkeypatch.setattr(ast.accounts, "request_device_code", lambda: {
        "device_code": "dc", "user_code": "ABCD",
        "verification_uri": "https://www.microsoft.com/link",
        "interval": 1, "expires_in": 30,
    })
    monkeypatch.setattr(ast.accounts, "authenticate_device_code", lambda *a, **k: {
        "type": "microsoft", "username": "MSUser", "uuid": "ms-uuid",
        "access_token": "mc-token", "refresh_token": "ms-refresh",
        "client_id": "cid", "app_id": "app", "redirect_uri": "",
        "xuid": "42",
    })
    auth._set_busy(True)
    auth._worker(ast.threading.Event())
    assert store.profileType("MSUser") == "microsoft"
    assert store.profileNames[-1] == "MSUser"
    assert store.activeProfile == len(store.profileNames) - 1
    assert auth.busy is False
    assert auth.error == ""
    assert "MSUser" in auth.status
    saved = json.loads((tmp_path / "mcLaunch_profiles.json").read_text(encoding="utf-8"))
    assert saved["accounts"]["MSUser"]["type"] == "microsoft"
    assert saved["accounts"]["MSUser"]["access_token"] == "mc-token"
    assert saved["sel_account"] == "MSUser"


def test_auth_store_reports_login_errors(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads
    from backend.stores import auth_store as ast

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    store = ads.AppDataStore()
    auth = ast.AuthStore(store)

    def fail():
        raise ast.accounts.AuthError("Réseau indisponible")

    monkeypatch.setattr(ast.accounts, "request_device_code", fail)
    auth._set_busy(True)
    auth._worker(ast.threading.Event())
    assert auth.busy is False
    assert "Réseau indisponible" in auth.error


def test_legacy_recommended_loaders_build_environments(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads
    from backend.stores.game_store import GameStore

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))
    cfg = _legacy_config()
    cfg["profiles"] = [
        {"name": "F", "type": "fabric", "version": "1.21.1", "loader": "recommended"},
        {"name": "Q", "type": "quilt", "version": "1.21.1", "loader": "recommended"},
        {"name": "Fo", "type": "forge", "version": "1.20.1", "loader": "recommended"},
        {"name": "Ne", "type": "neoforge", "version": "1.21.1", "loader": "recommended"},
        {"name": "Of", "type": "optifine", "version": "1.20.1", "loader": "recommended"},
        {"name": "V", "type": "vanilla", "version": "1.21.1", "loader": ""},
    ]
    (tmp_path / "mcLaunch_profiles.json").write_text(json.dumps(cfg), encoding="utf-8")
    store = ads.AppDataStore()
    game = GameStore(store)
    for version in store.versions:
        env = game._build_environment(version)
        assert env is not None


def test_memory_bounds_use_legacy_two_thirds_formula(monkeypatch, tmp_path):
    from backend.stores import app_data_store as ads

    monkeypatch.setattr(ads, "CONFIG_FILE", str(tmp_path / "mcLaunch_profiles.json"))
    monkeypatch.setattr(ads, "LEGACY_APPDATA_FILE", str(tmp_path / "appdata.json"))

    # 16 GiB of RAM: round((16384 * 2/3) / 256) * 256 = 43 * 256 = 11008 MB.
    fake_psutil = SimpleNamespace(
        virtual_memory=lambda: SimpleNamespace(total=16 * 1024 ** 3))
    monkeypatch.setattr(ads, "psutil", fake_psutil)
    assert ads.total_memory_mb() == 16384
    assert ads.compute_memory_bounds() == (256, 11008)

    store = ads.AppDataStore()
    assert store.minMemory == 256
    assert store.maxMemory == 11008
    assert store.memoryStep == 256
    assert store.memoryBounds() == {"min": 256, "max": 11008, "step": 256}
    store.memory = 99999
    assert store.memory == 11008
    store.memory = 1
    assert store.memory == 256

    # 8 GiB: round((8192 * 2/3) / 256) * 256 = 21 * 256 = 5376 MB.
    monkeypatch.setattr(ads, "psutil", SimpleNamespace(
        virtual_memory=lambda: SimpleNamespace(total=8 * 1024 ** 3)))
    assert ads.compute_memory_bounds() == (256, 5376)


def test_memory_bounds_fallback_without_psutil(monkeypatch):
    from backend.stores import app_data_store as ads

    monkeypatch.setattr(ads, "psutil", None)
    monkeypatch.setattr(ads, "_fallback_total_memory_mb", lambda: 12288.0)
    # (12288 * 2/3) / 256 = 32 exactly.
    assert ads.compute_memory_bounds() == (256, 8192)
