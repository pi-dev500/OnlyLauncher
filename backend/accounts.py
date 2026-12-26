"""Microsoft device-code authentication and token refresh.

The PortableMC Azure application is registered for personal Microsoft accounts
and supports the OAuth 2.0 device-code flow, which works without an embedded
browser (no QtWebEngine dependency). Once the Microsoft token is obtained the
Xbox Live / XSTS / Minecraft services chain is the same one used by portablemc.
"""

from __future__ import annotations

import json
import time
import uuid

import requests

MS_CLIENT_ID = "708e91b5-99f8-4a1d-80ec-e746cbb24771"  # PortableMC Azure app
MS_TENANT = "consumers"
SCOPE = "XboxLive.signin offline_access"
DEVICE_CODE_URL = f"https://login.microsoftonline.com/{MS_TENANT}/oauth2/v2.0/devicecode"
TOKEN_URL = f"https://login.microsoftonline.com/{MS_TENANT}/oauth2/v2.0/token"
OLD_TOKEN_URL = "https://login.live.com/oauth20_token.srf"


class AuthError(RuntimeError):
    """User-facing authentication error."""


class LoginCancelled(AuthError):
    """The device-code login was cancelled by the user."""


def _json(response):
    try:
        data = response.json()
    except ValueError:
        data = {}
    return data if isinstance(data, dict) else {}


def request_device_code() -> dict:
    """Ask Microsoft for a device code (returns user_code, device_code, ...)."""
    try:
        response = requests.post(
            DEVICE_CODE_URL,
            data={"client_id": MS_CLIENT_ID, "scope": SCOPE},
            timeout=20,
        )
    except requests.RequestException as e:
        raise AuthError(f"Impossible de contacter Microsoft : {e}") from e
    data = _json(response)
    if response.status_code != 200 or not data.get("device_code"):
        description = data.get("error_description") or data.get("error") or response.text[:200]
        raise AuthError(f"Microsoft a refusé la demande de connexion : {description}")
    data.setdefault("verification_uri",
                    data.get("verification_url", "https://www.microsoft.com/link"))
    return data


def poll_device_code(device_code: str, interval: int = 5, expires_in: int = 900,
                     cancel_event=None, on_status=None) -> dict:
    """Poll the token endpoint until the user completed the device login."""
    deadline = time.monotonic() + max(30, int(expires_in or 900))
    interval = max(1, int(interval or 5))
    while time.monotonic() < deadline:
        if cancel_event is not None and cancel_event.is_set():
            raise LoginCancelled("Connexion Microsoft annulée.")
        try:
            response = requests.post(
                TOKEN_URL,
                data={
                    "client_id": MS_CLIENT_ID,
                    "device_code": device_code,
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                },
                timeout=20,
            )
        except requests.RequestException as e:
            if on_status:
                on_status(f"Réseau indisponible, nouvel essai… ({e})")
            if cancel_event is not None:
                if cancel_event.wait(interval):
                    raise LoginCancelled("Connexion Microsoft annulée.")
            else:
                time.sleep(interval)
            continue
        data = _json(response)
        if response.status_code == 200 and data.get("access_token"):
            return data
        error = str(data.get("error") or "")
        description = str(data.get("error_description") or error or response.text[:200])
        if error == "authorization_pending":
            if on_status:
                on_status("En attente de la validation dans le navigateur…")
            if cancel_event is not None:
                if cancel_event.wait(interval):
                    raise LoginCancelled("Connexion Microsoft annulée.")
            else:
                time.sleep(interval)
            continue
        if error == "slow_down":
            interval += 5
            continue
        if error == "expired_token":
            raise AuthError("Le code de connexion a expiré, réessayez.")
        if error in ("authorization_declined", "access_denied"):
            raise AuthError("Connexion Microsoft refusée.")
        if error == "bad_verification_code":
            raise AuthError("Code de connexion invalide.")
        raise AuthError(f"Erreur Microsoft : {description}")
    raise AuthError("Délai de connexion Microsoft dépassé.")


