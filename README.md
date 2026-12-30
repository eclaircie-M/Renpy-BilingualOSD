# Ren'Py Bilingual OSD

Displays two language lines for every dialogue line in Ren'Py 7.x and 8.x games. Single file, no game script changes.

**Current version: v1.0.4** — Wheel Down Advance edition.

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
| `Esc` / background click | Close panel |
| Mouse wheel | Scroll dropdowns; advances dialogue only when Wheel Down Advance is ON and the panel is closed |

## Troubleshooting

Check `ub_debug.txt` in the game root. `Only default language detected, patch inactive.` means no translations were found in `game/tl/`. `DB [<lang>]: dialogue=0` means the pack covers UI only.

## Change History

* **v1.0.4** — Wheel Down Advance: optional segmented ON/OFF switch (default OFF) mapping wheel-down to `dismiss` while keeping `rollforward`; suspended while the panel is open.
* **v1.0.3** — Safe Bracket Interpolation.
* **v1.0.2** — Zero Save Pollution & Overwrite Save Stability.
* **v1.0.0** — First public release.

## License

Released under the [MIT License](LICENSE).
