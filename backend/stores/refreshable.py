import threading
from PySide6.QtCore import QObject, Signal, Property


class RefreshableStore(QObject):
    refreshingChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._refreshing = False
        self._lock = threading.Lock()

    def _get_refreshing(self):
        return self._refreshing

    def _set_refreshing(self, v):
        if self._refreshing != v:
            self._refreshing = v
            self.refreshingChanged.emit()

    refreshing = Property(bool, _get_refreshing, _set_refreshing,
                          notify=refreshingChanged)

    def _runRefresh(self, worker):
        with self._lock:
            if self._refreshing:
                return
            self._set_refreshing(True)

        def _target():
            try:
                worker()
            finally:
                self._set_refreshing(False)

        threading.Thread(target=_target, daemon=True).start()