import json
import threading
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Property, Slot

from .. import accounts as auth_accounts
from ..config import LOADERS_FILE
from ..crash_report import LoggingStreamRunner
from ..mods_fs import MC_ROOT, instance_dir, is_mod_capable

try:
    from portablemc.standard import Version, Context
    from portablemc.fabric import FabricVersion
    from portablemc.forge import ForgeVersion, _NeoForgeVersion
    from portablemc.optifine import OptifineVersion
    HAS_PORTABLEMC = True
except ImportError:
    HAS_PORTABLEMC = False


class _Watcher:
    def __init__(self, store):
        self._store = store
        self._total = 0
        self._done = 0

    def handle(self, event):
        try:
            from portablemc.standard import (
                DownloadStartEvent, DownloadProgressEvent,
                DownloadCompleteEvent,
            )
            if isinstance(event, DownloadStartEvent):
                self._total = max(1, event.size)
                self._done = 0
                self._store._set_progress(
                    f"Downloading {event.size / 1048576:.0f} MB")
                self._store._set_progress_fraction(0.0)
            elif isinstance(event, DownloadProgressEvent):
                if event.done is not None:
                    self._done += event.size
                    frac = min(1.0, self._done / self._total) if self._total else 0
                    self._store._set_progress_fraction(frac)
                    self._store._set_progress(
                        f"Downloading… {int(frac * 100)}%")
            elif isinstance(event, DownloadCompleteEvent):
                self._store._set_progress_fraction(1.0)
                self._store._set_progress("Download complete")
            else:
                self._store._set_progress("Installing…")
        except Exception:
            pass


