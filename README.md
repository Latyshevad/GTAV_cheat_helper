# GTA V Cheat Helper

A small Windows application that makes it easier to enter text cheats in Grand Theft Auto V single-player. It displays a cheat panel over the game and types the selected code one character at a time. It never presses Enter, so you stay in control of applying the cheat.

![GTA V Cheat Helper in-game screenshot](Screenshot_1.png)

[Download the latest Windows release](https://github.com/Latyshevad/GTAV_cheat_helper/releases/latest).

## Requirements

- Windows 10 or later.
- Python 3.10 or later.
- GTA V running in windowed or borderless mode.

## Installation and launch

Open PowerShell in the project folder and run:

```powershell
py -m pip install -r requirements.txt
py app.py
```

The app will minimize to the system tray and wait for GTA V. Right-click its tray icon to open Settings or exit the app. The standalone release `.exe` does not require Python. On first launch, it creates editable `config.json` and `cheats.csv` files next to itself if they are not already there.

When running from source, keep `icon.png` and `icon.ico` next to `app.py`. They are embedded in the packaged executable.

## Usage

1. Start GTA V and open the in-game cheat input field with `~`.
2. The panel appears over the game. Click a cheat button to type its code into the game, one character at a time.
3. Press Enter in the game yourself to apply the cheat. Until then, you can edit the entered code.
4. Press Enter or Esc to close the game's input field. The panel will hide as well. Pressing `~` again toggles the panel.

The panel hides when you switch to another window and returns when you switch back to the game, as long as the input field is still considered open. Hotkey and input-field behavior may depend on game and system settings, so use windowed or borderless mode.

## Cheat list

Cheats are stored in `cheats.csv` next to `app.py`. Use the following CSV headers in this exact order:

```csv
Name,text cheat,phonenumber
```

- `Name` — the description shown below the code on each button.
- `text cheat` — the text the app types into the game.
- `phonenumber` — a reference field that is not currently used.

Buttons follow the row order in the file. Rows with an empty code are not shown. You can edit the CSV manually or use the **Cheats** tab in the settings window. Saving changes in the app updates the panel immediately and writes them to the file.

## Settings

Open Settings from the tray icon's context menu. The **Settings** tab lets you change the app options, choose Russian or English, and apply the changes with **Save**. Settings are written to `config.json` next to `app.py` and take effect immediately.

The **Cheats** tab lets you add and delete CSV rows, and edit cell values by double-clicking them. **Save** writes the table to `cheats.csv`. The **About** tab contains links to the author's GitHub and Telegram, where you can support the author with Telegram Stars.

The `config.json` file looks like this:

```json
{
  "game_window_title": "Grand Theft Auto V",
  "window_width_ratio": 0.6,
  "window_height_ratio": 0.45,
  "opacity": 0.85,
  "language": "ru"
}
```

- `game_window_title` — part of the game window title used to find it.
- `window_width_ratio` and `window_height_ratio` — fractions of the game window's width and height.
- `opacity` — panel opacity from `0.1` to `1`.
- `language` — interface language: `ru` (Russian, the default) or `en` (English).

If the config file is missing, the app creates it with default values. Invalid individual settings are replaced with their defaults when loaded.

## Build a Windows release

On a Windows machine with Python and the `py` launcher installed, run:

```powershell
.\build-release.ps1
```

The script installs build dependencies in `.venv-build`, then creates a standalone `GTA V Cheat Helper.exe` and a portable ZIP archive in `release`. The ZIP includes the executable, editable `config.json` and `cheats.csv`, icons, the README, and the license. The standalone executable can be downloaded separately; use the ZIP if you want to edit the data files before launching.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for the full text.
