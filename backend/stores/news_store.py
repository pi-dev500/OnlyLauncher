import os
from PySide6.QtCore import Signal, Property, Slot

from .refreshable import RefreshableStore
from ..config import INFO_FILE
from ..helpers import apply_local_images
from ..network import full_fetch


class NewsStore(RefreshableStore):
    newsChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._news = None

    def _get_news(self):
        return self._news

    def _set_news(self, data):
        self._news = data
        self.newsChanged.emit()

    news = Property("QVariant", _get_news, _set_news, notify=newsChanged)

    @Slot()
    def forceRefresh(self):
        self._runRefresh(self._refresh_worker)

    def _refresh_worker(self):
        try:
            os.remove(INFO_FILE)
        except OSError:
            pass
        data = full_fetch()
        if data is not None:
            self._set_news(apply_local_images(data))