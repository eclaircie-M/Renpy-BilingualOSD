# Ren'Py Bilingual OSD

Displays two language lines for every dialogue line in Ren'Py 7.x and 8.x games. Single file, no game script changes.

**Current version: v1.0.5** — Kinetic Text Font Routing edition.

## Features

* **Bilingual dialogue** — original + translation stacked, per-line language, font, size, bold/italic.
* **Auto detection** — finds installed languages from `game/tl/` and the translator; reads `.rpyc` and `.rpy` translation files.
* **System fonts, zero-copy** — Windows/macOS fonts, loaded directly from the OS.
* **Persistent settings** — stored in `persistent`; shared across saves.
* **Zero save pollution** — runtime state stays out of the game store, so saves load cleanly after uninstall.
* **Wheel Down Advance** — optional segmented switch in the panel: wheel-down advances dialogue (after rolling forward to the latest line). Off by default; while the panel is open it is suspended, so scrolling dropdowns never advances dialogue.
* **Safe interpolation** — invalid `[expr]` in translations is escaped; valid built-ins (`len()`, `str()`) are preserved.
* **Resolution-adaptive panel** — scales from a 1080p reference canvas.

## Install & enable

1. Download `Bilingual_OSD.rpy`.
2. Copy it (no rename) into the game's `game/` directory.
3. Delete any `Bilingual_OSD.rpyc` in the same folder.
4. Launch the game. Press `Home` to open the panel; pick languages/fonts, and toggle **Wheel Down Advance** if wanted. Press `Home`/`Esc` or click the background to close.

> Requires at least 2 installed languages. Complex-script languages (Arabic, Hebrew, Persian, Urdu, Hindi, Bengali, Thai, Vietnamese, Khmer, Myanmar) are excluded — Ren'Py does not shape them correctly.

| Key | Action |
| --- | --- |
| `Home` | Toggle settings panel |


## Sample Preview

### Eternum (CN-FR)
<img width="720" alt="Eternum" src="https://github.com/user-attachments/assets/5cca3b1d-fde4-45ee-9327-c45dc8c4b9e3" />

### My Best Deal (CN-EN)
<img width="720" alt="My Best Deal" src="https://github.com/user-attachments/assets/2840532c-7949-4478-acd0-7386fd9f8ff3" />

### Reclaiming the Lost (EN-JP)
<img width="720" alt="Reclaiming the Lost" src="https://github.com/user-attachments/assets/637b59e1-0374-4749-873e-fec8f30a3a70" />

### FreshWomen (ES-EN)
<img width="720" alt="FreshWomen" src="https://github.com/user-attachments/assets/d233d90a-2c55-4543-b093-d91c423956c8" />

## Troubleshooting

Check `ub_debug.txt` in the game root. `Only default language detected, patch inactive.` means no translations were found in `game/tl/`. `DB [<lang>]: dialogue=0` means the pack covers UI only.

## Change History

* **v1.0.5** — Fixed missing CJK characters, full-width punctuation, and Western accented letters inside kinetic/animated text tags (`{sc}`, `{jitter}`, etc.) across all language pairs via unified character-set and effect-quota font routing with runtime variable expansion.
  * Isolated subtitle font routing from game menus, `centered` artistic text, and the settings panel UI (locked to `Segoe UI`), and stripped effect tags in the live preview box for instant font previewing.
* **v1.0.4** — Wheel Down Advance: optional segmented ON/OFF switch (default OFF) mapping wheel-down to `dismiss` while keeping `rollforward`; suspended while the panel is open.
* **v1.0.3** — Safe Bracket Interpolation.
* **v1.0.2** — Zero Save Pollution & Overwrite Save Stability.
* **v1.0.0** — First public release.

## License

Released under the [MIT License](LICENSE).
