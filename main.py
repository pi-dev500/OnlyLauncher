import sys
import os

from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine

from backend import (
    BASE, NewsStore, VersionStore, AppDataStore, ModdingStore, GameStore,
    AuthStore,
)
from backend.helpers import (
    cache_is_fresh, load_news_cache, apply_local_images,
)


def main():
    app = QGuiApplication(sys.argv)
    app.setDesktopFileName("onlylauncher")
    app.setApplicationName("onlylauncher")

    icon = os.path.join(BASE, "assets/logo.png")
    if os.path.exists(icon):
        app.setWindowIcon(QIcon(icon))

    store = NewsStore()
    app_data = AppDataStore()
    version_store = VersionStore(app_data)
    modding = ModdingStore(app_data)
    game = GameStore(app_data)
    ms_auth = AuthStore(app_data)

    cached = load_news_cache()
    if cached:
        store.news = apply_local_images(cached)

    if not cache_is_fresh():
        store.forceRefresh()

    version_store.ensureFresh()
    version_store.ensureLoadersFresh()

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("official_news", store)
    engine.rootContext().setContextProperty("appData", app_data)
    engine.rootContext().setContextProperty("versionStore", version_store)
    engine.rootContext().setContextProperty("modding", modding)
    engine.rootContext().setContextProperty("game", game)
    engine.rootContext().setContextProperty("msAuth", ms_auth)
    
    engine.addImportPath(BASE)
    engine.load(os.path.join(BASE, "Main.qml"))

    if not engine.rootObjects():
        return -1

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())