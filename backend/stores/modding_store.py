import os
import json
import threading
from PySide6.QtCore import QObject, Signal, Property, Slot

from .. import modpack
from ..config import SESSION
from ..mods_fs import (
    MC_ROOT, safe_dir_name,
    mods_dir_for_category, list_installed, read_meta, write_meta,
    add_meta_entry, remove_meta_entry, is_mod_capable,
    can_install_category, find_installed, ALL_CATEGORIES,
)


class ModdingStore(QObject):
    resultsChanged = Signal()
    loadingChanged = Signal()
    errorChanged = Signal()
    totalHitsChanged = Signal()
    installedChanged = Signal()
    needsCurseforgeKeyChanged = Signal()
    pageChanged = Signal()
    installBusyChanged = Signal()
    installStatusChanged = Signal()
    installProgressChanged = Signal()
    installErrorChanged = Signal()
    modpackInstalled = Signal(str)

    _modpackReady = Signal("QVariantMap")
    _modpackFailed = Signal(str)
    _modpackStatus = Signal(str)
    _modpackProgress = Signal(float)

    MODRINTH_SEARCH = "https://api.modrinth.com/v2/search"
    CURSEFORGE_SEARCH = "https://api.curseforge.com/v1/mods/search"

    CATEGORY_MODRINTH = {
        "mods": "mod", "modpacks": "modpack", "shaders": "shader",
        "textures": "resourcepack", "datapacks": "datapack",
    }
    CATEGORY_CURSEFORGE = {
        "mods": 6, "modpacks": 4471, "shaders": 6552,
        "textures": 12, "datapacks": 6945,
    }
    LOADER_CURSEFORGE = {
        "forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6,
    }
    REVERSE_CATEGORY_MODRINTH = {
        "mod": "mods", "modpack": "modpacks", "shader": "shaders",
        "resourcepack": "textures", "datapack": "datapacks",
    }
    REVERSE_CATEGORY_CURSEFORGE = {
        6: "mods", 4471: "modpacks", 6552: "shaders",
        12: "textures", 6945: "datapacks",
    }

    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self._app_data = app_data
        self._results = []
        self._total_hits = 0
        self._loading = False
        self._error = ""
        self._needs_curseforge_key = False
        self._page = 0
        self._lock = threading.Lock()
        self._job_id = 0
        self._install_busy = False
        self._install_status = ""
        self._install_progress = 0.0
        self._install_error = ""

        app_data.activeVersionChanged.connect(self.installedChanged.emit)
        self._modpackReady.connect(self._on_modpack_ready)
        self._modpackFailed.connect(self._on_modpack_failed)
        self._modpackStatus.connect(self._set_install_status)
        self._modpackProgress.connect(self._set_install_progress)
        app_data.curseforgeApiKeyChanged.connect(
            lambda: self._set_needs_curseforge_key(False))

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    def _get_results(self):
        return self._results

    def _set_results(self, value):
        self._results = value
        self.resultsChanged.emit()

    results = Property("QVariantList", _get_results, _set_results,
                       notify=resultsChanged)

    def _get_loading(self):
        return self._loading

    def _set_loading(self, value):
        if self._loading != value:
            self._loading = value
            self.loadingChanged.emit()

    loading = Property(bool, _get_loading, _set_loading, notify=loadingChanged)

    def _get_error(self):
        return self._error

    def _set_error(self, value):
        if self._error != value:
            self._error = value
            self.errorChanged.emit()

    error = Property(str, _get_error, _set_error, notify=errorChanged)

    def _get_total_hits(self):
        return self._total_hits

    def _set_total_hits(self, value):
        if self._total_hits != value:
            self._total_hits = value
            self.totalHitsChanged.emit()

    totalHits = Property(int, _get_total_hits, _set_total_hits,
                         notify=totalHitsChanged)

    def _get_page(self):
        return self._page

    def _set_page(self, value):
        if self._page != value:
            self._page = value
            self.pageChanged.emit()

    page = Property(int, _get_page, _set_page, notify=pageChanged)

    def _get_needs_curseforge_key(self):
        return self._needs_curseforge_key

    def _set_needs_curseforge_key(self, value):
        if self._needs_curseforge_key != value:
            self._needs_curseforge_key = value
            self.needsCurseforgeKeyChanged.emit()

    needsCurseforgeKey = Property(bool, _get_needs_curseforge_key,
                                  _set_needs_curseforge_key,
                                  notify=needsCurseforgeKeyChanged)

    def _get_installed(self):
        v = self._app_data.activeVersionDict
        if not v:
            return []
        return list_installed(v)

    installed = Property("QVariantList", _get_installed,
                         notify=installedChanged)

    def _get_can_install_mods(self):
        v = self._app_data.activeVersionDict
        return is_mod_capable(v)

    canInstallMods = Property(bool, _get_can_install_mods,
                              notify=installedChanged)

    def _get_install_busy(self):
        return self._install_busy

    def _set_install_busy(self, value):
        value = bool(value)
        if self._install_busy != value:
            self._install_busy = value
            self.installBusyChanged.emit()

    installBusy = Property(bool, _get_install_busy, _set_install_busy,
                           notify=installBusyChanged)

    def _get_install_status(self):
        return self._install_status

    def _set_install_status(self, value):
        value = str(value or "")
        if self._install_status != value:
            self._install_status = value
            self.installStatusChanged.emit()

    installStatus = Property(str, _get_install_status, _set_install_status,
                             notify=installStatusChanged)

    def _get_install_progress(self):
        return self._install_progress

    def _set_install_progress(self, value):
        value = max(0.0, min(1.0, float(value)))
        if self._install_progress != value:
            self._install_progress = value
            self.installProgressChanged.emit()

    installProgress = Property(float, _get_install_progress,
                               _set_install_progress,
                               notify=installProgressChanged)

    def _get_install_error(self):
        return self._install_error

    def _set_install_error(self, value):
        value = str(value or "")
        if self._install_error != value:
            self._install_error = value
            self.installErrorChanged.emit()

    installError = Property(str, _get_install_error, _set_install_error,
                            notify=installErrorChanged)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------
    @Slot(str, str, str, str, str, str, str, int, int)
    def search(self, source, query, category, sort_by, env_filter,
               mc_version, loader, page=0, page_size=20):
        with self._lock:
            self._job_id += 1
            job_id = self._job_id

        self._set_loading(True)
        self._set_error("")
        self._set_page(page)

        def worker():
            try:
                version = self._app_data.activeVersionDict
                if source == "modrinth":
                    results, total, error = self._search_modrinth(
                        query, category, sort_by, env_filter,
                        mc_version, loader, page, page_size, version)
                elif source == "curseforge":
                    key = self._app_data.curseforgeApiKey
                    if not key:
                        self._set_loading(False)
                        self._set_needs_curseforge_key(True)
                        return
                    results, total, error = self._search_curseforge(
                        query, category, sort_by, mc_version, loader,
                        key, page, page_size, version)
                else:
                    results, total, error = [], 0, f"Unknown source: {source}"

                with self._lock:
                    if job_id != self._job_id:
                        return
                self._set_results(results)
                self._set_total_hits(total)
                self._set_error(error)
                self._set_loading(False)
            except Exception as e:
                self._set_error(f"Unexpected error: {e}")
                self._set_loading(False)

        threading.Thread(target=worker, daemon=True).start()

    def _search_modrinth(self, query, category, sort_by, env_filter,
                         mc_version, loader, page, page_size, version):
        facets = []

        if category:
            if not can_install_category(version, category):
                return [], 0, ""
            included_cats = [category]
        else:
            included_cats = [c for c in ALL_CATEGORIES
                             if can_install_category(version, c)]

        type_facets = []
        for cat in included_cats:
            mt = self.CATEGORY_MODRINTH.get(cat)
            if mt:
                type_facets.append(f"project_type:{mt}")
        if type_facets:
            facets.append(type_facets)

        if category in ("mods", "modpacks") \
           and loader and loader not in ("vanilla", "snapshot"):
            facets.append([f"categories:{loader}"])

        if mc_version:
            versions = [mc_version]
            parts = mc_version.split(".")
            if len(parts) >= 3:
                base = ".".join(parts[:2])
                if base != mc_version:
                    versions.append(base)
            facets.append([f"versions:{v}" for v in versions])

        if env_filter == "client":
            facets.append(["client_side:required"])
        elif env_filter == "server":
            facets.append(["server_side:required"])

        params = {
            "query": query or "",
            "index": sort_by or "relevance",
            "limit": page_size,
            "offset": page * page_size,
        }
        if facets:
            params["facets"] = json.dumps(facets)

        r = SESSION.get(self.MODRINTH_SEARCH, params=params, timeout=15,
                        headers={"Accept": "application/json"})
        if r.status_code != 200:
            return [], 0, f"HTTP {r.status_code}: {r.text[:200]}"
        data = r.json()
        hits = data.get("hits", [])
        results = []
        for h in hits:
            pt = h.get("project_type", "")
            cat = self.REVERSE_CATEGORY_MODRINTH.get(pt, "mods")
            results.append({
                "source": "modrinth",
                "category": cat,
                "slug": h.get("slug", ""),
                "id": h.get("project_id", ""),
                "name": h.get("title", ""),
                "author": h.get("author", ""),
                "description": h.get("description", ""),
                "iconUrl": h.get("icon_url") or "",
                "downloads": h.get("downloads", 0),
                "versions": h.get("versions", []),
            })
        return results, int(data.get("total_hits", 0)), ""

    def _search_curseforge(self, query, category, sort_by,
                           mc_version, loader, api_key, page, page_size,
                           version):
        if category and not can_install_category(version, category):
            return [], 0, ""

        params = {
            "gameId": 432,
            "index": page * page_size,
            "pageSize": page_size,
            "sortField": sort_by or "1",
            "sortOrder": "desc",
        }
        if category:
            params["classId"] = self.CATEGORY_CURSEFORGE.get(category, 6)
        if query:
            params["searchFilter"] = query
        if mc_version:
            params["gameVersion"] = mc_version
        if category in ("mods", "modpacks"):
            loader_type = self.LOADER_CURSEFORGE.get(loader)
            if loader_type:
                params["modLoaderType"] = loader_type

        r = SESSION.get(self.CURSEFORGE_SEARCH, params=params, timeout=15,
                        headers={"x-api-key": api_key,
                                 "Accept": "application/json"})
        if r.status_code == 403:
            self._set_needs_curseforge_key(True)
            return [], 0, "Invalid CurseForge API key"
        if r.status_code != 200:
            return [], 0, f"HTTP {r.status_code}: {r.text[:200]}"
        data = r.json()
        hits = data.get("data", [])
        pagination = data.get("pagination") or {}
        total = int(pagination.get("totalCount", 0))

        if not category:
            allowed = set(c for c in ALL_CATEGORIES
                          if can_install_category(version, c))
            filtered = []
            for h in hits:
                cid = h.get("classId", 0)
                cat = self.REVERSE_CATEGORY_CURSEFORGE.get(cid, "mods")
                if cat in allowed:
                    filtered.append((h, cat))
            if hits:
                total = int(total * len(filtered) / len(hits))
            hits = filtered
        else:
            hits = [(h, category) for h in hits]

        results = []
        for h, cat in hits:
            authors = h.get("authors") or []
            logo = h.get("logo") or {}
            results.append({
                "source": "curseforge",
                "category": cat,
                "slug": h.get("slug", ""),
                "id": h.get("id", 0),
                "name": h.get("name", ""),
                "author": authors[0].get("name", "") if authors else "",
                "description": h.get("summary", ""),
                "iconUrl": logo.get("thumbnailUrl", "") if logo else "",
                "downloads": h.get("downloadCount", 0),
            })
        return results, total, ""

    # ------------------------------------------------------------------
    # Key management
    # ------------------------------------------------------------------
    @Slot(str)
    def setCurseforgeKey(self, key):
        key = (key or "").strip()
        if not key:
            return
        self._app_data.curseforgeApiKey = key
        self._set_needs_curseforge_key(False)

    @Slot(str)
    def clearCurseforgeKey(self):
        self._app_data.curseforgeApiKey = ""

    # ------------------------------------------------------------------
    # Installation
    # ------------------------------------------------------------------
    @Slot(str, result="bool")
    def canInstall(self, category):
        v = self._app_data.activeVersionDict
        return can_install_category(v, category)

    @Slot("QVariantMap", result="bool")
    def installModpack(self, mod):
        """Install a Modrinth modpack into a new isolated version."""
        return self._start_modpack_install(mod)

    @staticmethod
    def _unique_version_name(base_name, existing_names):
        base = safe_dir_name(base_name)
        existing = {str(n).casefold() for n in existing_names}
        name = base
        counter = 2
        while name.casefold() in existing:
            name = f"{base} ({counter})"
            counter += 1
        return name

    def _start_modpack_install(self, mod):
        if self._install_busy:
            return False
        if not isinstance(mod, dict):
            return False
        source = str(mod.get("source", "modrinth") or "modrinth")
        if source != "modrinth":
            self._set_install_error(
                "Seuls les modpacks Modrinth (.mrpack) sont pris en charge.")
            return False
        project_id = str(mod.get("id", "") or "").strip()
        if not project_id:
            self._set_install_error("Identifiant de modpack manquant.")
            return False
        self._set_error("")
        self._set_install_error("")
        self._set_install_progress(0.0)
        self._set_install_status("Préparation du modpack…")
        self._set_install_busy(True)
        threading.Thread(target=self._modpack_worker,
                         args=(dict(mod),), daemon=True).start()
        return True

    def _modpack_worker(self, mod):
        try:
            project_id = str(mod.get("id", ""))
            project = modpack.get_project_data(project_id)
            if isinstance(project, dict) and "error" not in project:
                title = project.get("title") or mod.get("name") or project_id
            else:
                title = mod.get("name") or mod.get("slug") or project_id
            name = self._unique_version_name(
                title, [v.get("name", "") for v in self._app_data.versions])
            versions = modpack.get_available_project_versions(project_id)
            if not versions:
                self._modpackFailed.emit(
                    "Aucune version de ce modpack n'est disponible.")
                return
            approx_mc, approx_loader, _ = modpack.resolve_modpack(versions[0])
            instance = os.path.join(MC_ROOT, "versions", safe_dir_name(name))

            def progress(message, fraction=None):
                if message:
                    self._modpackStatus.emit(str(message))
                if fraction is not None:
                    self._modpackProgress.emit(float(fraction))

            result = modpack.install_modpack(
                project_id, instance, progress=progress)
            if result.get("error"):
                self._modpackFailed.emit(str(result["error"]))
                return
            mc_version = result.get("mc_version") or approx_mc or "latest"
            loader = result.get("loader") or approx_loader or "vanilla"
            version = {
                "name": name,
                "version": str(mc_version),
                "modloader": str(loader),
                "loaderVersion": str(result.get("loader_version") or ""),
                "isolated": True,
                "enable_demo": False,
                "enable_multiplayer": True,
                "enable_chat": True,
                "enable_quick_play": False,
                "quick_play": {},
            }
            self._modpackReady.emit(version)
        except Exception as e:  # noqa: BLE001 - surfaced to the UI
            self._modpackFailed.emit(f"Installation du modpack impossible : {e}")

    def _on_modpack_ready(self, version):
        self._app_data.addVersion(version)
        self._app_data.selectVersionByName(version.get("name", ""))
        self._set_install_progress(1.0)
        self._set_install_error("")
        self._set_install_status(
            f"Modpack installé : {version.get('name', '')}")
        self._set_install_busy(False)
        self.installedChanged.emit()
        self.modpackInstalled.emit(str(version.get("name", "")))

    def _on_modpack_failed(self, message):
        self._set_install_status("")
        self._set_install_error(str(message))
        self._set_install_busy(False)

    @Slot("QVariantMap", result="bool")
    def installMod(self, mod):
        category = str(mod.get("category", "mods") or "mods")
        if category == "modpacks":
            return self._start_modpack_install(mod)
        v = self._app_data.activeVersionDict
        if not v:
            self._set_error("No active version")
            return False
        if not can_install_category(v, category):
            if category in ("mods", "modpacks"):
                self._set_error(
                    "Cannot install mods on this version. "
                    "Select a Fabric, Quilt, Forge or NeoForge version.")
            else:
                self._set_error(f"Cannot install '{category}' on this version")
            return False
        source = mod.get("source", "")
        project_id = mod.get("id", "")
        slug = mod.get("slug", project_id)
        name = mod.get("name", slug)
        try:
            if source == "modrinth":
                return self._install_modrinth(
                    v, project_id, slug, name, category)
            elif source == "curseforge":
                return self._install_curseforge(
                    v, project_id, slug, name, category)
        except Exception as e:
            self._set_error(f"Install failed: {e}")
            return False
        return False

    def _install_modrinth(self, v, project_id, slug, name, category):
        mc = v.get("version", "")
        loader = v.get("modloader", "")
        params = {}
        if loader and loader not in ("vanilla", "snapshot"):
            params["loaders"] = json.dumps([loader])
        if mc:
            versions = [mc]
            parts = mc.split(".")
            if len(parts) >= 3:
                base = ".".join(parts[:2])
                if base != mc:
                    versions.append(base)
            params["game_versions"] = json.dumps(versions)
        r = SESSION.get(
            f"https://api.modrinth.com/v2/project/{project_id}/version",
            params=params, timeout=15)
        r.raise_for_status()
        versions = r.json()
        if not versions:
            self._set_error("No compatible version found")
            return False
        ver = versions[0]
        files = ver.get("files", [])
        if not files:
            self._set_error("No downloadable file")
            return False
        primary = next((f for f in files if f.get("primary")), files[0])
        url = primary["url"]
        filename = primary["filename"]

        r = SESSION.get(url, timeout=60)
        r.raise_for_status()
        d = mods_dir_for_category(v, category)
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, filename)
        with open(dest, "wb") as f:
            f.write(r.content)

        add_meta_entry(v, filename, {
            "key": f"{category}/modrinth:{slug}",
            "source": "modrinth",
            "category": category,
            "slug": slug,
            "name": name,
        }, category)
        self.installedChanged.emit()
        return True

    def _install_curseforge(self, v, mod_id, slug, name, category):
        key = self._app_data.curseforgeApiKey
        if not key:
            self._set_needs_curseforge_key(True)
            self._set_error("CurseForge API key required")
            return False
        mc = v.get("version", "")
        params = {"gameVersion": mc, "pageSize": 10}
        if category in ("mods", "modpacks"):
            loader_type = self.LOADER_CURSEFORGE.get(v.get("modloader", ""))
            if loader_type:
                params["modLoaderType"] = loader_type
        r = SESSION.get(
            f"https://api.curseforge.com/v1/mods/{mod_id}/files",
            params=params, timeout=15,
            headers={"x-api-key": key, "Accept": "application/json"})
        r.raise_for_status()
        files = (r.json().get("data") or [])
        if not files:
            self._set_error("No compatible file")
            return False
        f = files[0]
        file_id = f["id"]
        filename = f["fileName"]
        r = SESSION.get(
            f"https://api.curseforge.com/v1/mods/{mod_id}/files/{file_id}/download-url",
            timeout=15,
            headers={"x-api-key": key, "Accept": "application/json"})
        r.raise_for_status()
        url = r.json().get("data")
        if not url:
            self._set_error("No download URL")
            return False
        r = SESSION.get(url, timeout=60)
        r.raise_for_status()
        d = mods_dir_for_category(v, category)
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, filename)
        with open(dest, "wb") as f_out:
            f_out.write(r.content)

        add_meta_entry(v, filename, {
            "key": f"{category}/curseforge:{slug}",
            "source": "curseforge",
            "category": category,
            "slug": slug,
            "name": name,
        }, category)
        self.installedChanged.emit()
        return True

    # ------------------------------------------------------------------
    # Removal / toggle
    # ------------------------------------------------------------------
    @Slot(str)
    def removeInstalled(self, file):
        v = self._app_data.activeVersionDict
        if not v:
            return
        file = str(file or "").strip()
        if not file:
            return
        removed = False
        for category in ALL_CATEGORIES:
            if not can_install_category(v, category):
                continue
            d = mods_dir_for_category(v, category)
            if not d or not os.path.isdir(d):
                continue
            for name in (file, file + ".disabled"):
                p = os.path.join(d, name)
                if os.path.exists(p):
                    try:
                        os.remove(p)
                        removed = True
                    except OSError as e:
                        print(f"[modding] remove failed: {e}")
            if removed:
                remove_meta_entry(v, file, category)
        if removed:
            self.installedChanged.emit()

    @Slot(str)
    def toggleInstalled(self, file):
        v = self._app_data.activeVersionDict
        if not v:
            return
        file = str(file or "").strip()
        if not file:
            return
        changed = False
        for category in ALL_CATEGORIES:
            if not can_install_category(v, category):
                continue
            d = mods_dir_for_category(v, category)
            if not d or not os.path.isdir(d):
                continue
            enabled_path = os.path.join(d, file)
            disabled_path = os.path.join(d, file + ".disabled")
            has_enabled = os.path.exists(enabled_path)
            has_disabled = os.path.exists(disabled_path)
            if has_enabled and not has_disabled:
                try:
                    os.rename(enabled_path, disabled_path)
                    changed = True
                except OSError:
                    pass
            elif has_disabled and not has_enabled:
                try:
                    os.rename(disabled_path, enabled_path)
                    changed = True
                except OSError:
                    pass
            elif has_enabled and has_disabled:
                try:
                    os.remove(disabled_path)
                    changed = True
                except OSError:
                    pass
        if changed:
            self.installedChanged.emit()