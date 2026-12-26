import os
import re
import json

from .config import MC_DIR

MC_ROOT = MC_DIR

MOD_LOADERS = ("fabric", "quilt", "legacyfabric", "forge", "neoforge")
MOD_CATEGORIES = ("mods", "modpacks")
RESOURCE_CATEGORIES = ("textures", "shaders", "datapacks")
ALL_CATEGORIES = MOD_CATEGORIES + RESOURCE_CATEGORIES

# Dossier Minecraft par catégorie (dans le .minecraft de l'instance)
CATEGORY_DIR = {
    "mods":      "mods",
    "modpacks":  "mods",
    "textures":  "resourcepacks",
    "shaders":   "shaderpacks",
    "datapacks": "datapacks",
}

# Extensions acceptées par catégorie
CATEGORY_EXTS = {
    "mods":      (".jar",),
    "modpacks":  (".zip", ".mrpack"),
    "textures":  (".zip",),
    "shaders":   (".zip",),
    "datapacks": (".zip",),
}


def is_mod_capable(version):
    if not isinstance(version, dict):
        return False
    return str(version.get("modloader", "")).lower() in MOD_LOADERS


def safe_dir_name(name):
    cleaned = re.sub(r"[^\w .+\-]", "", str(name or "")).strip().strip(".")
    return cleaned[:48] or "version"


def instance_dir(version):
    if not isinstance(version, dict):
        return MC_ROOT
    if version.get("isolated"):
        return os.path.join(MC_ROOT, "versions", safe_dir_name(version.get("name")))
    return MC_ROOT


def can_install_category(version, category):
    if not isinstance(version, dict):
        return False
    if category in ("mods", "modpacks"):
        return is_mod_capable(version) and bool(version.get("isolated", False))
    if category in ("textures", "shaders", "datapacks"):
        return True
    return False


def mods_dir_for_category(version, category):
    if not isinstance(version, dict):
        return None
    if not can_install_category(version, category):
        return None
    sub = CATEGORY_DIR.get(category)
    if not sub:
        return None
    return os.path.join(instance_dir(version), sub)


def mods_dir(version):
    return mods_dir_for_category(version, "mods")


def _meta_path(version, category="mods"):
    d = mods_dir_for_category(version, category)
    if not d:
        return None
    return os.path.join(d, ".mods_meta.json")


def read_meta(version, category="mods"):
    p = _meta_path(version, category)
    if not p:
        return {"files": {}}
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("files"), dict):
            return data
    except (OSError, ValueError):
        pass
    return {"files": {}}


def write_meta(version, meta, category="mods"):
    p = _meta_path(version, category)
    if not p:
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def add_meta_entry(version, filename, info, category="mods"):
    meta = read_meta(version, category)
    meta.setdefault("files", {})[filename] = info
    write_meta(version, meta, category)


def remove_meta_entry(version, filename, category="mods"):
    meta = read_meta(version, category)
    meta.get("files", {}).pop(filename, None)
    write_meta(version, meta, category)


def list_installed(version):
    if not isinstance(version, dict):
        return []
    entries = []
    for category in ALL_CATEGORIES:
        if not can_install_category(version, category):
            continue
        d = mods_dir_for_category(version, category)
        if not d or not os.path.isdir(d):
            continue
        meta = read_meta(version, category).get("files", {})
        exts = CATEGORY_EXTS.get(category, (".jar", ".zip"))
        for fn in sorted(os.listdir(d)):
            if fn.startswith("."):
                continue
            enabled = True
            base = fn
            if fn.endswith(".disabled"):
                enabled = False
                base = fn[:-9]
            elif not any(base.endswith(ext) for ext in exts):
                continue
            info = meta.get(base)
            if info:
                entry = dict(info)
                entry["file"] = base
                entry["category"] = category
                entry["enabled"] = enabled
                entries.append(entry)
            else:
                entries.append({
                    "file": base,
                    "name": base,
                    "category": category,
                    "unknown": True,
                    "enabled": enabled,
                })
    return entries


def find_installed(version, filename):
    """Retourne (category, full_path) pour un filename donné, ou (None, None)."""
    for category in ALL_CATEGORIES:
        d = mods_dir_for_category(version, category)
        if not d or not os.path.isdir(d):
            continue
        for name in (filename, filename + ".disabled"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                return category, p
    return None, None