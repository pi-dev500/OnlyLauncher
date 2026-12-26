import os
import json
import datetime
import re

from .config import EXTERNAL, LOADERS_FILE, LOADER_URLS
from .helpers import load_version_manifest
from .network import fetch_loader_data


def _normalize_fabric_like(data):
    if isinstance(data, list):
        return [str(v.get("version", "")) for v in data
                if isinstance(v, dict) and v.get("version")]
    return []


def _normalize_neoforge(data):
    if isinstance(data, dict):
        return list(data.get("versions", []))
    return []


def _normalize_forge(data):
    if not isinstance(data, dict):
        return {}
    promos = data.get("promos", {})
    by_mc = {}
    for key, val in promos.items():
        if key.endswith("-recommended") or key.endswith("-latest"):
            mc = key.rsplit("-", 1)[0]
            by_mc.setdefault(mc, set()).add(val)
    return {mc: sorted(list(vs), reverse=True)
            for mc, vs in sorted(by_mc.items(), reverse=True)}


def _normalize_vanilla():
    manifest = load_version_manifest()
    if not manifest:
        return None
    latest = manifest.get("latest", {})
    versions = manifest.get("versions", [])
    releases = [v["id"] for v in versions if v.get("type") == "release"]
    snapshots = [v["id"] for v in versions if v.get("type") != "release"]
    return {
        "latestRelease": latest.get("release", ""),
        "latestSnapshot": latest.get("snapshot", ""),
        "releases": releases,
        "snapshots": snapshots,
    }


def build_loaders_manifest():
    result = {
        "generatedAt": datetime.datetime.now(
            datetime.timezone.utc).isoformat(),
    }

    vanilla = _normalize_vanilla()
    if vanilla:
        result["vanilla"] = vanilla

    for name, url in LOADER_URLS.items():
        data = fetch_loader_data(url)
        if data is None:
            result[name] = {} if name == "forge" else []
            continue
        if name in ("fabric", "quilt", "legacyfabric"):
            result[name] = _normalize_fabric_like(data)
        elif name == "neoforge":
            result[name] = _normalize_neoforge(data)
        elif name == "forge":
            result[name] = _normalize_forge(data)

    os.makedirs(EXTERNAL, exist_ok=True)
    with open(LOADERS_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result