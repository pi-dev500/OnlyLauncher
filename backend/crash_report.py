"""Minecraft crash reporting (shared by GameStore and the QML crash dialog).

The game's stdout/stderr is captured through portablemc's ``StreamRunner``, the
process exit code is retained and, when it is not zero, a report is built from
the collected errors and the tail of the log. The UI part now lives in QML: the
store emits :attr:`GameStore.crashReport` with the formatted text.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Iterable
from contextlib import suppress
from dataclasses import dataclass, field
from pathlib import Path

MAX_LINES = 4000
TAIL_LINES = 120
MAX_ERRORS = 15
MAX_THROWABLE_CHARS = 3000


@dataclass
class CrashReport:
    """Result of a game run: exit code, errors seen and log lines."""

    exit_code: int
    lines: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    log_file: str | None = None

    @property
    def is_crash(self) -> bool:
        return self.exit_code != 0

    def format_text(self) -> str:
        parts = [
            f"Minecraft s'est arrêté avec le code de sortie {self.exit_code}.",
            "",
        ]
        if self.errors:
            parts.append(f"Erreurs signalées par le jeu ({len(self.errors)}) :")
            parts.append("")
            for error in self.errors[:MAX_ERRORS]:
                parts.append(_clip(error, MAX_THROWABLE_CHARS))
                parts.append("")
            if len(self.errors) > MAX_ERRORS:
                parts.append(f"... et {len(self.errors) - MAX_ERRORS} autre(s) erreur(s).")
                parts.append("")
        else:
            parts.append("Le jeu n'a signalé aucune erreur explicite avant de quitter.")
            parts.append("")
        if self.lines:
            tail = self.lines[-TAIL_LINES:]
            parts.append(
                f"Fin du journal ({len(tail)} dernières lignes sur {len(self.lines)}) :")
            parts.append("")
            parts.append("\n".join(tail))
            parts.append("")
        if self.log_file:
            parts.append(f"Journal complet : {self.log_file}")
        else:
            parts.append("Le jeu n'a écrit aucun journal exploitable sur le disque.")
        return _clip("\n".join(parts), 60000)


def _clip(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return (f"{text[:half]}\n[... {len(text) - limit} caractères coupés ...]\n"
            f"{text[-half:]}")


def build_report(exit_code: int, lines: Iterable[str],
                 errors: Iterable[str], log_file: str | None = None) -> CrashReport:
    return CrashReport(
        exit_code=int(exit_code),
        lines=list(lines)[-MAX_LINES:],
        errors=list(errors),
        log_file=str(log_file) if log_file else None,
    )


def latest_log_path(context) -> Path | None:
    work_dir = getattr(context, "work_dir", None)
    if work_dir is None:
        return None
    return Path(work_dir) / "logs" / "latest.log"


def read_latest_log(path: Path | None, tail: int | None = None) -> list[str]:
    if path is None:
        return []
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    lines = text.splitlines()
    return lines[-tail:] if tail else lines


class _LoggingStreamRunnerBase:
    """portablemc runner keeping the game output and its exit code."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.errors: list[str] = []
        self.exit_code: int | None = None

    def _append(self, line: str) -> None:
        self.lines.append(line)
        if len(self.lines) > MAX_LINES:
            del self.lines[: len(self.lines) - MAX_LINES]

    def process_stream_event(self, event) -> None:
        if isinstance(event, str):
            self._append(event.rstrip("\n"))
            return
        message = getattr(event, "message", None) or ""
        level = str(getattr(event, "level", "") or "").upper()
        self._append(message)
        if level in ("ERROR", "FATAL"):
            throwable = getattr(event, "throwable", None)
            self.errors.append(f"[{level}] {message}"
                               + (f"\n{throwable}" if throwable else ""))

    def _run_process(self, process) -> None:
        with suppress(Exception):
            process.wait()
        self.exit_code = process.returncode

    def build_report(self, context=None) -> CrashReport:
        code = 0 if self.exit_code is None else self.exit_code
        log_file = latest_log_path(context)
        lines = self.lines or read_latest_log(log_file, tail=TAIL_LINES)
        return build_report(code, lines, self.errors, log_file)


def game_environment() -> dict:
    """Environment for the game, stripped of the bundled launcher libraries.

    In AppImage / PyInstaller builds ``LD_LIBRARY_PATH`` contains the bundled
    Qt libs; Java inheriting them breaks OpenGL initialisation.
    """
    env = dict(os.environ)
    roots = []
    for candidate in (getattr(sys, "_MEIPASS", None),
                      os.environ.get("APPDIR"),
                      os.environ.get("APPIMAGE")):
        if candidate:
            roots.append(os.path.realpath(candidate))
    if not roots:
        return env

    def inside(path: str) -> bool:
        real = os.path.realpath(path)
        return any(real == root or real.startswith(root + os.sep) for root in roots)

    for name in ("LD_LIBRARY_PATH", "PATH"):
        value = env.get(name)
        if not value:
            continue
        kept = [part for part in value.split(os.pathsep) if part and not inside(part)]
        if kept:
            env[name] = os.pathsep.join(kept)
        else:
            env.pop(name, None)
    return env


def _make_runner_class():
    try:
        from portablemc.standard import StreamRunner
    except Exception:  # noqa: BLE001
        StreamRunner = object  # type: ignore[assignment,misc]

    class _Runner(_LoggingStreamRunnerBase, StreamRunner):
        def process_create(self, args, work_dir):
            from subprocess import PIPE, STDOUT, Popen
            return Popen(
                args,
                cwd=work_dir,
                stdout=PIPE,
                stderr=STDOUT,
                bufsize=1,
                universal_newlines=True,
                encoding="utf-8",
                errors="replace",
                env=game_environment(),
            )

        def process_wait(self, process) -> None:
            parent = getattr(super(), "process_wait", None)
            if parent is not None:
                parent(process)
            else:
                self._run_process(process)
            self.exit_code = process.returncode

    return _Runner


LoggingStreamRunner = _make_runner_class()
