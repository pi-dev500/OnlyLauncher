"""Qt store driving the Microsoft device-code login dialog."""

from __future__ import annotations

import threading

from PySide6.QtCore import QObject, Signal, Property, Slot

from .. import accounts


class AuthStore(QObject):
    busyChanged = Signal()
    statusChanged = Signal()
    errorChanged = Signal()
    userCodeChanged = Signal()
    verificationUriChanged = Signal()
    loginFinished = Signal(bool)

    _statusUpdated = Signal(str)
    _codeUpdated = Signal(str, str)
    _accountReady = Signal("QVariantMap")
    _loginFailed = Signal(str)
    _loginCancelled = Signal()

    def __init__(self, app_data, parent=None):
        super().__init__(parent)
        self._app_data = app_data
        self._busy = False
        self._status = ""
        self._error = ""
        self._user_code = ""
        self._verification_uri = ""
        self._cancel_event = None
        self._statusUpdated.connect(self._set_status)
        self._codeUpdated.connect(self._on_code_updated)
        self._accountReady.connect(self._on_account_ready)
        self._loginFailed.connect(self._on_login_failed)
        self._loginCancelled.connect(self._on_login_cancelled)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    def _get_busy(self):
        return self._busy

    def _set_busy(self, value):
        value = bool(value)
        if self._busy != value:
            self._busy = value
            self.busyChanged.emit()

    busy = Property(bool, _get_busy, _set_busy, notify=busyChanged)

    def _get_status(self):
        return self._status

    def _set_status(self, value):
        value = str(value or "")
        if self._status != value:
            self._status = value
            self.statusChanged.emit()

    status = Property(str, _get_status, _set_status, notify=statusChanged)

    def _get_error(self):
        return self._error

    def _set_error(self, value):
        value = str(value or "")
        if self._error != value:
            self._error = value
            self.errorChanged.emit()

    error = Property(str, _get_error, _set_error, notify=errorChanged)

    def _get_user_code(self):
        return self._user_code

    def _set_user_code(self, value):
        value = str(value or "")
        if self._user_code != value:
            self._user_code = value
            self.userCodeChanged.emit()

    userCode = Property(str, _get_user_code, _set_user_code,
                        notify=userCodeChanged)

    def _get_verification_uri(self):
        return self._verification_uri

    def _set_verification_uri(self, value):
        value = str(value or "")
        if self._verification_uri != value:
            self._verification_uri = value
            self.verificationUriChanged.emit()

    verificationUri = Property(str, _get_verification_uri,
                               _set_verification_uri,
                               notify=verificationUriChanged)

    # ------------------------------------------------------------------
    # Login flow
    # ------------------------------------------------------------------
    @Slot()
    def startLogin(self):
        if self._busy:
            return
        cancel = threading.Event()
        self._cancel_event = cancel
        self._set_error("")
        self._set_user_code("")
        self._set_verification_uri("")
        self._set_status("Demande d'un code de connexion Microsoft…")
        self._set_busy(True)
        threading.Thread(target=self._worker, args=(cancel,), daemon=True).start()

    @Slot()
    def cancelLogin(self):
        if self._cancel_event is not None:
            self._cancel_event.set()
        if not self._busy:
            self._set_status("Connexion annulée.")

    def _worker(self, cancel):
        try:
            info = accounts.request_device_code()
            if cancel.is_set():
                self._loginCancelled.emit()
                return
            uri = str(info.get("verification_uri")
                      or info.get("verification_url")
                      or "https://www.microsoft.com/link")
            code = str(info.get("user_code") or "")
            self._codeUpdated.emit(uri, code)
            account = accounts.authenticate_device_code(
                info["device_code"],
                interval=int(info.get("interval", 5) or 5),
                expires_in=int(info.get("expires_in", 900) or 900),
                cancel_event=cancel,
                on_status=self._statusUpdated.emit,
            )
            if cancel.is_set():
                self._loginCancelled.emit()
                return
            self._accountReady.emit(account)
        except accounts.LoginCancelled:
            self._loginCancelled.emit()
        except Exception as e:  # noqa: BLE001 - surfaced in the dialog
            self._loginFailed.emit(str(e))

    def _on_code_updated(self, uri, code):
        self._set_verification_uri(uri)
        self._set_user_code(code)
        self._set_status(f"Ouvrez {uri} et saisissez le code {code}.")

    def _on_account_ready(self, account):
        self._app_data.upsertMicrosoftAccount(account)
        username = str(account.get("username") or "")
        self._set_error("")
        self._set_user_code("")
        self._set_verification_uri("")
        self._set_status(f"Connecté en tant que {username}.")
        self._set_busy(False)
        self.loginFinished.emit(True)

    def _on_login_failed(self, message):
        self._set_status("")
        self._set_user_code("")
        self._set_verification_uri("")
        self._set_error(message)
        self._set_busy(False)
        self.loginFinished.emit(False)

    def _on_login_cancelled(self):
        self._set_error("")
        self._set_user_code("")
        self._set_verification_uri("")
        self._set_status("Connexion annulée.")
        self._set_busy(False)
        self.loginFinished.emit(False)
