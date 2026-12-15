# Ren'Py Bilingual_OSD

## 1. Overview
A plug-and-play bilingual subtitle mod for **Ren'Py 7.x and 8.x** games. Displays two customizable language lines simultaneously without modifying original game scripts. Supports any language combination installed in the game.

---

## 2. Installation & Usage
* **Compatibility**: Most Ren'Py games (Windows & macOS).
* **Requirement**: At least one translation pack installed in `game/tl/`.
* **Installation**:
  1. Download **`Bilingual_OSD.rpy`**.
  2. Place it in your game's **`game/`** directory (`YourGame/game/Bilingual_OSD.rpy`).
  3. Launch the game.
* **Controls**:
  * Press **`Home`** in-game to toggle the settings panel.

---

## 3. Sample Preview

### Eternum (CN-FR)
<img width="720" alt="Eternum" src="https://github.com/user-attachments/assets/5cca3b1d-fde4-45ee-9327-c45dc8c4b9e3" />

### My Best Deal (CN-EN)
<img width="720" alt="My Best Deal" src="https://github.com/user-attachments/assets/2840532c-7949-4478-acd0-7386fd9f8ff3" />

### Reclaiming the Lost (EN-JP)
<img width="720" alt="Reclaiming the Lost" src="https://github.com/user-attachments/assets/637b59e1-0374-4749-873e-fec8f30a3a70" />

### FreshWomen (ES-EN)
<img width="720" alt="FreshWomen" src="https://github.com/user-attachments/assets/d233d90a-2c55-4543-b093-d91c423956c8" />

---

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

Built with assistance from Google Gemini.
