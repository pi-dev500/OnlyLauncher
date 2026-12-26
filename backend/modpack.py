"""Modrinth ``.mrpack`` modpack installer (used by ModdingStore).

The legacy Tk launcher installed modpacks into a new isolated profile. The QML
launcher creates a new isolated *version* for the same purpose; this module is
UI-agnostic and testable: :func:`install_mrpack_archive` extracts a local
archive and accepts an injectable downloader.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
import zipfile

import requests

MODRINTH_API = "https://api.modrinth.com/v2"
USER_AGENT = "pi-dev500/OnlyLauncher (https://github.com/pi-dev500/OnlyLauncher)"
DEFAULT_TIMEOUT = 20

MODPACK_LOADERS = {
    "fabric-loader": "fabric",
    "quilt-loader": "quilt",
    "forge": "forge",
    "neoforge": "neoforge",
}


class ModpackError(RuntimeError):
    pass


def _report(progress, message, fraction=None):
    if progress is None:
        return
    try:
        progress(message, fraction)
    except Exception:  # noqa: BLE001
        pass


def _request(endpoint, params=None, timeout=DEFAULT_TIMEOUT):
    url = endpoint if endpoint.startswith("http") else f"{MODRINTH_API}{endpoint}"
    try:
        response = requests.get(url, params=params or {},
                                headers={"User-Agent": USER_AGENT},
                                timeout=timeout)
    except requests.RequestException as e:
        return {"error": f"Réseau indisponible: {e}"}
    if response.status_code != 200:
        return {"error": f"Erreur HTTP {response.status_code}"}
    try:
        return response.json()
    except ValueError as e:
        return {"error": f"Réponse invalide: {e}"}


def get_project_data(project_id):
    return _request(f"/project/{project_id}")


def get_available_project_versions(project_id, mc_versions=(), loaders=(),
                                   featured=False):
    params = {}
    if mc_versions:
        params["game_versions"] = json.dumps(list(mc_versions))
    if loaders:
        params["loaders"] = json.dumps(list(loaders))
    if featured:
        params["featured"] = "true"
    result = _request(f"/project/{project_id}/version", params)
    return result if isinstance(result, list) else []


def get_version_from_id(version_id):
    return _request(f"/version/{version_id}")


def pick_primary_file(version_data):
    files = (version_data or {}).get("files") or []
    if not files:
        return None
    for file in files:
        if file.get("primary"):
            return file
    return files[0]


def resolve_modpack(version_data):
    """Return ``(mc_version, loader, loader_version)`` announced by a version."""
    loaders = [str(l).lower() for l in (version_data or {}).get("loaders", [])]
    game_versions = (version_data or {}).get("game_versions", []) or []
    mc_version = str(game_versions[0]) if game_versions else None
    loader = None
    for candidate in ("fabric", "quilt", "neoforge", "forge"):
        if candidate in loaders:
            loader = candidate
            break
    return mc_version, loader, None


def parse_mrpack_index(index):
    dependencies = (index or {}).get("dependencies", {}) or {}
    loader = None
    loader_version = None
    for dep_id, loader_name in MODPACK_LOADERS.items():
        if dep_id in dependencies:
            loader = loader_name
            loader_version = dependencies[dep_id]
            break
    return {
        "name": index.get("name", ""),
        "version_id": index.get("versionId", ""),
        "summary": index.get("summary", ""),
        "mc_version": dependencies.get("minecraft"),
        "loader": loader,
        "loader_version": loader_version,
        "files": index.get("files", []) or [],
    }


def _safe_relative_path(relative_path):
    """Guard against zip-slip: reject absolute paths and any '..' component."""
    path = str(relative_path).replace("\\", "/").strip()
    if not path or path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        return None
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if any(p == ".." for p in parts):
        return None
    return os.path.join(*parts)


def download_file(url, destination, progress=None, label="",
                  expected_size=0, expected_sha1="", timeout=60):
    destination = str(destination)
    os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)
    tmp_path = destination + ".part"
    try:
        with requests.get(url, stream=True, timeout=timeout,
                          headers={"User-Agent": USER_AGENT}) as response:
            response.raise_for_status()
            total = int(response.headers.get("Content-Length")
                        or expected_size or 0)
            done = 0
            digest = hashlib.sha1()
            with open(tmp_path, "wb") as out:
                for chunk in response.iter_content(chunk_size=128 * 1024):
                    if not chunk:
                        continue
                    out.write(chunk)
                    digest.update(chunk)
                    done += len(chunk)
                    fraction = (done / total) if total else None
                    _report(progress,
                            f"Téléchargement de {label or os.path.basename(destination)}…",
                            fraction)
        if expected_sha1 and digest.hexdigest().lower() != expected_sha1.lower():
            os.remove(tmp_path)
            _report(progress, f"Fichier corrompu (SHA-1 invalide): {label}", None)
            return False
        os.replace(tmp_path, destination)
        return True
    except (requests.RequestException, OSError) as e:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        _report(progress,
                f"Échec du téléchargement de {label or destination}: {e}", None)
        return False


def install_mrpack_archive(archive_path, instance_dir, selected_paths=None,
                           downloader=None, progress=None):
    """Install a local ``.mrpack`` archive into ``instance_dir``.

    ``downloader(url, destination, label, size, sha1) -> bool`` can be injected
    for tests; by default files are fetched with :func:`download_file`.
    Returns ``{name, mc_version, loader, loader_version, installed, skipped,
    error}``.
    """
    outcome = {
        "name": "", "mc_version": None, "loader": None, "loader_version": None,
        "installed": [], "skipped": [], "error": None,
    }
    inst_dir = str(instance_dir)
    os.makedirs(inst_dir, exist_ok=True)
    if downloader is None:
        def downloader(url, destination, label, size, sha1):
            return download_file(url, destination, progress=progress,
                                 label=label, expected_size=size,
                                 expected_sha1=sha1)
    try:
        with zipfile.ZipFile(archive_path) as archive:
            try:
                index = json.loads(
                    archive.read("modrinth.index.json").decode("utf-8"))
            except (KeyError, ValueError) as e:
                outcome["error"] = f"Manifeste illisible: {e}"
                return outcome
            manifest = parse_mrpack_index(index)
            outcome["name"] = manifest["name"]
            outcome["mc_version"] = manifest["mc_version"]
            outcome["loader"] = manifest["loader"]
            outcome["loader_version"] = manifest["loader_version"]

            # ---- overrides / client-overrides -------------------------
            for folder in ("overrides", "client-overrides"):
                for member in archive.namelist():
                    if not member.startswith(folder + "/") or member.endswith("/"):
                        continue
                    relative = _safe_relative_path(member[len(folder) + 1:])
                    if relative is None:
                        continue
                    destination = os.path.join(inst_dir, relative)
                    os.makedirs(os.path.dirname(destination), exist_ok=True)
                    with archive.open(member) as source, open(destination, "wb") as target:
                        shutil.copyfileobj(source, target)
                    outcome["installed"].append(relative)

            # ---- files listed in the manifest -------------------------
            candidates = []
            for entry in manifest["files"]:
                env = entry.get("env") or {}
                if env.get("client") == "unsupported":
                    continue
                relative = _safe_relative_path(entry.get("path", ""))
                if relative is None:
                    _report(progress,
                            f"Chemin ignoré (non sûr): {entry.get('path')!r}", None)
                    continue
                if selected_paths is not None and relative not in selected_paths:
                    outcome["skipped"].append(relative)
                    continue
                downloads = entry.get("downloads") or []
                if not downloads:
                    outcome["skipped"].append(relative)
                    continue
                candidates.append((relative, downloads[0],
                                   entry.get("hashes") or {},
                                   entry.get("fileSize", 0)))

        total = max(1, len(candidates))
        for index_, (relative, url, hashes, size) in enumerate(candidates):
            destination = os.path.join(inst_dir, relative)
            base_fraction = 0.2 + 0.75 * (index_ / total)
            _report(progress,
                    f"Installation de {relative} ({index_ + 1}/{total})…",
                    base_fraction)
            label = os.path.basename(relative)
            if downloader(url, destination, label, size, hashes.get("sha1", "")):
                outcome["installed"].append(relative)
            else:
                outcome["skipped"].append(relative)
        _report(progress,
                f"Modpack installé ({len(outcome['installed'])} fichier(s)).",
                1.0)
        return outcome
    except (OSError, zipfile.BadZipFile) as e:
        outcome["error"] = f"Archive illisible: {e}"
        _report(progress, outcome["error"], None)
        return outcome


def install_modpack(project_id, instance_dir, mc_version="", loader="",
                    progress=None, selected_paths=None, version_id=None):
    """Download and install a Modrinth modpack into ``instance_dir``."""
    outcome = {
        "name": "", "mc_version": mc_version, "loader": loader,
        "loader_version": None, "installed": [], "skipped": [], "error": None,
    }
    _report(progress, "Recherche de la dernière version du modpack…", 0.02)
    versions = get_available_project_versions(
        project_id, [mc_version] if mc_version else [],
        [loader] if loader else [])
    if not versions:
        versions = get_available_project_versions(project_id)
    if not versions:
        outcome["error"] = "Aucune version de ce modpack n'est disponible."
        _report(progress, outcome["error"], None)
        return outcome
    version_data = None
    if version_id:
        version_data = get_version_from_id(version_id)
        if not isinstance(version_data, dict) or "error" in version_data:
            version_data = None
    if version_data is None:
        version_data = versions[0]
    pack_file = pick_primary_file(version_data)
    if not pack_file or not str(pack_file.get("filename", "")).lower().endswith(".mrpack"):
        outcome["error"] = "Cette version ne fournit pas de fichier .mrpack."
        _report(progress, outcome["error"], None)
        return outcome

    tmp_dir = tempfile.mkdtemp(prefix="onlylauncher-mrpack-")
    archive_path = os.path.join(tmp_dir, pack_file["filename"])
    try:
        _report(progress, f"Téléchargement du modpack {pack_file['filename']}…", 0.05)
        hashes = pack_file.get("hashes") or {}
        if not download_file(pack_file["url"], archive_path, progress=progress,
                             label=pack_file["filename"],
                             expected_size=pack_file.get("size", 0),
                             expected_sha1=hashes.get("sha1", "")):
            outcome["error"] = "Échec du téléchargement du modpack."
            return outcome
        result = install_mrpack_archive(archive_path, instance_dir,
                                        selected_paths=selected_paths,
                                        progress=progress)
        result["name"] = result.get("name") or project_id
        result["mc_version"] = mc_version or result.get("mc_version")
        result["loader"] = loader or result.get("loader")
        return result
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
