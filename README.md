# Ren'Py Bilingual OSD

A plug-and-play bilingual subtitle mod for **Ren'Py 7.x and 8.x** games. It displays two customizable language lines at once without modifying any original game scripts, and supports any language combination installed in the game.

**Current version: v1.0.3** — Fix NameError caused by unescaped bracket tags (e.g. [prep]) in translated lines while preserving valid Ren'Py variable interpolations.

## 1. Features

* **Zero installation friction** — a single `Bilingual_OSD.rpy` file; drop it into the game folder and launch. No config editing, no dependencies.
* **No script modifications** — works by hooking Ren'Py's built-in dialogue flow at runtime; the original game files are untouched.
* **Zero save pollution & safe uninstall** — the mod keeps all runtime state out of the game store (controller lives on `renpy._ub_osd`, built on the native Python `object` base), so saves never contain mod internals. You can delete `Bilingual_OSD.rpy` at any time and every existing save still loads cleanly; overwriting an existing save with the mod active is fully stable too.
* **Automatic language & translation detection** — scans the game's installed languages (`game/tl/` and the in-game translator) and builds a translation database from both compiled (`.rpyc`) and source (`.rpy`) translation files.
* **Zero-copy system fonts** — loads fonts directly from your OS (Windows & macOS); nothing is copied into the game.
* **Resolution-adaptive panel** — the settings overlay scales itself against a 1080p reference canvas and stays usable on wide and ultrawide screens.
* **Cross-save persistence** — language, font, size and style settings are stored in `persistent`, so they apply to every save slot and survive game restarts.
* **Real-time preview** — the panel shows a live preview of the current bilingual layout as you tweak it.
* **Legacy save protection** — incompatible saves from older game builds never crash; the game safely returns to the main menu.
* **Ren'Py 7 & 8 compatible** — runs on both Python 2 (Ren'Py 7) and Python 3 (Ren'Py 8).

## 2. Installation & Usage

* **Compatibility**: Most Ren'Py games (Windows & macOS).
* **Requirement**: At least 2 languages installed.
* **Installation**:
  1. Download **`Bilingual_OSD.rpy`**.
  2. Place it in your game's **`game/`** directory (`RenpyGame/game/Bilingual_OSD.rpy`).
  3. Launch the game.

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `Home` | Toggle the settings panel (anytime in-game) |
| `Esc` | Close the settings panel |
| Left click (background) | Close the settings panel |
| Mouse wheel | Scroll the language dropdown list |

### How It Works

On startup the mod detects which languages are available, builds an in-memory translation database, and hooks Ren'Py's dialogue functions so every line of speech is rendered as two stacked lines (original + translation). Fonts, sizes, and bold/italic styles for each line are fully configurable through the in-game panel and persist across saves.

> **Note:** Languages written in complex scripts (Arabic, Hebrew, Persian, Urdu, Hindi, Bengali, Thai, Vietnamese, Khmer, Myanmar) are excluded by design, as Ren'Py does not shape those scripts correctly for custom overlay text.

## 3. Sample Preview

### Eternum (CN-FR)
<img width="720" alt="Eternum" src="https://github.com/user-attachments/assets/5cca3b1d-fde4-45ee-9327-c45dc8c4b9e3" />

### My Best Deal (CN-EN)
<img width="720" alt="My Best Deal" src="https://github.com/user-attachments/assets/2840532c-7949-4478-acd0-7386fd9f8ff3" />

### Reclaiming the Lost (EN-JP)
<img width="720" alt="Reclaiming the Lost" src="https://github.com/user-attachments/assets/637b59e1-0374-4749-873e-fec8f30a3a70" />

### FreshWomen (ES-EN)
<img width="720" alt="FreshWomen" src="https://github.com/user-attachments/assets/d233d90a-2c55-4543-b093-d91c423956c8" />

## 4. Configuration & Troubleshooting

* **Default Settings**:
  * Locate `def build_default_cfg(self):` inside `Bilingual_OSD.rpy`.
  * Customize default languages, fonts (`"Microsoft YaHei"`, `"Segoe UI"`, `"Arial"`, `"Verdana"`, `"Georgia"`), and size offsets (`"top_size": -3` reduces size by 3px).
  * System fonts load directly from your OS without copying files.
* **Troubleshooting**:
  1. Check **`ub_debug.txt`** in the game's root directory.
  2. `Only default language detected, patch inactive.` — No translations found in `game/tl/`.
  3. `DB [<lang>]: dialogue=0` — Translation pack covers UI only, not dialogue.
* **Legacy Save Protection**:
  * Incompatible saves from older game builds will not crash; the game safely returns to the main menu.

## 5. License

Released under the [MIT License](LICENSE).

Built with assistance from Google Gemini.
