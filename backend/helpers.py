import os
import json
import datetime
import re

from .config import (
    EXTERNAL, NEWS_FILE, IMAGES_FILE, INFO_FILE,
    VANILLA_VERSION_FILE, LOADERS_FILE,
    CACHE, VERSION_CACHE, LOADERS_CACHE, IMAGE_COUNT,
)

IMAGE_PATTERN = re.compile(r"^officialnewsimage(\d+)\.jpg$")


def get_image_url(item):
    for key in ("image", "imageURL", "imageUrl", "image_url", "thumbnail"):
        if item.get(key):
            return item[key]
    return None


def load_manifest():
    try:
        with open(IMAGES_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_manifest(m):
    os.makedirs(EXTERNAL, exist_ok=True)
    with open(IMAGES_FILE, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)


def load_news_cache():
    try:
        with open(NEWS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_news_cache(data):
    os.makedirs(EXTERNAL, exist_ok=True)
    with open(NEWS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cache_is_fresh():
    try:
        with open(INFO_FILE, encoding="utf-8") as f:
            last = datetime.datetime.fromisoformat(
                json.load(f)["lastOfficialNewsRequest"])
        if last.tzinfo is None:
            last = last.replace(tzinfo=datetime.timezone.utc)
        return datetime.datetime.now(datetime.timezone.utc) - last < CACHE
    except Exception:
        return False


def mark_cache_fresh():
    with open(INFO_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "lastOfficialNewsRequest":
                datetime.datetime.now(datetime.timezone.utc).isoformat()
        }, f)


def load_version_manifest():
    try:
        with open(VANILLA_VERSION_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_version_manifest(data):
    os.makedirs(EXTERNAL, exist_ok=True)
    with open(VANILLA_VERSION_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def version_manifest_fresh():
    try:
        mtime = os.path.getmtime(VANILLA_VERSION_FILE)
        age = datetime.datetime.now() - datetime.datetime.fromtimestamp(mtime)
        return age < VERSION_CACHE
    except OSError:
        return False


def loaders_file_fresh():
    try:
        mtime = os.path.getmtime(LOADERS_FILE)
        age = datetime.datetime.now() - datetime.datetime.fromtimestamp(mtime)
        return age < LOADERS_CACHE
    except OSError:
        return False


def apply_local_images(data):
    if not data:
        return data
    results = data.get("result", {}).get("results", [])
    manifest = load_manifest()
    for i, item in enumerate(results[:IMAGE_COUNT], start=1):
        fn = f"officialnewsimage{i}.jpg"
        item["image"] = os.path.join(EXTERNAL, fn) if fn in manifest else ""
    return data