import os
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from .config import (
    SESSION, NEWS_URL, VERSION_MANIFEST_URL,
    EXTERNAL, IMAGE_COUNT, MAX_WORKERS,
)
from .helpers import (
    get_image_url, load_manifest, save_manifest,
    save_news_cache, mark_cache_fresh,
    IMAGE_PATTERN,
)


def download_image(url, path):
    try:
        r = SESSION.get(url, timeout=15)
        r.raise_for_status()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(r.content)
        return True
    except (requests.RequestException, OSError):
        return False


def fetch_json():
    try:
        r = SESSION.get(NEWS_URL, timeout=10,
                        headers={"Accept": "application/json"})
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def fetch_version_manifest():
    try:
        r = SESSION.get(VERSION_MANIFEST_URL, timeout=10,
                        headers={"Accept": "application/json"})
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def fetch_loader_data(url):
    try:
        r = SESSION.get(url, timeout=15,
                        headers={"Accept": "application/json"})
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def sync_images(results):
    results = results[:IMAGE_COUNT]
    os.makedirs(EXTERNAL, exist_ok=True)

    for fn in os.listdir(EXTERNAL):
        if fn.startswith(".tmp_"):
            try:
                os.remove(os.path.join(EXTERNAL, fn))
            except OSError:
                pass

    manifest = load_manifest()
    url_to_file = {url: fn for fn, url in manifest.items()}

    desired = [
        (f"officialnewsimage{i}.jpg", get_image_url(item))
        for i, item in enumerate(results, start=1)
    ]

    renames = {}
    downloads = []
    seen = set()
    for new_fn, url in desired:
        if not url or url in seen:
            continue
        seen.add(url)
        old_fn = url_to_file.get(url)
        if old_fn and os.path.exists(os.path.join(EXTERNAL, old_fn)):
            if old_fn != new_fn:
                renames[old_fn] = new_fn
        else:
            downloads.append((new_fn, url))

    temp_map = {}
    for old_fn, new_fn in renames.items():
        old_path = os.path.join(EXTERNAL, old_fn)
        if not os.path.exists(old_path):
            continue
        tmp = os.path.join(EXTERNAL, f".tmp_{old_fn}")
        try:
            os.replace(old_path, tmp)
            temp_map[new_fn] = tmp
        except OSError:
            pass

    for new_fn, tmp in temp_map.items():
        try:
            os.replace(tmp, os.path.join(EXTERNAL, new_fn))
        except OSError:
            pass

    if downloads:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            futures = {
                ex.submit(download_image, url, os.path.join(EXTERNAL, fn)): fn
                for fn, url in downloads
                if not os.path.exists(os.path.join(EXTERNAL, fn))
            }
            for fut in as_completed(futures):
                try:
                    fut.result()
                except Exception:
                    pass

    new_manifest = {}
    for new_fn, url in desired:
        if url and os.path.exists(os.path.join(EXTERNAL, new_fn)):
            new_manifest[new_fn] = url

    keep = set(new_manifest)
    for fn in os.listdir(EXTERNAL):
        if IMAGE_PATTERN.match(fn) and fn not in keep:
            try:
                os.remove(os.path.join(EXTERNAL, fn))
            except OSError:
                pass

    save_manifest(new_manifest)

    for i, item in enumerate(results, start=1):
        fn = f"officialnewsimage{i}.jpg"
        item["image"] = os.path.join(EXTERNAL, fn) if fn in new_manifest else ""

    return new_manifest


def full_fetch():
    data = fetch_json()
    if data is None:
        return None
    save_news_cache(data)
    mark_cache_fresh()
    results = data.get("result", {}).get("results", [])
    sync_images(results)
    return data