def _post_json(url: str, payload: dict) -> tuple[int, dict]:
    try:
        response = requests.post(url, json=payload, timeout=20,
                                 headers={"Accept": "application/json"})
    except requests.RequestException as e:
        raise AuthError(f"Réseau indisponible : {e}") from e
    return response.status_code, _json(response)


def _get_json(url: str, headers: dict | None = None) -> tuple[int, dict]:
    try:
        response = requests.get(url, headers=headers or {}, timeout=20)
    except requests.RequestException as e:
        raise AuthError(f"Réseau indisponible : {e}") from e
    return response.status_code, _json(response)


def _jwt_payload(jwt_value: str) -> dict:
    try:
        import base64
        part = jwt_value.split(".")[1]
        rem = len(part) % 4
        if rem:
            part += "=" * (4 - rem)
        return json.loads(base64.urlsafe_b64decode(part))
    except Exception:  # noqa: BLE001
        return {}


_XSTS_ERRORS = {
    "2148916233": "Ce compte Microsoft n'a pas de compte Xbox Live.",
    "2148916238": "Ce compte est un compte enfant et doit être ajouté à une famille.",
    "2148916227": "Ce compte Xbox Live est banni.",
    "2148916235": "Xbox Live n'est pas disponible dans ce pays.",
    "2148916236": "Une vérification adulte est requise pour ce compte.",
    "2148916237": "Une vérification adulte est requise pour ce compte.",
}


def _xbox_to_minecraft(ms_access_token: str) -> dict:
    """Run the Xbox Live → XSTS → Minecraft services authentication chain."""
    status, xbl = _post_json("https://user.auth.xboxlive.com/user/authenticate", {
        "Properties": {
            "AuthMethod": "RPS",
            "SiteName": "user.auth.xboxlive.com",
            "RpsTicket": f"d={ms_access_token}",
        },
        "RelyingParty": "http://auth.xboxlive.com",
        "TokenType": "JWT",
    })
    if status != 200 or not xbl.get("Token"):
        raise AuthError(f"Authentification Xbox Live refusée (HTTP {status}).")
    xbl_token = xbl["Token"]
    try:
        xbl_user_hash = xbl["DisplayClaims"]["xui"][0]["uhs"]
    except (KeyError, IndexError, TypeError):
        raise AuthError("Réponse Xbox Live invalide.")

    status, xsts = _post_json("https://xsts.auth.xboxlive.com/xsts/authorize", {
        "Properties": {
            "SandboxId": "RETAIL",
            "UserTokens": [xbl_token],
        },
        "RelyingParty": "rp://api.minecraftservices.com/",
        "TokenType": "JWT",
    })
    if status != 200 or not xsts.get("Token"):
        xerr = str(xsts.get("XErr") or "")
        message = _XSTS_ERRORS.get(xerr)
        if not message:
            message = (f"Authentification XSTS refusée (HTTP {status}"
                       + (f", XErr {xerr})." if xerr else ")."))
        raise AuthError(message)
    xsts_token = xsts["Token"]
    try:
        xsts_xui = xsts["DisplayClaims"]["xui"][0]
        if xbl_user_hash != xsts_xui["uhs"]:
            raise AuthError("Incohérence du hash utilisateur Xbox.")
        xuid = str(xsts_xui.get("xid") or "")
    except (KeyError, IndexError, TypeError):
        raise AuthError("Réponse XSTS invalide.")

    status, mc_auth = _post_json(
        "https://api.minecraftservices.com/authentication/login_with_xbox",
        {"identityToken": f"XBL3.0 x={xbl_user_hash};{xsts_token}"},
    )
    if status != 200 or not mc_auth.get("access_token"):
        raise AuthError(f"Authentification Minecraft refusée (HTTP {status}).")
    mc_access_token = mc_auth["access_token"]

    status, profile = _get_json(
        "https://api.minecraftservices.com/minecraft/profile",
        headers={"Authorization": f"Bearer {mc_access_token}"},
    )
    if status == 404:
        raise AuthError("Ce compte Microsoft ne possède pas Minecraft: Java Edition.")
    if status != 200 or not profile.get("name"):
        raise AuthError(f"Profil Minecraft indisponible (HTTP {status}).")

    token_xuid = str(_jwt_payload(mc_access_token).get("xuid") or "") or xuid
    return {
        "access_token": mc_access_token,
        "username": profile["name"],
        "uuid": profile.get("id", ""),
        "xuid": token_xuid,
    }