class GameStore(QObject):
    startingChanged = Signal()
    runningChanged = Signal()
    progressChanged = Signal()
    progressFractionChanged = Signal()
    errorChanged = Signal()
    gameStarted = Signal()
    gameStopped = Signal()
    canStartChanged = Signal()
    crashReport = Signal(str)

    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self._app_data = app_data
        self._starting = False
        self._running = False
        self._progress = ""
        self._progress_fraction = 0.0
        self._error = ""
        app_data.activeVersionChanged.connect(self.canStartChanged.emit)
    
    def _get_progress_fraction(self):
        return self._progress_fraction

    def _set_progress_fraction(self, v):
        v = max(0.0, min(1.0, float(v)))
        if self._progress_fraction != v:
            self._progress_fraction = v
            self.progressFractionChanged.emit()

    progressFraction = Property(float, _get_progress_fraction,
                                _set_progress_fraction,
                                notify=progressFractionChanged)

    def _get_starting(self): return self._starting
    def _set_starting(self, v):
        if self._starting != v:
            self._starting = v
            self.startingChanged.emit()
            self.canStartChanged.emit()
    starting = Property(bool, _get_starting, _set_starting,
                        notify=startingChanged)

    def _get_running(self): return self._running
    def _set_running(self, v):
        if self._running != v:
            self._running = v
            self.runningChanged.emit()
            self.canStartChanged.emit()
    running = Property(bool, _get_running, _set_running,
                       notify=runningChanged)

    def _get_progress(self): return self._progress
    def _set_progress(self, v):
        if self._progress != v:
            self._progress = v
            self.progressChanged.emit()
    progress = Property(str, _get_progress, _set_progress,
                        notify=progressChanged)

    def _get_error(self): return self._error
    def _set_error(self, v):
        if self._error != v:
            self._error = v
            self.errorChanged.emit()
    error = Property(str, _get_error, _set_error, notify=errorChanged)

    def _get_can_start(self):
        v = self._app_data.activeVersionDict
        return v is not None and not self._starting and not self._running
    
    canStart = Property(bool, _get_can_start, notify=canStartChanged)
    
    @Slot()
    def start(self):
        if self._starting or self._running:
            return
        if not HAS_PORTABLEMC:
            self._set_error("portablemc is not installed (pip install portablemc)")
            return
        version = self._app_data.activeVersionDict
        if not version:
            self._set_error("No active version")
            return
        self._set_error("")
        self._set_starting(True)
        threading.Thread(target=self._worker, args=(version,),
                         daemon=True).start()

    def _worker(self, version):
        report_text = ""
        try:
            env = self._build_environment(version)
            self._set_progress_fraction(0.0)
            self._set_progress("Installing…")
            result = env.install(watcher=_Watcher(self))
            # The Environment returned by install() carries the JVM arguments;
            # the Version object itself does not.
            try:
                result.jvm_args.append(f"-Xmx{int(self._app_data.memory)}M")
                result.jvm_args.extend(["-Duser.language=fr", "-Duser.country=FR"])
            except Exception:
                pass
            self._set_progress_fraction(1.0)
            self._set_progress("Launching…")
            self._set_starting(False)
            self._set_running(True)
            self.gameStarted.emit()

            target = result if (result is not None and hasattr(result, "run")) else env
            if not hasattr(target, "run"):
                raise RuntimeError(f"Cannot launch: {type(target).__name__} has no run()")
            runner = LoggingStreamRunner()
            target.run(runner=runner)
            report = runner.build_report(getattr(target, "context", None))
            if report.is_crash:
                report_text = report.format_text()
        except Exception as e:
            self._set_error(str(e))
        finally:
            self._set_starting(False)
            self._set_running(False)
            self._set_progress_fraction(0.0)
            self.gameStopped.emit()
            if report_text:
                self.crashReport.emit(report_text)

    @staticmethod
    def _latest_neoforge_version(mc_version):
        """Resolve a NeoForge build for a Minecraft version (legacy configs)."""
        try:
            with open(LOADERS_FILE, encoding="utf-8") as f:
                data = json.load(f)
            versions = [str(v) for v in (data.get("neoforge") or [])]
        except (OSError, ValueError):
            versions = []
        parts = str(mc_version or "").split(".")
        if len(parts) >= 2 and parts[0] == "1":
            prefix = f"{parts[1]}.{parts[2] if len(parts) >= 3 else '0'}."
        elif len(parts) >= 2:
            prefix = ".".join(parts[:2]) + "."
        else:
            return ""
        for version in versions:
            if version.startswith(prefix):
                return version
        return ""

    def _build_environment(self, v):
        ml = str(v.get("modloader", "vanilla")).lower()
        mc = v.get("version", "")
        lv = v.get("loaderVersion", "")

        # Mod-capable versions are ALWAYS isolated → mods are per version
        if is_mod_capable(v):
            work_dir = Path(instance_dir(v))
        elif v.get("isolated"):
            work_dir = Path(instance_dir(v))
        else:
            work_dir = Path(MC_ROOT)

        ctx = Context(work_dir=work_dir)

        lv = str(lv or "").strip()
        if lv.lower() == "recommended":
            lv = "recommended"
        if ml in ("vanilla", "snapshot", ""):
            env = Version(mc, context=ctx)
        elif ml == "fabric":
            args = [mc] if (not lv or lv.lower() == "recommended") else [mc, lv]
            env = FabricVersion.with_fabric(*args, context=ctx)
        elif ml == "quilt":
            args = [mc] if (not lv or lv.lower() == "recommended") else [mc, lv]
            env = FabricVersion.with_quilt(*args, context=ctx)
        elif ml == "legacyfabric":
            args = [mc] if (not lv or lv.lower() == "recommended") else [mc, lv]
            env = FabricVersion._with_legacyfabric(*args, context=ctx)
        elif ml == "forge":
            vname = mc if (not lv or lv.lower() == "recommended") else f"{mc}-{lv}"
            env = ForgeVersion(vname, context=ctx)
        elif ml == "neoforge":
            if not lv or lv.lower() == "recommended":
                lv = (self._latest_neoforge_version(mc)
                      or (mc if str(mc).startswith("1.") else ""))
            if not lv:
                raise ValueError("NeoForge requires a loader version")
            env = _NeoForgeVersion(lv, context=ctx)
        elif ml == "optifine":
            version = f"{mc}:{lv}" if lv else mc
            env = OptifineVersion(version=version, context=ctx)
        else:
            raise ValueError(f"Unsupported loader: {ml}")

        # Apply the launcher options (resolution, memory, selected account).
        try:
            width = int(self._app_data.width)
            height = int(self._app_data.height)
            if width > 0 and height > 0:
                env.resolution = (width, height)
        except Exception:
            pass
        account = self._app_data.active_account()
        if str(account.get("type", "")).lower() == "microsoft":
            refreshed = auth_accounts.refresh_account(account)
            self._app_data.update_account(refreshed)
            env.auth_session = auth_accounts.make_session(refreshed)
        else:
            name = str(account.get("name") or account.get("pseudo") or "Steve")
            account_uuid = str(account.get("uuid") or "")
            env.set_auth_offline(name, account_uuid if len(account_uuid) == 32 else None)

        if v.get("enable_demo"):
            env.demo = True
        if v.get("enable_multiplayer") is False:
            env.disable_multiplayer = True
        if v.get("enable_chat") is False:
            env.disable_chat = True
        if v.get("enable_quick_play"):
            qp = v.get("quick_play") or {}
            if qp.get("host"):
                env.set_quick_play_multiplayer(
                    host=qp["host"], port=int(qp.get("port", 25565)))
            elif qp.get("name"):
                env.set_quick_play_singleplayer(level_name=qp["name"])

        return env