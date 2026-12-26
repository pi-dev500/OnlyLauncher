import os
import datetime
import requests

NEWS_URL = (
    "https://net-secondary.web.minecraft-services.net/api/v1.0/en-us/"
    "search?pageSize=24&sortType=Recent&category=News&newsOnly=true"
)
VERSION_MANIFEST_URL = (
    "https://launchermeta.mojang.com/mc/game/version_manifest.json"
)

HOME = os.path.expanduser("~")

# Same .minecraft directory as the legacy Tk launcher (and portablemc).
if os.name == "nt":
    MC_DIR = os.path.expanduser(os.path.join("~", "AppData", "Roaming", ".minecraft"))
else:
    MC_DIR = os.path.expanduser("~/.minecraft")
os.makedirs(MC_DIR, exist_ok=True)

LAUNCHER_DATA = os.path.join(HOME, ".onlylauncher")
os.makedirs(LAUNCHER_DATA, exist_ok=True)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project dir (for QML)
EXTERNAL = os.path.join(LAUNCHER_DATA, "external")
NEWS_FILE = os.path.join(EXTERNAL, "officialnews.json")
IMAGES_FILE = os.path.join(EXTERNAL, "images.json")
INFO_FILE = os.path.join(LAUNCHER_DATA, "requestsInfo.json")
# Legacy location used by the intermediate QML-only builds; only read for migration.
APPDATA_FILE = os.path.join(LAUNCHER_DATA, "appdata.json")
# Configuration file shared with the legacy Tk launcher (same path and schema).
CONFIG_FILE = os.path.join(MC_DIR, "mcLaunch_profiles.json")
VANILLA_VERSION_FILE = os.path.join(EXTERNAL, "vanillaversiondata.json")
LOADERS_FILE = os.path.join(EXTERNAL, "loaders.json")

CACHE = datetime.timedelta(hours=1)
VERSION_CACHE = datetime.timedelta(hours=6)
LOADERS_CACHE = datetime.timedelta(hours=24)
IMAGE_COUNT = 24
MAX_WORKERS = 8

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "OnlyLauncher/1.0"})

LOADER_URLS = {
    "fabric": "https://meta.fabricmc.net/v2/versions/loader",
    "quilt": "https://meta.quiltmc.org/v3/versions/loader",
    "legacyfabric": "https://meta.legacyfabric.net/v2/versions/loader",
    "neoforge": (
        "https://maven.neoforged.net/api/maven/versions/releases/"
        "net/neoforged/neoforge"
    ),
    "forge": (
        "https://files.minecraftforge.net/net/minecraftforge/"
        "forge/promotions_slim.json"
    ),
}