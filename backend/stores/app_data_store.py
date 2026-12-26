import copy
import json
import os
import re
import sys
import threading
import uuid

from PySide6.QtCore import QObject, Signal, Property, Slot

from ..config import CONFIG_FILE, APPDATA_FILE as LEGACY_APPDATA_FILE

try:  # psutil is the historical dependency used by the Tk launcher.
    import psutil
except Exception:  # pragma: no cover - fallback below still works
    psutil = None

MIN_MEMORY_MB = 256
MEMORY_STEP_MB = 256


def _fallback_total_memory_mb():
    """Return total system RAM in MB without third-party dependencies."""
    if sys.platform.startswith("win"):
        try:
            import ctypes

            class _MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = _MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return status.ullTotalPhys / (1024 ** 2)
        except Exception:
            pass
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        if pages > 0 and page_size > 0:
            return (pages * page_size) / (1024 ** 2)
    except (ValueError, OSError, AttributeError):
        pass
    return 0.0


def total_memory_mb():
    """Total physical memory in MB (psutil first, stdlib fallback)."""
    if psutil is not None:
        try:
            return float(psutil.virtual_memory().total) / (1024 ** 2)
        except Exception:
            pass
    return _fallback_total_memory_mb()


def compute_memory_bounds(total_mb=None):
    """Historical Tk formula: slider max = round((RAM * 2/3) / 256) * 256."""
    if total_mb is None:
        total_mb = total_memory_mb()
    max_mem = (float(total_mb) / 3) * 2
    cursor_max = max(1, round(max_mem / MEMORY_STEP_MB))
    return MIN_MEMORY_MB, int(cursor_max * MEMORY_STEP_MB)