def _refresh_ms_token(account: dict) -> dict:
    refresh_token = str(account.get("refresh_token") or "")
    if not refresh_token:
        raise AuthError("Aucun jeton de rafraîchissement Microsoft.")
    app_id = str(account.get("app_id") or MS_CLIENT_ID)

    errors = []
    try:
        response = requests.post(
            TOKEN_URL,
            data={
                "client_id": app_id,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
                "scope": SCOPE,
            },
            timeout=20,
        )
        data = _json(response)
        if response.status_code == 200 and data.get("access_token"):
            return data
        errors.append(data.get("error_description") or data.get("error")
                      or f"HTTP {response.status_code}")
    except requests.RequestException as e:
        errors.append(str(e))

    # Accounts created by the old Tk launcher used login.live.com tokens.
    redirect_uri = str(account.get("redirect_uri") or "")
    if redirect_uri:
        try:
            response = requests.post(
                OLD_TOKEN_URL,
                data={
                    "client_id": app_id,
                    "redirect_uri": redirect_uri,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                    "scope": "xboxlive.signin",
                },
                timeout=20,
            )
            data = _json(response)
            if response.status_code == 200 and data.get("access_token"):
                return data
            errors.append(data.get("error_description") or data.get("error")
                          or f"HTTP {response.status_code}")
        except requests.RequestException as e:
            errors.append(str(e))
    raise AuthError("Impossible de rafraîchir la session Microsoft : "
                    + "; ".join(errors[-2:]))


def refresh_account(account: dict) -> dict:
    """Return an updated copy of a Microsoft account dict with fresh tokens."""
    updated = dict(account or {})
    ms_tokens = _refresh_ms_token(updated)
    mc = _xbox_to_minecraft(ms_tokens["access_token"])
    updated.update({
        "type": "microsoft",
        "access_token": mc["access_token"],
        "refresh_token": ms_tokens.get("refresh_token")
                         or updated.get("refresh_token", ""),
        "username": mc["username"],
        "uuid": mc["uuid"],
        "xuid": mc["xuid"],
        "app_id": str(updated.get("app_id") or MS_CLIENT_ID),
    })
    if not updated.get("client_id"):
        updated["client_id"] = str(uuid.uuid4())
    updated["name"] = mc["username"]
    return updated


def authenticate_device_code(device_code: str, interval: int = 5,
                            expires_in: int = 900, cancel_event=None,
                            on_status=None) -> dict:
    """Complete a device-code login and return a portablemc account dict."""
    tokens = poll_device_code(device_code, interval=interval,
                              expires_in=expires_in,
                              cancel_event=cancel_event,
                              on_status=on_status)
    mc = _xbox_to_minecraft(tokens["access_token"])
    return {
        "type": "microsoft",
        "username": mc["username"],
        "uuid": mc["uuid"],
        "access_token": mc["access_token"],
        "refresh_token": tokens.get("refresh_token", ""),
        "client_id": str(uuid.uuid4()),
        "app_id": MS_CLIENT_ID,
        "redirect_uri": "",
        "xuid": mc["xuid"],
    }


def make_session(account: dict):
    """Build a portablemc ``MicrosoftAuthSession`` from a stored account."""
    from portablemc.auth import MicrosoftAuthSession

    data = {field: account.get(field, "") for field in MicrosoftAuthSession.fields}
    data.setdefault("xuid", "")
    if not data["xuid"] and data.get("access_token"):
        try:
            MicrosoftAuthSession.fix_data(data)
        except Exception:  # noqa: BLE001 - xuid is optional when unavailable
            pass
    session = MicrosoftAuthSession.__new__(MicrosoftAuthSession)
    for field in MicrosoftAuthSession.fields:
        setattr(session, field, data.get(field, ""))
    session.username = account.get("username") or account.get("name") or ""
    session.uuid = account.get("uuid", "")
    return session
