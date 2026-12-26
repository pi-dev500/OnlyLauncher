# OnlyLauncher

An open-source alternative to MultiMC5/ATLauncher for Minecraft, written in Python.
The interface is built with **QML / Qt Quick** (PySide6); it manages vanilla,
snapshot, Fabric, Quilt, LegacyFabric, Forge, NeoForge and OptiFine versions,
profiles, news, mods (Modrinth / CurseForge), Modrinth modpacks (`.mrpack`),
Microsoft accounts (OAuth device-code login) and shows a crash report dialog
when Minecraft exits abnormally.

It works on Linux and Windows (AppImage and `.exe` release artifacts are built
by `.github/workflows/release.yml` and `packaging/build_release.py`).

## Installation / Use

Install the Python dependencies listed in `requirements.txt`:

```sh
python -m pip install -r requirements.txt
```

Then start the launcher from the repository root:

```sh
python main.py
```

The configuration is stored in the same file as the legacy Tk launcher:
`~/.minecraft/mcLaunch_profiles.json` (`%APPDATA%\.minecraft\mcLaunch_profiles.json`
on Windows). The schema is backward compatible: existing accounts (offline and
Microsoft), profiles/versions, selected account/profile, resolution and memory
are read, migrated and written back in the legacy format (extra keys are
preserved), so the old launcher can still open the file. A configuration left
by the intermediate QML-only build in `~/.onlylauncher/appdata.json` is migrated
automatically. News/version caches stay in `~/.onlylauncher`, and Minecraft
instances live in the usual `~/.minecraft` folder (or `%APPDATA%\.minecraft`).

## Architecture

- `main.py` — creates the `QGuiApplication`, registers the Python stores
  (`official_news`, `appData`, `versionStore`, `modding`, `game`, `msAuth`)
  and loads `Main.qml`.
- `Main.qml` + `News.qml`, `Profile.qml`, `Versions.qml`, `Modding.qml`,
  `Options.qml` — QML pages.
- `Components/` and `Theme/` — reusable QML components and the colour theme.
- `backend/` — PySide6 `QObject` stores (`backend/stores/`), network/loaders/
  filesystem helpers (`config.py`, `helpers.py`, `network.py`, `loaders.py`,
  `mods_fs.py`), Microsoft login (`accounts.py`), Modrinth modpack installer
  (`modpack.py`) and crash reporting (`crash_report.py`).
- `assets/` — fonts, icons, logo and news videos.

## Building release artifacts

```sh
python packaging/build_release.py icon       # render icons (needs Pillow)
python packaging/build_release.py appimage   # Linux AppImage
python packaging/build_release.py onefile    # single Linux binary
python packaging/build_release.py wine-exe   # Windows .exe under Wine
```

The PyInstaller spec (`packaging/onlylauncher.spec`) bundles the QML pages,
`Components/`, `Theme/`, `assets/` and the Python backend, and relies on
PyInstaller's PySide6 hooks to collect the required Qt/QML modules.

## Contribution

Issues and pull requests are welcome. AI-generated content is allowed, but
should be understood and clearly indicated.

Thanks to [Théo Rozier](https://github.com/theorzr) for the Python version of
portablemc, on which the launcher relies.