class AppDataStore(QObject):
    widthChanged = Signal()
    heightChanged = Signal()
    memoryChanged = Signal()
    profilesChanged = Signal()
    activeProfileChanged = Signal()
    deletionSelectionChanged = Signal()
    currentVersionChanged = Signal()
    versionsChanged = Signal()
    activeVersionChanged = Signal()
    installedModsChanged = Signal()
    curseforgeApiKeyChanged = Signal()
    hideOnRunChanged = Signal()

    DEFAULTS = {
        "width": 800,
        "height": 600,
        "memory": 1024,
        "profiles": [],
        "activeProfile": 0,
        "currentVersion": "",
        "versions": [],
        "activeVersion": 0,
        "installedMods": [],
        "curseforgeApiKey": "",
        "hideOnRun": True,
    }
    LIMITS = {
        "width":  (1, 16384),
        "height": (1, 16384),
    }
    DEFAULT_PROFILE = {"name": "Steve"}

    # Keys persisted under the legacy schema (and our extra keys). Everything
    # else found in the old configuration file is preserved verbatim.
    MANAGED_KEYS = {
        "profiles", "accounts", "sel_account", "selected_profile",
        "resolution", "memory", "width", "height", "versions",
        "activeProfile", "activeVersion", "currentVersion",
        "curseforgeApiKey", "hideOnRun", "installedMods",
        "name", "uuid", "onlineaccount",
    }
    LOADER_NAMES = ("fabric", "quilt", "legacyfabric", "forge",
                    "neoforge", "optifine")

    def __init__(self, parent=None):
        super().__init__(parent)
        self._extra = {}
        self._save_lock = threading.RLock()
        # Same calculation as the legacy Tk launcher: the memory slider goes
        # from 256 MB (index 1) to round((total RAM * 2/3) / 256) * 256 MB.
        self._min_memory, self._max_memory = compute_memory_bounds()
        self._data = self._load()
        self._ensure_default_profile()
        self._clamp_active_version()
        self._deletion_selection = set()
        self._save()

    # ------------------------------------------------------------------
    # Legacy schema helpers
    # ------------------------------------------------------------------
    def _empty_data(self):
        data = dict(self.DEFAULTS)
        data["profiles"] = []
        data["versions"] = []
        data["installedMods"] = []
        return data

    @staticmethod
    def _offline_account(name, uuid_value=None):
        name = str(name or "Steve").strip() or "Steve"
        return {
            "name": name,
            "pseudo": name,
            "uuid": str(uuid_value or uuid.uuid4()),
        }

    @staticmethod
    def _looks_like_microsoft_account(account):
        if not isinstance(account, dict):
            return False
        return (str(account.get("type", "")).lower() == "microsoft"
                or "access_token" in account
                or "refresh_token" in account
                or "username" in account)

    @staticmethod
    def _read_json(path):
        try:
            with open(path, encoding="utf-8") as f:
                raw = json.load(f)
        except (OSError, ValueError):
            return None
        return raw if isinstance(raw, dict) else None

    def _load(self):
        raw = self._read_json(CONFIG_FILE)
        if raw is None:
            # One-time migration from the temporary QML-only location.
            raw = self._read_json(LEGACY_APPDATA_FILE)
        data = self._empty_data()
        self._extra = {}
        if raw is None:
            return data
        if isinstance(raw.get("accounts"), dict):
            self._load_legacy(raw, data)
        else:
            self._load_qml_schema(raw, data)
        return data

    def _load_legacy(self, raw, data):
        self._extra = {
            key: copy.deepcopy(value) for key, value in raw.items()
            if key not in self.MANAGED_KEYS
        }
        for key in ("name", "uuid", "onlineaccount"):
            if key in raw:
                self._extra[key] = copy.deepcopy(raw[key])
            else:
                self._extra.setdefault(key, None)

        accounts = raw.get("accounts")
        profiles = []
        if isinstance(accounts, dict):
            for key, account in accounts.items():
                if not isinstance(account, dict):
                    continue
                if self._looks_like_microsoft_account(account):
                    entry = copy.deepcopy(account)
                    name = str(entry.get("username")
                               or entry.get("profile_name")
                               or entry.get("pseudo") or key).strip()
                    entry["name"] = name or str(key)
                    entry["type"] = "microsoft"
                    profiles.append(entry)
                else:
                    name = str(account.get("pseudo") or key).strip()
                    profiles.append(self._offline_account(name, account.get("uuid")))
        data["profiles"] = profiles

        if isinstance(raw.get("profiles"), list):
            versions = []
            for legacy in raw["profiles"]:
                version = self._legacy_profile_to_version(legacy)
                if version is not None:
                    versions.append(version)
            data["versions"] = versions

        selected = raw.get("selected_profile")
        selected_name = None
        if isinstance(selected, dict):
            selected_name = str(selected.get("name") or selected.get("version") or "")
        elif isinstance(selected, str):
            selected_name = selected
        if selected_name:
            for index, version in enumerate(data["versions"]):
                if (version.get("name") == selected_name
                        or version.get("version") == selected_name):
                    data["activeVersion"] = index
                    break

        sel_account = raw.get("sel_account")
        for index, account in enumerate(data["profiles"]):
            if account.get("name") == sel_account:
                data["activeProfile"] = index
                break

        resolution = raw.get("resolution")
        if isinstance(resolution, str) and "x" in resolution.lower():
            width, _, height = resolution.lower().partition("x")
            try:
                data["width"] = int(width)
                data["height"] = int(height)
            except ValueError:
                pass
        for key in ("width", "height"):
            if isinstance(raw.get(key), (int, float)):
                data[key] = int(raw[key])
        memory = raw.get("memory")
        if isinstance(memory, (int, float)):
            data["memory"] = int(memory)
        elif isinstance(memory, str):
            match = re.search(r"\d+", memory)
            if match:
                data["memory"] = int(match.group())

        if isinstance(raw.get("curseforgeApiKey"), str):
            data["curseforgeApiKey"] = raw["curseforgeApiKey"]
        if isinstance(raw.get("hideOnRun"), bool):
            data["hideOnRun"] = raw["hideOnRun"]
        if isinstance(raw.get("currentVersion"), str):
            data["currentVersion"] = raw["currentVersion"]
        if isinstance(raw.get("installedMods"), list):
            data["installedMods"] = [
                m.strip() for m in raw["installedMods"]
                if isinstance(m, str) and m.strip()
            ]

    def _load_qml_schema(self, raw, data):
        self._extra = {
            key: copy.deepcopy(value) for key, value in raw.items()
            if key not in self.MANAGED_KEYS
        }
        for key in ("width", "height", "memory"):
            if isinstance(raw.get(key), (int, float)):
                data[key] = int(raw[key])
        if isinstance(raw.get("activeProfile"), int):
            data["activeProfile"] = raw["activeProfile"]
        if isinstance(raw.get("currentVersion"), str):
            data["currentVersion"] = raw["currentVersion"]
        if isinstance(raw.get("activeVersion"), int):
            data["activeVersion"] = raw["activeVersion"]
        if isinstance(raw.get("curseforgeApiKey"), str):
            data["curseforgeApiKey"] = raw["curseforgeApiKey"]
        if isinstance(raw.get("hideOnRun"), bool):
            data["hideOnRun"] = raw["hideOnRun"]

        if isinstance(raw.get("profiles"), list):
            profiles = []
            for entry in raw["profiles"]:
                if isinstance(entry, str) and entry.strip():
                    profiles.append(self._offline_account(entry.strip()))
                elif isinstance(entry, dict):
                    if self._looks_like_microsoft_account(entry):
                        account = copy.deepcopy(entry)
                        name = str(account.get("username")
                                   or account.get("name") or "").strip()
                        account["name"] = name
                        account["type"] = "microsoft"
                        profiles.append(account)
                    else:
                        name = str(entry.get("name")
                                   or entry.get("pseudo") or "").strip()
                        if name:
                            profiles.append(
                                self._offline_account(name, entry.get("uuid")))
            data["profiles"] = profiles

        if isinstance(raw.get("versions"), list):
            loaded = []
            for version in raw["versions"]:
                if not isinstance(version, dict) or not version.get("name"):
                    continue
                normalized = self._normalize_version_data(version,
                                                          strict_version=False)
                if normalized is not None:
                    loaded.append(normalized)
            data["versions"] = loaded

        if isinstance(raw.get("installedMods"), list):
            data["installedMods"] = [
                m.strip() for m in raw["installedMods"]
                if isinstance(m, str) and m.strip()
            ]

    def _legacy_profile_to_version(self, legacy):
        if isinstance(legacy, str):
            name = legacy.strip()
            if not name:
                return None
            return self._normalize_version_data(
                {"name": name, "version": name, "modloader": "vanilla"},
                strict_version=False)
        if not isinstance(legacy, dict):
            return None
        legacy_type = str(legacy.get("type") or "vanilla").lower()
        if legacy_type in ("alpha", "beta"):
            legacy_type = "snapshot"
        modloader = str(legacy.get("modloader") or legacy_type or "vanilla").lower()
        if modloader not in ("vanilla", "snapshot") + self.LOADER_NAMES:
            modloader = "vanilla"
        loader_version = legacy.get("loaderVersion")
        if loader_version is None:
            if modloader in self.LOADER_NAMES:
                loader_version = legacy.get("loader") or ""
            else:
                loader_version = ""
        loader_version = str(loader_version or "")
        return self._normalize_version_data({
            "name": legacy.get("name") or legacy.get("version") or "profile",
            "version": legacy.get("version") or "latest",
            "modloader": modloader,
            "loaderVersion": loader_version,
            "isolated": bool(legacy.get("isolated", False)),
            "enable_demo": bool(legacy.get("enable_demo", False)),
            "enable_multiplayer": bool(legacy.get("enable_multiplayer", True)),
            "enable_chat": bool(legacy.get("enable_chat", True)),
            "enable_quick_play": bool(legacy.get("enable_quick_play", False)),
            "quick_play": legacy.get("quick_play") or {},
        }, strict_version=False)

    @staticmethod
    def _version_to_legacy(version):
        if not isinstance(version, dict):
            return None
        modloader = str(version.get("modloader", "vanilla") or "vanilla").lower()
        if modloader in ("vanilla", "snapshot") + AppDataStore.LOADER_NAMES:
            profile_type = modloader
        else:
            profile_type = "vanilla"
        if profile_type == "legacyfabric":
            # The old launcher does not know LegacyFabric; keep a valid type.
            profile_type = "fabric"
        loader = ""
        if modloader in AppDataStore.LOADER_NAMES:
            loader = str(version.get("loaderVersion", "") or "")
        return {
            "name": version.get("name", ""),
            "type": profile_type,
            "version": version.get("version", ""),
            "loader": loader,
            "isolated": bool(version.get("isolated", False)),
            "enable_demo": bool(version.get("enable_demo", False)),
            "enable_multiplayer": bool(version.get("enable_multiplayer", True)),
            "enable_chat": bool(version.get("enable_chat", True)),
            "enable_quick_play": bool(version.get("enable_quick_play", False)),
            "quick_play": dict(version.get("quick_play") or {}),
        }

    def _normalize_version_data(self, data, strict_version=True):
        if not isinstance(data, dict):
            return None
        name = str(data.get("name", "")).strip()
        if not name:
            return None
        version = str(data.get("version", "")).strip()
        if strict_version and not version:
            return None
        if not version:
            version = "latest"

        modloader = str(data.get("modloader", "vanilla")).strip() or "vanilla"
        loader_version = str(data.get("loaderVersion", "")).strip()
        enable_quick_play = bool(data.get("enable_quick_play", False))
        qp_raw = data.get("quick_play", {})
        if not isinstance(qp_raw, dict):
            qp_raw = {}
        quick_play = {}
        if enable_quick_play:
            if qp_raw.get("host"):
                quick_play["host"] = str(qp_raw["host"]).strip()
                try:
                    quick_play["port"] = int(qp_raw.get("port", 25565))
                except (TypeError, ValueError):
                    quick_play["port"] = 25565
            elif qp_raw.get("name"):
                quick_play["name"] = str(qp_raw["name"]).strip()
        return {
            "name": name,
            "version": version,
            "modloader": modloader,
            "loaderVersion": loader_version,
            "isolated": bool(data.get("isolated", False)),
            "enable_demo": bool(data.get("enable_demo", False)),
            "enable_multiplayer": bool(data.get("enable_multiplayer", True)),
            "enable_chat": bool(data.get("enable_chat", True)),
            "enable_quick_play": enable_quick_play,
            "quick_play": quick_play,
        }

    def _ensure_default_profile(self):
        profiles = []
        for account in self._data.get("profiles") or []:
            if isinstance(account, dict):
                name = str(account.get("name") or account.get("username")
                           or account.get("pseudo") or "").strip()
                if name:
                    account["name"] = name
                    profiles.append(account)
            elif isinstance(account, str) and account.strip():
                profiles.append(self._offline_account(account.strip()))
        if not profiles:
            profiles = [self._offline_account("Steve")]
            self._data["activeProfile"] = 0
        self._data["profiles"] = profiles
        n = len(profiles)
        if not (0 <= self._data.get("activeProfile", 0) < n):
            self._data["activeProfile"] = 0

    def _clamp_active_version(self):
        n = len(self._data["versions"])
        if n == 0:
            self._data["activeVersion"] = 0
        elif not (0 <= self._data.get("activeVersion", 0) < n):
            self._data["activeVersion"] = n - 1

    # ------------------------------------------------------------------
    # Persistence (same file and schema as the legacy Tk launcher)
    # ------------------------------------------------------------------
    def _save(self):
        with self._save_lock:
            data = self._data
            width = int(data.get("width", 800))
            height = int(data.get("height", 600))
            memory = int(data.get("memory", 1024))
            out = copy.deepcopy(self._extra)

            accounts = {}
            active_name = ""
            profiles = data.get("profiles") or []
            active_index = data.get("activeProfile", 0)
            if 0 <= active_index < len(profiles):
                active_name = str(profiles[active_index].get("name") or "")
            for account in profiles:
                name = str(account.get("name") or account.get("username")
                           or account.get("pseudo") or "").strip()
                if not name:
                    continue
                if str(account.get("type", "")).lower() == "microsoft":
                    entry = {k: copy.deepcopy(v) for k, v in account.items()
                             if k != "name"}
                    entry["username"] = str(account.get("username") or name)
                    entry["type"] = "microsoft"
                    for field in ("access_token", "uuid", "client_id",
                                  "refresh_token", "app_id", "redirect_uri",
                                  "xuid"):
                        entry.setdefault(field, "")
                    accounts[entry["username"]] = entry
                else:
                    accounts[name] = {
                        "pseudo": name,
                        "uuid": str(account.get("uuid") or uuid.uuid4()),
                    }
            out["accounts"] = accounts
            out.setdefault("name", active_name or "Steve")
            if not out.get("uuid"):
                out["uuid"] = str(uuid.uuid4())
            out.setdefault("onlineaccount", None)
            out["sel_account"] = active_name

            versions = data.get("versions") or []
            out["profiles"] = [self._version_to_legacy(v) for v in versions]
            active_version = None
            v_idx = data.get("activeVersion", 0)
            if 0 <= v_idx < len(versions):
                active_version = versions[v_idx]
            out["selected_profile"] = (
                self._version_to_legacy(active_version)
                if active_version is not None else None)

            out["resolution"] = f"{width}x{height}"
            out["memory"] = memory
            out["width"] = width
            out["height"] = height
            out["curseforgeApiKey"] = str(data.get("curseforgeApiKey", ""))
            out["hideOnRun"] = bool(data.get("hideOnRun", True))
            out["installedMods"] = list(data.get("installedMods", []))

            try:
                os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
                tmp_path = CONFIG_FILE + ".tmp"
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(out, f, ensure_ascii=False, indent=2)
                os.replace(tmp_path, CONFIG_FILE)
            except OSError as e:
                print(f"[AppData] save failed: {e}")

    def _apply_opt(self, key, value, signal):
        if key == "memory":
            lo, hi = self._min_memory, self._max_memory
        else:
            lo, hi = self.LIMITS[key]
        v = max(lo, min(hi, int(value)))
        if v != self._data[key]:
            self._data[key] = v
            self._save()
            signal.emit()

    def _emitAll(self):
        self.widthChanged.emit()
        self.heightChanged.emit()
        self.memoryChanged.emit()
        self.profilesChanged.emit()
        self.activeProfileChanged.emit()
        self.deletionSelectionChanged.emit()
        self.currentVersionChanged.emit()
        self.versionsChanged.emit()
        self.activeVersionChanged.emit()
        self.installedModsChanged.emit()
        self.curseforgeApiKeyChanged.emit()
        self.hideOnRunChanged.emit()

    def _get_width(self):
        return int(self._data["width"])

    def _set_width(self, v):
        self._apply_opt("width", v, self.widthChanged)

    width = Property(int, _get_width, _set_width, notify=widthChanged)

    def _get_height(self):
        return int(self._data["height"])

    def _set_height(self, v):
        self._apply_opt("height", v, self.heightChanged)

    height = Property(int, _get_height, _set_height, notify=heightChanged)

    def _get_hideOnRun(self):
        return bool(self._data.get("hideOnRun", True))

    def _set_hideOnRun(self, v):
        v = bool(v)
        if v != self._data.get("hideOnRun", True):
            self._data["hideOnRun"] = v
            self._save()
            self.hideOnRunChanged.emit()

    hideOnRun = Property(bool, _get_hideOnRun, _set_hideOnRun,
                        notify=hideOnRunChanged)

    def _get_memory(self):
        return int(self._data["memory"])

    def _set_memory(self, v):
        self._apply_opt("memory", v, self.memoryChanged)

    memory = Property(int, _get_memory, _set_memory, notify=memoryChanged)

    def _get_min_memory(self):
        return int(self._min_memory)

    def _get_max_memory(self):
        return int(self._max_memory)

    def _get_memory_step(self):
        return int(MEMORY_STEP_MB)

    minMemory = Property(int, _get_min_memory, constant=True)
    maxMemory = Property(int, _get_max_memory, constant=True)
    memoryStep = Property(int, _get_memory_step, constant=True)

    @Slot(result="QVariantMap")
    def memoryBounds(self):
        """Bounds used by the legacy memory slider (min/max/step in MB)."""
        return {
            "min": int(self._min_memory),
            "max": int(self._max_memory),
            "step": int(MEMORY_STEP_MB),
        }

    def _get_profile_names(self):
        return [p["name"] for p in self._data["profiles"]]

    profileNames = Property("QStringList", _get_profile_names,
                            notify=profilesChanged)

    def _get_active_profile(self):
        return self._data["activeProfile"]

    def _set_active_profile(self, idx):
        if 0 <= idx < len(self._data["profiles"]) \
                and idx != self._data["activeProfile"]:
            self._data["activeProfile"] = idx
            self._save()
            self.activeProfileChanged.emit()

    activeProfile = Property(int, _get_active_profile, _set_active_profile,
                             notify=activeProfileChanged)

    @Slot(str, result=str)
    def profileType(self, name):
        """Return ``"microsoft"`` or ``"offline"`` for an account/profile."""
        for account in self._data["profiles"]:
            if account.get("name") == name:
                return "microsoft" if str(
                    account.get("type", "")).lower() == "microsoft" else "offline"
        return "offline"

    @Slot(str, result=bool)
    def isMicrosoftAccount(self, name):
        return self.profileType(name) == "microsoft"

    def active_account(self):
        """Copy of the selected account dictionary (used by GameStore)."""
        profiles = self._data["profiles"]
        idx = self._data.get("activeProfile", 0)
        if 0 <= idx < len(profiles):
            return copy.deepcopy(profiles[idx])
        return {}

    def _get_active_account(self):
        return self.active_account()

    activeAccountDict = Property("QVariantMap", _get_active_account,
                                 notify=activeProfileChanged)

    def _get_deletion_selection(self):
        return list(self._deletion_selection)

    deletionSelection = Property("QStringList", _get_deletion_selection,
                                 notify=deletionSelectionChanged)

    def _get_current_version(self):
        return self._data.get("currentVersion", "")

    def _set_current_version(self, v):
        v = str(v or "")
        if v != self._data.get("currentVersion", ""):
            self._data["currentVersion"] = v
            self._save()
            self.currentVersionChanged.emit()

    currentVersion = Property(str, _get_current_version,
                              _set_current_version,
                              notify=currentVersionChanged)

    def _get_versions(self):
        return self._data["versions"]

    versions = Property("QVariantList", _get_versions, notify=versionsChanged)

    def _get_active_version(self):
        return self._data.get("activeVersion", 0)

    def _set_active_version(self, idx):
        n = len(self._data["versions"])
        if 0 <= idx < n and idx != self._data.get("activeVersion", 0):
            self._data["activeVersion"] = idx
            self._save()
            self.activeVersionChanged.emit()

    activeVersion = Property(int, _get_active_version, _set_active_version,
                             notify=activeVersionChanged)

    def _get_active_version_dict(self):
        versions = self._data["versions"]
        idx = self._data.get("activeVersion", 0)
        if 0 <= idx < len(versions):
            return versions[idx]
        return None

    activeVersionDict = Property("QVariantMap", _get_active_version_dict,
                                  notify=activeVersionChanged)

    @Slot("QVariantMap")
    def addVersion(self, data):
        normalized = self._normalize_version_data(data, strict_version=True)
        if normalized is None:
            return
        if any(v["name"].lower() == normalized["name"].lower()
               for v in self._data["versions"]):
            return
        self._data["versions"].append(normalized)
        self._clamp_active_version()
        self._save()
        self.versionsChanged.emit()
        self.activeVersionChanged.emit()

    @Slot(str, result=bool)
    def selectVersionByName(self, name):
        for index, version in enumerate(self._data["versions"]):
            if version.get("name") == name:
                self._set_active_version(index)
                return True
        return False

    @Slot(int, "QVariantMap")
    def updateVersion(self, index, data):
        versions = self._data["versions"]
        if not (0 <= index < len(versions)):
            return
        normalized = self._normalize_version_data(data, strict_version=True)
        if normalized is None:
            return
        if any(i != index and v["name"].lower() == normalized["name"].lower()
               for i, v in enumerate(versions)):
            return
        versions[index] = normalized
        self._save()
        self.versionsChanged.emit()

    @Slot(int)
    def removeVersion(self, index):
        versions = self._data["versions"]
        if not (0 <= index < len(versions)):
            return
        old_active = self._data.get("activeVersion", 0)
        versions.pop(index)
        if len(versions) == 0:
            new_active = 0
        elif index < old_active:
            new_active = old_active - 1
        elif index == old_active:
            new_active = min(index, len(versions) - 1)
        else:
            new_active = old_active
        self._data["activeVersion"] = new_active
        self._save()
        self.versionsChanged.emit()
        self.activeVersionChanged.emit()

    def _get_curseforge_api_key(self):
        return self._data.get("curseforgeApiKey", "")

    def _set_curseforge_api_key(self, v):
        v = str(v or "")
        if v != self._data.get("curseforgeApiKey", ""):
            self._data["curseforgeApiKey"] = v
            self._save()
            self.curseforgeApiKeyChanged.emit()

    curseforgeApiKey = Property(str, _get_curseforge_api_key,
                                _set_curseforge_api_key,
                                notify=curseforgeApiKeyChanged)

    def _get_installed_mods(self):
        return self._data.get("installedMods", [])

    def _set_installed_mods(self, v):
        mods = [str(m).strip() for m in (v or []) if str(m).strip()]
        self._data["installedMods"] = mods
        self._save()
        self.installedModsChanged.emit()

    installedMods = Property("QStringList", _get_installed_mods,
                             _set_installed_mods,
                             notify=installedModsChanged)

    @Slot(str, result=bool)
    def addProfile(self, name):
        name = str(name or "").strip()
        if not name:
            return False
        if any(p["name"].lower() == name.lower()
               for p in self._data["profiles"]):
            return False
        self._data["profiles"].append(self._offline_account(name))
        self._save()
        self.profilesChanged.emit()
        return True

    @Slot(str, str, result=bool)
    def renameProfile(self, old_name, new_name):
        old_name = (old_name or "").strip()
        new_name = (new_name or "").strip()
        if not old_name or not new_name or old_name == new_name:
            return False
        if any(p["name"].lower() == new_name.lower()
               for p in self._data["profiles"]):
            return False
        target = None
        for p in self._data["profiles"]:
            if p["name"] == old_name:
                target = p
                break
        if target is None:
            return False
        if str(target.get("type", "")).lower() == "microsoft":
            # Renaming a Microsoft account would desynchronise it from its
            # profile; sign in again with another account instead.
            return False
        target["name"] = new_name
        target["pseudo"] = new_name
        if old_name in self._deletion_selection:
            self._deletion_selection.discard(old_name)
            self._deletion_selection.add(new_name)
            self.deletionSelectionChanged.emit()
        self._save()
        self.profilesChanged.emit()
        return True

    @Slot("QVariantMap")
    def upsertMicrosoftAccount(self, account):
        """Register (or update) a Microsoft account after a successful login."""
        if not isinstance(account, dict):
            return
        name = str(account.get("username") or account.get("name") or "").strip()
        if not name:
            return
        entry = copy.deepcopy(account)
        entry["name"] = name
        entry["type"] = "microsoft"
        for field in ("access_token", "uuid", "client_id", "refresh_token",
                      "app_id", "redirect_uri", "xuid"):
            entry.setdefault(field, "")
        profiles = self._data["profiles"]
        target = None
        for index, p in enumerate(profiles):
            if p["name"].lower() == name.lower():
                target = index
                break
            if (p.get("type") == "microsoft"
                    and entry.get("uuid")
                    and str(p.get("uuid", "")).lower()
                    == str(entry["uuid"]).lower()):
                target = index
                break
        if target is not None:
            profiles[target] = entry
            self._data["activeProfile"] = target
        else:
            profiles.append(entry)
            self._data["activeProfile"] = len(profiles) - 1
        self._save()
        self.profilesChanged.emit()
        self.activeProfileChanged.emit()

    def update_account(self, account):
        """Persist refreshed Microsoft tokens without touching the selection."""
        if not isinstance(account, dict):
            return
        name = str(account.get("username") or account.get("name") or "").strip()
        if not name:
            return
        profiles = self._data["profiles"]
        account_uuid = str(account.get("uuid") or "").lower()
        for index, p in enumerate(profiles):
            if str(p.get("type", "")).lower() != "microsoft":
                continue
            same_name = p.get("name") == name
            same_uuid = (account_uuid
                         and str(p.get("uuid") or "").lower() == account_uuid)
            if same_name or same_uuid:
                old_name = p.get("name", "")
                entry = copy.deepcopy(p)
                entry.update(copy.deepcopy(account))
                entry["name"] = name
                entry["type"] = "microsoft"
                profiles[index] = entry
                self._save()
                if old_name != name:
                    self.profilesChanged.emit()
                return

    @Slot(str)
    def toggleCheckedForDeletion(self, name):
        if name in self._deletion_selection:
            self._deletion_selection.discard(name)
        else:
            self._deletion_selection.add(name)
        self.deletionSelectionChanged.emit()

    @Slot()
    def clearDeletionSelection(self):
        if self._deletion_selection:
            self._deletion_selection.clear()
            self.deletionSelectionChanged.emit()

    @Slot()
    def confirmDeletion(self):
        if not self._deletion_selection:
            return
        profiles = self._data["profiles"]
        new_profiles = [p for p in profiles
                        if p["name"] not in self._deletion_selection]
        if not new_profiles:
            return
        old_active_name = (profiles[self._data["activeProfile"]]["name"]
                           if 0 <= self._data["activeProfile"] < len(profiles)
                           else None)
        self._data["profiles"] = new_profiles
        new_active = 0
        if old_active_name:
            for i, p in enumerate(new_profiles):
                if p["name"] == old_active_name:
                    new_active = i
                    break
        self._data["activeProfile"] = new_active
        self._deletion_selection.clear()
        self._save()
        self.profilesChanged.emit()
        self.activeProfileChanged.emit()
        self.deletionSelectionChanged.emit()

    @Slot()
    def reload(self):
        self._extra = {}
        self._data = self._load()
        self._ensure_default_profile()
        self._clamp_active_version()
        self._deletion_selection.clear()
        self._emitAll()

    @Slot()
    def resetToDefaults(self):
        self._extra = {}
        self._data = self._empty_data()
        self._ensure_default_profile()
        self._clamp_active_version()
        self._deletion_selection.clear()
        self._save()
