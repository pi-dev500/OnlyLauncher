import os
import json
import threading
from PySide6.QtCore import Signal, Property, Slot

from .refreshable import RefreshableStore
from ..config import LOADERS_FILE
from ..helpers import (
    load_version_manifest, save_version_manifest,
    version_manifest_fresh, loaders_file_fresh,
)
from ..network import fetch_version_manifest
from ..loaders import build_loaders_manifest


class VersionStore(RefreshableStore):
    versionsChanged = Signal()
    loadersChanged = Signal()

    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self._app_data = app_data
        self._manifest = load_version_manifest()
        self._versions_cache = None
        self._releases_cache = None
        self._snapshots_cache = None
        self._loaders_cache = None
        self._loaders_refreshing = False
        self._loaders_lock = threading.Lock()

        if self._manifest:
            self._on_manifest_loaded()

        self._loaders_cache = self._load_loaders_file()

    def _build_versions(self):
        if not self._manifest:
            return []
        return [
            {
                "id": v.get("id", ""),
                "type": v.get("type", "release"),
                "releaseTime": v.get("releaseTime", ""),
            }
            for v in self._manifest.get("versions", [])
            if v.get("id")
        ]

    def _on_manifest_loaded(self):
        self._versions_cache = None
        self._releases_cache = None
        self._snapshots_cache = None
        self.versionsChanged.emit()
        self._apply_default_version()

    def _apply_default_version(self):
        if not self._app_data:
            return
        latest = self._get_latest_release()
        if not latest:
            return
        current = self._app_data.currentVersion
        if not current:
            self._app_data.currentVersion = latest
            return
        ids = {v.get("id") for v in self._manifest.get("versions", [])}
        if current not in ids:
            self._app_data.currentVersion = latest

    def _get_versions(self):
        if self._versions_cache is None:
            self._versions_cache = self._build_versions()
        return self._versions_cache

    versions = Property("QVariantList", _get_versions, notify=versionsChanged)

    def _get_releases(self):
        if self._releases_cache is None:
            self._releases_cache = [v for v in self._build_versions()
                                    if v["type"] == "release"]
        return self._releases_cache

    releases = Property("QVariantList", _get_releases, notify=versionsChanged)

    def _get_snapshots(self):
        if self._snapshots_cache is None:
            self._snapshots_cache = [v for v in self._build_versions()
                                     if v["type"] != "release"]
        return self._snapshots_cache

    snapshots = Property("QVariantList", _get_snapshots, notify=versionsChanged)

    def _get_latest_release(self):
        if not self._manifest:
            return ""
        return self._manifest.get("latest", {}).get("release", "")

    latestRelease = Property(str, _get_latest_release, notify=versionsChanged)

    def _get_latest_snapshot(self):
        if not self._manifest:
            return ""
        return self._manifest.get("latest", {}).get("snapshot", "")

    latestSnapshot = Property(str, _get_latest_snapshot, notify=versionsChanged)

    def _load_loaders_file(self):
        try:
            with open(LOADERS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def _get_loaders(self):
        if self._loaders_cache is None:
            self._loaders_cache = self._load_loaders_file()
        return self._loaders_cache

    loaders = Property("QVariantMap", _get_loaders, notify=loadersChanged)

    def _get_loaders_refreshing(self):
        return self._loaders_refreshing

    def _set_loaders_refreshing(self, v):
        if self._loaders_refreshing != v:
            self._loaders_refreshing = v
            self.loadersChanged.emit()

    loadersRefreshing = Property(bool, _get_loaders_refreshing,
                                 _set_loaders_refreshing,
                                 notify=loadersChanged)

    @Slot()
    def rebuildLoaders(self):
        with self._loaders_lock:
            if self._loaders_refreshing:
                return
            self._set_loaders_refreshing(True)

        def _target():
            try:
                build_loaders_manifest()
                self._loaders_cache = None
                self.loadersChanged.emit()
            finally:
                self._set_loaders_refreshing(False)

        threading.Thread(target=_target, daemon=True).start()

    @Slot()
    def ensureLoadersFresh(self):
        if not self._loaders_cache or not loaders_file_fresh():
            self.rebuildLoaders()

    @Slot()
    def refresh(self):
        self.forceRefresh()

    @Slot()
    def forceRefresh(self):
        self._runRefresh(self._refresh_worker)

    def _refresh_worker(self):
        data = fetch_version_manifest()
        if data is not None:
            save_version_manifest(data)
            self._manifest = data
            self._on_manifest_loaded()

    @Slot()
    def ensureFresh(self):
        if not self._manifest or not version_manifest_fresh():
            self.refresh()