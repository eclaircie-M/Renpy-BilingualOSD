# ┌──────┬────────────────────────────────────────────────────────────────────────────────┬────────────┐
# │ MOD  │ Bilingual OSD v1.0.5 (Kinetic Text Font Routing Edition)                   │ 2026-12-31 │
# └──────┴────────────────────────────────────────────────────────────────────────────────┴────────────┘

init 999 python:
    import sys as _ub_sys
    import os as _ub_os
    import io as _ub_io
    import re as _ub_re
    import pickle as _ub_pickle
    import copy as _ub_copy

    # Grab the genuine native object base class. Inside an `init python` block
    # Ren'Py replaces the builtin `object` with renpy.revertable.RevertableObject,
    # so a plain `class X(object)` would silently become a RevertableObject: every
    # attribute write would be recorded by renpy.game.log (copying __dict__, which
    # holds the monkey-patch references in self.hooked) and bypass __getstate__
    # entirely, re-introducing the save PicklingError. Fetching the real object
    # via builtins keeps the controller a plain Python object. Py2-compatible:
    # builtins only exists on Py3, __builtin__ on Py2.
    try:
        import builtins as _ub_builtins
    except ImportError:
        import __builtin__ as _ub_builtins
    _ub_raw_object = _ub_builtins.object

    _UB_VERSION = u"1.0.5"

    _UB_IS_PY2 = getattr(renpy, "PY2", _ub_sys.version_info[0] < 3)
    _ub_text_type = unicode if _UB_IS_PY2 else str
    _ub_string_types = (str, unicode) if _UB_IS_PY2 else (str,)

    def _ub_to_text(s):
        if s is None:
            return u""
        if isinstance(s, _ub_text_type):
            return s
        if isinstance(s, bytes):
            return s.decode("utf-8", "ignore")
        return _ub_text_type(s)

    def _ub_unescape_renpy(s):
        return s.replace(u'\\"', u'"').replace(u"\\'", u"'").replace(u"\\n", u"\n").replace(u"\\\\", u"\\")

    # ------------------------------------------------------------------
    # Font registry: 5 curated families with Regular / Bold / Italic /
    # Bold-Italic files, loaded straight from the OS (zero copy).
    # ------------------------------------------------------------------
    _UB_FONT_FAMILIES = [
        (u"Microsoft YaHei", {
            "regular": [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyh.ttf"],
            "bold":    [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyhbd.ttf"],
        }),
        (u"Segoe UI", {
            "regular":     [r"C:\Windows\Fonts\segoeui.ttf"],
            "bold":        [r"C:\Windows\Fonts\segoeuib.ttf"],
            "italic":      [r"C:\Windows\Fonts\segoeuii.ttf"],
            "bold_italic": [r"C:\Windows\Fonts\segoeuiz.ttf"],
        }),
        (u"Arial", {
            "regular":     [r"C:\Windows\Fonts\arial.ttf", "/Library/Fonts/Arial.ttf"],
            "bold":        [r"C:\Windows\Fonts\arialbd.ttf", "/Library/Fonts/Arial Bold.ttf"],
            "italic":      [r"C:\Windows\Fonts\ariali.ttf", "/Library/Fonts/Arial Italic.ttf"],
            "bold_italic": [r"C:\Windows\Fonts\arialbi.ttf", "/Library/Fonts/Arial Bold Italic.ttf"],
        }),
        (u"Verdana", {
            "regular":     [r"C:\Windows\Fonts\verdana.ttf", "/Library/Fonts/Verdana.ttf"],
            "bold":        [r"C:\Windows\Fonts\verdanab.ttf", "/Library/Fonts/Verdana Bold.ttf"],
            "italic":      [r"C:\Windows\Fonts\verdanai.ttf", "/Library/Fonts/Verdana Italic.ttf"],
            "bold_italic": [r"C:\Windows\Fonts\verdanaz.ttf", "/Library/Fonts/Verdana Bold Italic.ttf"],
        }),
        (u"Georgia", {
            "regular":     [r"C:\Windows\Fonts\georgia.ttf", "/Library/Fonts/Georgia.ttf"],
            "bold":        [r"C:\Windows\Fonts\georgiab.ttf", "/Library/Fonts/Georgia Bold.ttf"],
            "italic":      [r"C:\Windows\Fonts\georgiai.ttf", "/Library/Fonts/Georgia Italic.ttf"],
            "bold_italic": [r"C:\Windows\Fonts\georgiaz.ttf", "/Library/Fonts/Georgia Bold Italic.ttf"],
        }),
    ]

    # ------------------------------------------------------------------
    # Language detection & display names. Languages using complex
    # scripts (Arabic, Hebrew, Thai, ...) are excluded by design.
    # ------------------------------------------------------------------
    _UB_EXCLUDED_LANGS = (
        "arab", "hebr", "pers", "farsi", "urdu", "hindi", "beng", "thai", "viet", "khm", "myan"
    )

    _UB_LANG_NAMES = {
        "english": u"English",
        "template": u"English",
        "en": u"English",
        "chinese": u"Chinese (Simplified)",
        "schinese": u"Chinese (Simplified)",
        "tchinese": u"Chinese (Traditional)",
        "chinese_trad": u"Chinese (Traditional)",
        "zh": u"Chinese",
        "cn": u"Chinese",
        "french": u"French",
        "francais": u"French",
        "fr": u"French",
        "spanish": u"Spanish",
        "spanish_spanish": u"Spanish (Spain)",
        "espanol": u"Spanish",
        "es": u"Spanish",
        "german": u"German",
        "deutsch": u"German",
        "de": u"German",
        "italian": u"Italian",
        "italiano": u"Italian",
        "it": u"Italian",
        "portuguese": u"Portuguese",
        "portugues": u"Portuguese",
        "pt": u"Portuguese",
        "russian": u"Russian",
        "rus": u"Russian",
        "ru": u"Russian",
        "japanese": u"Japanese",
        "jp": u"Japanese",
        "ja": u"Japanese",
        "korean": u"Korean",
        "ko": u"Korean",
        "kr": u"Korean",
        "polish": u"Polish",
        "pl": u"Polish",
        "turkish": u"Turkish",
        "tr": u"Turkish",
        "dutch": u"Dutch",
        "nl": u"Dutch",
        "chech": u"Czech",
        "czech": u"Czech",
        "cs": u"Czech",
        "indonesian": u"Indonesian",
        "id": u"Indonesian",
        "none": u"Hidden",
    }

    def _ub_ui_scale():
        sh = float(getattr(renpy.config, "screen_height", 1080) or 1080)
        sw = float(getattr(renpy.config, "screen_width", 1920) or 1920)
        # Normalize against the 1080p virtual canvas. On wide (non-16:9) screens
        # the height scale overestimates the usable size, so width is capped to
        # 68% of the screen against an 860px design budget, then clamped.
        s_h = sh / 1080.0
        s_w = (sw * 0.68) / 860.0
        return max(0.55, min(2.5, min(s_h, s_w)))

    def _ub_px(v):
        return max(1, int(round(v * _ub_ui_scale())))

    class UniversalBilingualOSD(_ub_raw_object):
        """Core controller of the bilingual OSD.

        Handles language detection, translation database loading (rpyc + rpy +
        translator), text formatting, persistent configuration and the settings
        panel logic. By design this MOD must stay a single self-contained .rpy
        file: never split it into multiple files, or installation becomes
        harder for end users.
        """

        def __init__(self):
            self.log_path = _ub_os.path.join(renpy.config.basedir, "ub_debug.txt")
            self.logs = []
            self._ub_log_cleared = False
            self.hooked = []

            self.cn_lang = None
            self.fr_lang = None
            self.en_lang = None
            self.has_any_translation = False

            self.lang_choices = []
            self.available_fonts = []
            self.font_cache_map = {}
            self._registered_font_dirs = set()

            self.dialogue_db = {}
            self.string_db = {}
            self.current_say_tid = None
            self.current_say_who = None
            self._top_fx_quota = 0
            self._top_fx_quota_init = 0
            self._in_custom_tag = 0
            self._top_plain_chars = set()
            self._bot_plain_chars = set()
            self.last_preview_tid = None
            self.last_preview_raw = u""
            self.last_preview_prefix = u""
            self.last_preview_suffix = u""

            self.open_dropdown = None
            # True only when *we* added mousedown_5 to config.keymap["dismiss"];
            # lets _apply_wheel_advance() restore the game's original binding
            # instead of removing a pre-existing one.
            self._wheel_advance_bound = False

            self.err_count = 0
            self.say_count = 0

            self.cfg = {
                "top_lang": "none",
                "top_font": u"Microsoft YaHei",
                "top_size": -3,
                "top_bold": True,
                "top_italic": False,
                "bot_lang": "none",
                "bot_font": u"Segoe UI",
                "bot_size": -3,
                "bot_bold": False,
                "bot_italic": False,
                "wheel_advance": False,
            }

        def __getstate__(self):
            """Keep the controller out of saves/rollback snapshots entirely.

            All user configuration already lives in ``persistent`` and every
            runtime structure (``self.hooked`` monkey-patch references, the
            ``dialogue_db`` / ``string_db`` translation tables, log buffers and
            counters) is rebuilt dynamically at engine startup. Pickling the
            live instance would drag unpicklable references into the save file
            -- notably the original bound methods recorded in ``self.hooked``
            after monkey-patching (e.g. ``renpy.ast.Say.execute``), which makes
            the save fail with ``PicklingError: ... it's not the same object
            as renpy.ast.Say.execute``. Returning an empty ``{}`` therefore
            keeps the object fully stateless with respect to Ren'Py saves.
            """
            return {}
        def _wrap_custom_tags(self):
            """Idempotently wrap ``config.custom_text_tags`` callables so that
            Texts built inside a dynamic effect (``{sc}``, ``{jitter}``,
            ...) are marked via ``_in_custom_tag``. Already-wrapped
            functions are skipped, so repeated calls (startup + every
            ``apply_custom_tags``) only wrap late-loaded translation
            patches once."""
            try:
                tags = getattr(renpy.config, "custom_text_tags", None) or {}
            except Exception:
                return
            def _ub_make_wrapper(_fn):
                def _ub_tag_wrapper(*args, **kwargs):
                    renpy._ub_osd._in_custom_tag += 1
                    try:
                        try:
                            return _fn(*args, **kwargs)
                        except KeyError:
                            if len(args) >= 3:
                                tag_arg, val_arg, contents_arg = args[:3]
                                if isinstance(contents_arg, (list, tuple)):
                                    _tag_kind = getattr(renpy, "TEXT_TAG", 2)
                                    _clean_contents = [
                                        item for item in contents_arg
                                        if not (
                                            isinstance(item, tuple)
                                            and len(item) == 2
                                            and item[0] == _tag_kind
                                            and _ub_to_text(item[1]).lstrip(u"/").split(u"=", 1)[0].strip() == u"font"
                                        )
                                    ]
                                    try:
                                        return _fn(tag_arg, val_arg, _clean_contents, *args[3:], **kwargs)
                                    except KeyError:
                                        return _clean_contents
                            raise
                    finally:
                        renpy._ub_osd._in_custom_tag -= 1
                _ub_tag_wrapper._ub_wrapped = True
                return _ub_tag_wrapper
            for tag_name, fn in list(tags.items()):
                if not callable(fn) or getattr(fn, "_ub_wrapped", False):
                    continue
                try:
                    renpy.config.custom_text_tags[tag_name] = _ub_make_wrapper(fn)
                except Exception:
                    pass



        def __setstate__(self, state):
            """Restore a blank, hook-free state on unpickling.

            Ren'Py calls this with the dict returned by ``__getstate__`` when a
            save/rollback snapshot is restored. We re-run ``__init__`` so the
            instance is reset to clean defaults -- no cached translation DB --
            while hook records are preserved (so unhook() still works) and
            user settings are re-synced from
            ``persistent`` on demand via ``get_active_cfg()``. Any unpicklable
            payload is ignored defensively.
            """
            # Preserve hook records across unpickling: resetting hooked
            # would make unhook() a no-op and leak monkey-patches.
            _ub_hooked = self.hooked
            self.__init__()
            self.hooked = _ub_hooked

        def log(self, msg):
            msg_text = _ub_to_text(msg)
            self.logs.append(msg_text)
            if len(self.logs) > 200:
                self.logs = self.logs[-200:]
            try:
                # Truncate once at startup, then append only the new
                # entry (O(1) per log call, instead of rewriting the
                # whole buffer on every call).
                if not self._ub_log_cleared:
                    with _ub_io.open(self.log_path, "w", encoding="utf-8") as f:
                        f.write(msg_text)
                    self._ub_log_cleared = True
                else:
                    with _ub_io.open(self.log_path, "a", encoding="utf-8") as f:
                        f.write(u"\n" + msg_text)
            except Exception:
                pass

        def get_active_cfg(self):
            """Always sync from persistent so Ren'Py rollback never reverts user changes.

            NOTE: the persistent key names _ub_game_cfg_v7 / _ub_game_cfg_v8 are
            frozen legacy identifiers. Never rename them, or existing users'
            saved settings would be lost on upgrade.
            """
            saved = getattr(renpy.game.persistent, "_ub_game_cfg_v8", None)
            if not isinstance(saved, dict):
                saved = getattr(renpy.game.persistent, "_ub_game_cfg_v7", None)
            if isinstance(saved, dict):
                for k, v in saved.items():
                    if self.cfg.get(k) != v:
                        self.cfg[k] = v
            return self.cfg

        def _mount_font_dir(self, font_dir):
            if not font_dir or font_dir in self._registered_font_dirs:
                return
            if _ub_os.path.isdir(font_dir):
                self._registered_font_dirs.add(font_dir)
                if font_dir not in renpy.config.searchpath:
                    renpy.config.searchpath.append(font_dir)
                try:
                    if hasattr(renpy.loader, "add_auto"):
                        renpy.loader.add_auto(font_dir)
                except Exception:
                    pass
                self.log(u"Mounted system font searchpath (zero-copy): {}".format(font_dir))

        def scan_system_fonts(self):
            self.available_fonts = []
            for label, variants in _UB_FONT_FAMILIES:
                found_variants = {}
                for var_key, paths in variants.items():
                    for p in paths:
                        if _ub_os.path.exists(p):
                            found_variants[var_key] = p
                            self._mount_font_dir(_ub_os.path.dirname(p))
                            break
                if "regular" in found_variants:
                    self.available_fonts.append((label, found_variants))
            self.log(u"Available Fonts: {}".format([x[0] for x in self.available_fonts]))

        def resolve_font_variant(self, font_label, is_bold, is_italic):
            if not self.available_fonts:
                return None, is_bold, is_italic

            target_variants = None
            for label, variants in self.available_fonts:
                if label == font_label:
                    target_variants = variants
                    break
            if target_variants is None:
                font_label, target_variants = self.available_fonts[0]

            want_key = "regular"
            need_faux_b = False
            need_faux_i = False

            if is_bold and is_italic:
                if "bold_italic" in target_variants:
                    want_key = "bold_italic"
                elif "bold" in target_variants:
                    want_key = "bold"
                    need_faux_i = True
                elif "italic" in target_variants:
                    want_key = "italic"
                    need_faux_b = True
                else:
                    want_key = "regular"
                    need_faux_b = True
                    need_faux_i = True
            elif is_bold:
                if "bold" in target_variants:
                    want_key = "bold"
                else:
                    want_key = "regular"
                    need_faux_b = True
            elif is_italic:
                if "italic" in target_variants:
                    want_key = "italic"
                else:
                    want_key = "regular"
                    need_faux_i = True

            cache_key = (font_label, want_key)
            if cache_key in self.font_cache_map:
                return self.font_cache_map[cache_key], need_faux_b, need_faux_i

            src_path = target_variants.get(want_key) or target_variants.get("regular")
            if not src_path or not _ub_os.path.exists(src_path):
                return None, is_bold, is_italic

            self._mount_font_dir(_ub_os.path.dirname(src_path))
            base_name = _ub_os.path.basename(src_path)

            self.font_cache_map[cache_key] = base_name
            return base_name, need_faux_b, need_faux_i

        def get_default_font_label(self):
            if self.available_fonts:
                avail_names = [x[0] for x in self.available_fonts]
                if u"Microsoft YaHei" in avail_names:
                    return u"Microsoft YaHei"
                return avail_names[0]
            return u"Microsoft YaHei"

        def build_default_cfg(self):
            en_key = self.en_lang if self.en_lang else "__default_en__"

            if self.cn_lang and self.fr_lang:
                t_lang, b_lang = self.cn_lang, self.fr_lang
            elif self.cn_lang:
                t_lang, b_lang = self.cn_lang, en_key
            elif self.fr_lang:
                t_lang, b_lang = self.fr_lang, en_key
            else:
                t_lang, b_lang = en_key, "none"

            return {
                "top_lang": t_lang,
                "top_font": u"Microsoft YaHei",
                "top_size": -3,
                "top_bold": True,
                "top_italic": False,
                "bot_lang": b_lang,
                "bot_font": u"Segoe UI",
                "bot_size": -3,
                "bot_bold": False,
                "bot_italic": False,
                "wheel_advance": False,
            }

        def load_or_init_persistent_cfg(self):
            default_cfg = self.build_default_cfg()
            saved = getattr(renpy.game.persistent, "_ub_game_cfg_v8", None)
            if not isinstance(saved, dict):
                saved = getattr(renpy.game.persistent, "_ub_game_cfg_v7", None)
            if isinstance(saved, dict):
                # Non-destructive migration: saved dicts from older versions
                # lack "wheel_advance"; merging over defaults fills it with
                # False instead of discarding the whole saved config.
                merged = dict(default_cfg)
                merged.update(saved)
                valid_langs = set(self.lang_choices)
                if merged.get("top_lang") not in valid_langs:
                    merged["top_lang"] = default_cfg["top_lang"]
                if merged.get("bot_lang") not in valid_langs:
                    merged["bot_lang"] = default_cfg["bot_lang"]
                valid_fonts = set(x[0] for x in self.available_fonts)
                if valid_fonts:
                    if merged.get("top_font") not in valid_fonts:
                        merged["top_font"] = default_cfg["top_font"]
                    if merged.get("bot_font") not in valid_fonts:
                        merged["bot_font"] = default_cfg["bot_font"]
                self.cfg = merged
                self.save_persistent_cfg()
            else:
                self.cfg = default_cfg
                self.save_persistent_cfg()
            # Restore the persisted wheel setting on startup (panel is
            # closed, so the binding must be live, not suspended).
            self._apply_wheel_advance(panel_open=False)

        def _apply_wheel_advance(self, panel_open=False):
            """Map wheel-down (mousedown_5) onto ``dismiss`` only when enabled.

            ``mousedown_5`` stays in ``config.keymap["rollforward"]`` untouched,
            so after rolling back with the wheel, rolling down first rolls
            forward to the latest line and only then dismisses to advance.
            While the settings panel is open the binding is suspended, so
            scrolling a dropdown never advances the background dialogue.
            """
            enabled = bool(self.get_active_cfg().get("wheel_advance", False)) and not panel_open
            try:
                dismiss = config.keymap.get("dismiss")
                if dismiss is None:
                    return
                if enabled:
                    if "mousedown_5" not in dismiss:
                        dismiss.append("mousedown_5")
                        self._wheel_advance_bound = True
                        renpy.clear_keymap_cache()
                elif self._wheel_advance_bound:
                    # Only remove what we added; a pre-existing binding
                    # (if the game ever had one) is left untouched.
                    if "mousedown_5" in dismiss:
                        dismiss.remove("mousedown_5")
                        renpy.clear_keymap_cache()
                    self._wheel_advance_bound = False
            except Exception as e:
                self.log(u"Wheel advance apply err: {}".format(e))

        def toggle_wheel_advance(self):
            self.get_active_cfg()
            self.open_dropdown = None
            self.cfg["wheel_advance"] = not bool(self.cfg.get("wheel_advance", False))
            self.save_persistent_cfg()
            # Panel is still open: keep the binding suspended until close.
            self._apply_wheel_advance(panel_open=True)

        def save_persistent_cfg(self):
            try:
                renpy.game.persistent._ub_game_cfg_v8 = dict(self.cfg)
                renpy.save_persistent()
            except Exception as e:
                self.log(u"Save persistent err: {}".format(e))

        def reset_cfg(self):
            self.open_dropdown = None
            self.cfg = self.build_default_cfg()
            self.save_persistent_cfg()
            # Panel is still open: suspend the (reset-to-False) binding
            # until the panel closes.
            self._apply_wheel_advance(panel_open=True)
            try:
                renpy.restart_interaction()
            except Exception:
                pass

        def close_panel(self):
            self.open_dropdown = None
            self.save_persistent_cfg()
            renpy.hide_screen("_ub_osd_panel")
            # Panel is gone: restore the persisted wheel binding.
            self._apply_wheel_advance(panel_open=False)

        def apply_and_close(self):
            self.close_panel()
            try:
                renpy.restart_interaction()
            except Exception:
                pass

        def toggle_dropdown(self, dd_id):
            if self.open_dropdown == dd_id:
                self.open_dropdown = None
            else:
                self.open_dropdown = dd_id

        def select_lang(self, slot, lang_key):
            self.get_active_cfg()
            self.cfg[slot + "_lang"] = lang_key
            self.open_dropdown = None
            self.save_persistent_cfg()

        def select_font(self, slot, font_label):
            self.get_active_cfg()
            self.cfg[slot + "_font"] = font_label
            self.open_dropdown = None
            self.save_persistent_cfg()

        def step_size(self, slot, delta):
            self.get_active_cfg()
            self.open_dropdown = None
            key = slot + "_size"
            val = int(self.cfg.get(key, -3)) + delta
            val = max(-12, min(12, val))
            self.cfg[key] = val
            self.save_persistent_cfg()

        def toggle_flag(self, slot, flag):
            self.get_active_cfg()
            self.open_dropdown = None
            key = slot + "_" + flag
            self.cfg[key] = not bool(self.cfg.get(key, False))
            self.save_persistent_cfg()

        def get_lang_display(self, key):
            if key == "__default_en__":
                return u"English"
            if key == "none":
                return u"Hidden"
            low = _ub_to_text(key).lower()
            if low in _UB_LANG_NAMES:
                return _UB_LANG_NAMES[low]
            return _ub_to_text(key).replace(u"_", u" ").title()

        # ------------------------------------------------------------------
        # Translation database & script parsing: extracts translated lines
        # from compiled .rpyc / source .rpy files and translator strings.
        # ------------------------------------------------------------------
        def _extract_stmts(self, stmts, target_langs):
            if not stmts:
                return
            for stmt in stmts:
                cls_name = type(stmt).__name__
                if cls_name == "Translate":
                    lang = getattr(stmt, "language", None)
                    if lang in target_langs:
                        tid = getattr(stmt, "identifier", None)
                        if tid:
                            lines = []
                            for child in getattr(stmt, "block", []):
                                if type(child).__name__ == "Say":
                                    w = getattr(child, "what", None)
                                    if w:
                                        lines.append(_ub_to_text(w))
                            if lines:
                                self.dialogue_db[lang][tid] = u"\n".join(lines)
                elif cls_name == "TranslateString":
                    lang = getattr(stmt, "language", None)
                    if lang in target_langs:
                        old_s = getattr(stmt, "old", None)
                        new_s = getattr(stmt, "new", None)
                        if old_s and new_s:
                            self.string_db[lang][_ub_to_text(old_s)] = _ub_to_text(new_s)
                elif cls_name == "Say":
                    if None in target_langs:
                        tid = getattr(stmt, "identifier", None)
                        w = getattr(stmt, "what", None)
                        if tid and w and tid not in self.dialogue_db[None]:
                            self.dialogue_db[None][tid] = _ub_to_text(w)

        def _load_rpyc_stmts(self, fn):
            try:
                f = renpy.loader.load(fn)
                try:
                    raw_data = renpy.game.script.read_rpyc_data(f, 1)
                finally:
                    f.close()

                if raw_data:
                    unpacked = _ub_pickle.loads(raw_data)
                    if isinstance(unpacked, tuple) and len(unpacked) >= 2:
                        return unpacked[1]
                    if isinstance(unpacked, list):
                        return unpacked
            except Exception as e:
                if self.err_count < 3:
                    self.err_count += 1
                    self.log(u"[RPYC Err] {}: {}".format(fn, e))
            return []

        def _parse_rpy_file(self, fn, target_langs):
            try:
                f = renpy.loader.load(fn)
                try:
                    content = f.read().decode("utf-8", "ignore")
                finally:
                    f.close()
            except Exception as e:
                if self.err_count < 3:
                    self.err_count += 1
                    self.log(u"[RPY Err] {}: {}".format(fn, e))
                return

            header_re = _ub_re.compile(r'^\s*translate\s+([a-zA-Z0-9_]+)\s+([a-zA-Z0-9_]+)\s*:')
            quote_re = _ub_re.compile(r'(?<!\\)"((?:\\.|[^"\\])*)"')
            old_re = _ub_re.compile(r'^\s*old\s+"((?:\\.|[^"\\])*)"')
            new_re = _ub_re.compile(r'^\s*new\s+"((?:\\.|[^"\\])*)"')

            cur_lang = None
            cur_tid = None
            is_strings = False
            pending_old = None
            say_buf = []

            def flush_say():
                if cur_lang in target_langs and cur_tid and say_buf:
                    self.dialogue_db[cur_lang][cur_tid] = u"\n".join(say_buf)

            for raw_line in content.splitlines():
                line = raw_line.strip()
                if not line or line.startswith(u"#"):
                    continue

                m_head = header_re.match(raw_line)
                if m_head:
                    flush_say()
                    say_buf = []
                    pending_old = None
                    cur_lang = m_head.group(1)
                    blk_name = m_head.group(2)
                    if blk_name == u"strings":
                        is_strings = True
                        cur_tid = None
                    else:
                        is_strings = False
                        cur_tid = blk_name
                    continue

                if cur_lang not in target_langs:
                    continue

                if is_strings:
                    m_old = old_re.match(raw_line)
                    if m_old:
                        pending_old = _ub_unescape_renpy(m_old.group(1))
                        continue
                    m_new = new_re.match(raw_line)
                    if m_new and pending_old is not None:
                        self.string_db[cur_lang][pending_old] = _ub_unescape_renpy(m_new.group(1))
                        pending_old = None
                elif cur_tid:
                    matches = quote_re.findall(line)
                    if matches and not line.startswith((u"voice ", u"play ", u"stop ", u"sound ")):
                        say_buf.append(_ub_unescape_renpy(matches[-1]))

            flush_say()

        def init_all(self):
            """Scan fonts, detect installed languages and build the translation DB."""
            self.log(u"=== Bilingual OSD v{} Log Start ===".format(_UB_VERSION))
            self.scan_system_fonts()

            langs = set()
            translator = getattr(renpy.game.script, "translator", None)
            if translator:
                if hasattr(translator, "languages"):
                    langs.update(translator.languages)
                if hasattr(translator, "strings"):
                    langs.update(translator.strings.keys())

            try:
                for fn in renpy.list_files():
                    if fn.lower().startswith("tl/"):
                        parts = fn.split("/")
                        if len(parts) >= 3 and parts[1].lower() != "none":
                            langs.add(parts[1])
            except Exception:
                pass

            filtered_langs = []
            for l in sorted([_ub_to_text(x) for x in langs if x]):
                low = l.lower()
                if any(ex in low for ex in _UB_EXCLUDED_LANGS):
                    self.log(u"Excluded complex script language: {}".format(l))
                    continue
                filtered_langs.append(l)

            cn_list = []
            en_candidates = []
            for l in filtered_langs:
                low = l.lower()
                if any(k in low for k in ("schin", "chin", "zh", "cn", u"中文", u"汉", u"简")):
                    cn_list.append(l)
                elif not self.fr_lang and any(k in low for k in ("fren", "fran", "fr")):
                    self.fr_lang = l
                elif any(k in low for k in ("engl", "en", "templ")):
                    en_candidates.append(l)

            if cn_list:
                cn_list.sort(key=lambda x: (0 if "s" in x.lower() or "chin" == x.lower() else 1, len(x)))
                self.cn_lang = cn_list[0]

            if en_candidates:
                en_candidates.sort(key=lambda x: (0 if "engl" in x.lower() else 1, len(x)))
                self.en_lang = en_candidates[0]

            self.has_any_translation = len(filtered_langs) > 0
            if not self.has_any_translation:
                self.log(u"Only default language detected, patch inactive.")
                return

            target_langs = set([None])
            for l in filtered_langs:
                target_langs.add(l)

            for l in target_langs:
                self.dialogue_db[l] = {}
                self.string_db[l] = {}

            all_files = renpy.list_files()
            rpyc_set = set(fn.lower() for fn in all_files if fn.lower().endswith(".rpyc"))

            for fn in all_files:
                fn_low = fn.lower()
                if fn_low.startswith("tl/"):
                    parts = fn.split("/")
                    if len(parts) >= 3 and parts[1] in target_langs:
                        if fn_low.endswith(".rpyc"):
                            stmts = self._load_rpyc_stmts(fn)
                            self._extract_stmts(stmts, target_langs)
                        elif fn_low.endswith(".rpy"):
                            if (fn_low + "c") not in rpyc_set:
                                self._parse_rpy_file(fn, target_langs)

            self._extract_stmts(getattr(renpy.game.script, "all_stmts", []), target_langs)

            if translator and hasattr(translator, "strings"):
                for l in target_langs:
                    if l is None:
                        continue
                    sobj = translator.strings.get(l)
                    tdict = getattr(sobj, "translations", None) if sobj else None
                    if isinstance(tdict, dict):
                        for k, v in tdict.items():
                            self.string_db[l][_ub_to_text(k)] = _ub_to_text(v)

            self.lang_choices = []
            seen_labels = set()

            def _add_choice(key):
                lbl = self.get_lang_display(key)
                if lbl not in seen_labels:
                    seen_labels.add(lbl)
                    self.lang_choices.append(key)

            if self.cn_lang:
                _add_choice(self.cn_lang)
            if self.fr_lang:
                _add_choice(self.fr_lang)
            if self.en_lang:
                _add_choice(self.en_lang)
            else:
                _add_choice("__default_en__")

            for l in filtered_langs:
                if l.lower() == "template":
                    continue
                if len(self.dialogue_db.get(l, {})) == 0 and len(self.string_db.get(l, {})) < 150:
                    self.log(u"Skipped empty language pack: {}".format(l))
                    continue
                _add_choice(l)

            self.lang_choices.append("none")

            self.load_or_init_persistent_cfg()
            self.log(u"Detected Langs: {} (en_lang={}) | Screen: {}x{} (scale={:.3f}) | Cfg: {}".format(
                self.lang_choices, self.en_lang,
                getattr(renpy.config, "screen_width", 0),
                getattr(renpy.config, "screen_height", 0),
                _ub_ui_scale(), self.cfg))

            for l in filtered_langs:
                self.log(u"DB [{}]: dialogue={}, strings={}".format(
                    l, len(self.dialogue_db[l]), len(self.string_db[l])))

        # ------------------------------------------------------------------
        # Text formatting: lookup, quote handling and dual-line rendering.
        # ------------------------------------------------------------------
        def lookup_lang_key(self, key, tid, raw_what):
            if not key or key == "none":
                return u""
            if key == "__default_en__":
                res = self.dialogue_db.get(None, {}).get(tid, u"")
                if not res and "template" in self.dialogue_db:
                    res = self.dialogue_db["template"].get(tid, u"")
                return res if res else raw_what

            res = self.dialogue_db.get(key, {}).get(tid, u"")
            if not res:
                res = self.string_db.get(key, {}).get(raw_what, u"")
            if not res and key == self.en_lang:
                res = self.dialogue_db.get(None, {}).get(tid, u"")
                if not res and "template" in self.dialogue_db:
                    res = self.dialogue_db["template"].get(tid, u"")
                if not res:
                    res = raw_what
            return res

        def style_line(self, text, slot, prefix=u"", suffix=u""):
            if not text:
                return u""
            cfg = self.get_active_cfg()
            font_label = cfg.get(slot + "_font")
            is_bold = bool(cfg.get(slot + "_bold"))
            is_italic = bool(cfg.get(slot + "_italic"))

            font_rel, need_faux_b, need_faux_i = self.resolve_font_variant(font_label, is_bold, is_italic)

            # Only strip original {font} tags when a replacement font was
            # resolved; otherwise keep the original text untouched.
            inner = _ub_re.sub(r'\{/?font(?:=[^}]*)?\}', u"", text) if font_rel else text
            if need_faux_b:
                inner = u"{b}" + inner + u"{/b}"
            if need_faux_i:
                inner = u"{i}" + inner + u"{/i}"

            # Auto-close unclosed custom effect tags before wrapping with
            # the outer {font=...}...{/font}: otherwise Ren'Py swallows
            # {/font} into the custom tag's contents, crashing add_tags
            # with KeyError: 'font'. Append missing closers in reverse
            # (last-opened first) order.
            _custom_tags = (u"sc", u"bt", u"jitter", u"rotat", u"wave", u"fade",
                            u"bounce", u"shake", u"pulse", u"explode",
                            u"typewriter", u"glitch", u"rainbow")
            _open_order = []
            for _m in _ub_re.finditer(r'\{([a-zA-Z_][a-zA-Z0-9_]*)(?:=[^}]*)?\}', inner):
                _name = _m.group(1)
                if _name in _custom_tags and _name not in _open_order:
                    _open_order.append(_name)
            _missing = []
            for _name in reversed(_open_order):
                _opens = sum(1 for _m in _ub_re.finditer(r'\{' + _ub_re.escape(_name) + r'(?:=[^}]*)?\}', inner))
                _closes = inner.count(u"{/" + _name + u"}")
                _missing.extend([u"{/" + _name + u"}"] * max(0, _opens - _closes))
            if _missing:
                inner = inner + u"".join(_missing)

            if font_rel:
                inner = u"{font=" + font_rel + u"}" + inner + u"{/font}"

            out = prefix + inner + suffix

            sz = int(cfg.get(slot + "_size", 0))
            if sz > 0:
                out = u"{size=+" + _ub_text_type(sz) + u"}" + out + u"{/size}"
            elif sz < 0:
                out = u"{size=" + _ub_text_type(sz) + u"}" + out + u"{/size}"

            return out

        def _extract_speaker_quotes(self, who):
            if who is None:
                return u"", u""
            try:
                p = _ub_to_text(getattr(who, "what_prefix", u""))
                s = _ub_to_text(getattr(who, "what_suffix", u""))
                return p, s
            except Exception:
                return u"", u""

        def _strip_outer_quotes(self, text, prefix, suffix):
            t = text.strip()
            if prefix and suffix and t.startswith(prefix) and t.endswith(suffix) and len(t) >= len(prefix) + len(suffix):
                return t[len(prefix):len(t) - len(suffix)].strip()
            pairs = [(u'"', u'"'), (u'“', u'”'), (u'«', u'»')]
            for lp, rp in pairs:
                if t.startswith(lp) and t.endswith(rp) and len(t) >= len(lp) + len(rp):
                    return t[len(lp):len(t) - len(rp)].strip()
            return t

        def _strip_fx_tags(self, text):
            """Strip non-standard effect tags ({sc}, {jitter}, ...), keeping
            only {font}, {size}, {b} and {i} (and their closers)."""
            if not text or u"{" not in text:
                return text
            def _keep(m):
                name = m.group(1).lstrip(u"/").split(u"=", 1)[0].strip()
                return m.group(0) if name in (u"font", u"size", u"b", u"i") else u""
            try:
                return _ub_re.sub(r'\{([^}]*)\}', _keep, text)
            except Exception:
                return text

        def _expand_interpolations(self, text):
            """Expand any [var] interpolation (generic, no hard-coded names)
            after sanitizing, so char-set / quota stats match the text
            actually rendered. Falls back to the original on failure."""
            if not text or u"[" not in text:
                return text
            try:
                return _ub_to_text(renpy.substitutions.substitute(self._sanitize_interpolations(text))[0])
            except Exception:
                return text

        def format_pair(self, tid, raw_what, prefix=u"", suffix=u"", strip_fx=False):
            """Render the original line plus its translation as styled dual lines."""
            cfg = self.get_active_cfg()
            top_key = cfg.get("top_lang", "none")
            bot_key = cfg.get("bot_lang", "none")

            t1 = self.lookup_lang_key(top_key, tid, raw_what).strip()
            t2 = self.lookup_lang_key(bot_key, tid, raw_what).strip()

            en_key = self.en_lang if self.en_lang else "__default_en__"
            if not t1 and self.fr_lang and top_key == self.fr_lang and bot_key != en_key:
                t1 = self.lookup_lang_key(en_key, tid, raw_what).strip()
            if not t2 and self.fr_lang and bot_key == self.fr_lang and top_key != en_key:
                t2 = self.lookup_lang_key(en_key, tid, raw_what).strip()

            if not prefix and not suffix:
                for lp, rp in [(u'"', u'"'), (u'“', u'”')]:
                    if raw_what.strip().startswith(lp) and raw_what.strip().endswith(rp):
                        prefix, suffix = lp, rp
                        break

            t1_clean = self._strip_outer_quotes(t1, prefix, suffix) if t1 else u""
            t2_clean = self._strip_outer_quotes(t2, prefix, suffix) if t2 else u""
            if strip_fx:
                t1_clean = self._strip_fx_tags(t1_clean)
                t2_clean = self._strip_fx_tags(t2_clean)
            else:
                # Record tag-stripped plain char sets for both lines and
                # the top-line effect quota template, using interpolation-
                # expanded text so [var] values (any name, any player
                # name) match the rendered single chars exactly.
                _ub_t1_exp = self._expand_interpolations(t1_clean)
                _ub_t2_exp = self._expand_interpolations(t2_clean)
                self._top_plain_chars = set(_ub_re.sub(r'\{[^}]*\}', u"", _ub_t1_exp))
                self._bot_plain_chars = set(_ub_re.sub(r'\{[^}]*\}', u"", _ub_t2_exp))
                _ub_quota = 0
                for _ub_m in _ub_re.finditer(r'\{([^}]+)\}(.*?)\{/([^}]+)\}', _ub_t1_exp):
                    _ub_open = _ub_m.group(1).split(u"=", 1)[0].strip()
                    _ub_close = _ub_m.group(3).split(u"=", 1)[0].strip()
                    if _ub_open in (u"font", u"size", u"b", u"i") or _ub_open != _ub_close:
                        continue
                    _ub_quota += len(_ub_re.sub(r'\{[^}]*\}', u"", _ub_m.group(2)))
                self._top_fx_quota_init = _ub_quota
                self._top_fx_quota = self._top_fx_quota_init

            styled_lines = []
            if t1_clean:
                styled_lines.append(self.style_line(t1_clean, "top", prefix, suffix))
            if t2_clean and t2_clean != t1_clean:
                styled_lines.append(self.style_line(t2_clean, "bot", prefix, suffix))

            if not styled_lines:
                return prefix + (self._strip_fx_tags(raw_what) if strip_fx else raw_what) + suffix
            return u"\n".join(styled_lines)

        def _sanitize_interpolations(self, text):
            """Escape any [expr] interpolation that would fail in renpy.store."""
            if not text or u"[" not in text:
                return text

            store_dict = getattr(renpy.store, "__dict__", {})
            pattern = _ub_re.compile(r'(?<!\[)\[([^\[\]\n]+)\](?!\])')

            # Provide the real builtins module as eval globals so
            # legitimate built-in calls (len(), str(), ...) are not
            # mistaken for invalid interpolations. _ub_builtins is
            # builtins on Py3 and __builtin__ on Py2.
            _ub_eval_globals = {"__builtins__": _ub_builtins}

            def _repl(m):
                raw_expr = m.group(1)
                expr = raw_expr.split(u"!")[0].strip()
                if not expr:
                    return u"[[" + raw_expr + u"]]"
                try:
                    renpy.python.py_eval(expr, _ub_eval_globals, store_dict)
                    return m.group(0)
                except Exception:
                    return u"[[" + raw_expr + u"]]"

            try:
                return pattern.sub(_repl, text)
            except Exception:
                return text

        def build_text(self, who, what):
            """Main entry hooked into say(): returns bilingual text, or the original."""
            if not self.has_any_translation or not isinstance(what, _ub_string_types):
                return what

            try:
                raw_what = _ub_to_text(what)
                tid = self.current_say_tid
                if not tid:
                    # Fallback: read the translate identifier off the active context.
                    # Wrapped in try/except because context() may fail during rollback.
                    try:
                        tid = getattr(renpy.game.context(), "translate_identifier", None)
                    except Exception:
                        tid = None

                prefix, suffix = self._extract_speaker_quotes(who)

                self.last_preview_tid = tid
                self.last_preview_raw = raw_what
                self.last_preview_prefix = prefix
                self.last_preview_suffix = suffix

                final_text = self._sanitize_interpolations(
                    self.format_pair(tid, raw_what, prefix, suffix)
                )

                if self.say_count < 5:
                    self.say_count += 1
                    self.log(u"[Say #{}] tid={} | quote=({},{}) | out={}".format(
                        self.say_count, tid, prefix, suffix, final_text.replace(u"\n", u" / ")))

                return final_text
            except Exception:
                # Never break dialogue: fall back to the original text.
                return what


        def get_preview_text(self):
            cfg = self.get_active_cfg()
            if self.last_preview_tid or self.last_preview_raw:
                return self.format_pair(
                    self.last_preview_tid,
                    self.last_preview_raw,
                    self.last_preview_prefix,
                    self.last_preview_suffix,
                    strip_fx=True
                )

            samples = {
                "cn": u"这是一段实时双语排版预览文本。",
                "fr": u"Ceci est un aperçu en temps réel du texte bilingue.",
                "en": u"This is a real-time preview of the bilingual subtitle.",
            }
            def _sample_for(key):
                if not key or key == "none":
                    return u""
                if self.cn_lang and key == self.cn_lang:
                    return samples["cn"]
                if self.fr_lang and key == self.fr_lang:
                    return samples["fr"]
                return samples["en"]

            top_key = cfg.get("top_lang", "none")
            bot_key = cfg.get("bot_lang", "none")
            lines = []
            s1 = _sample_for(top_key)
            s2 = _sample_for(bot_key)
            if s1:
                lines.append(self.style_line(s1, "top", u'"', u'"'))
            if s2 and bot_key != top_key:
                lines.append(self.style_line(s2, "bot", u'"', u'"'))
            return u"\n".join(lines) if lines else u"(All Subtitles Hidden)"

        def hook(self, obj, name):
            """Monkey-patch decorator: wraps obj.name, keeping the original for unhook()."""
            if not hasattr(obj, name):
                return lambda f: f
            orig = getattr(obj, name)
            self.hooked.append((obj, name, orig))

            def decorator(func):
                def wrapper(*args, **kwargs):
                    return func(orig, *args, **kwargs)
                setattr(obj, name, wrapper)
                return wrapper
            return decorator

        def unhook(self):
            """Restore every patched method to its original implementation."""
            while self.hooked:
                obj, name, orig = self.hooked.pop()
                setattr(obj, name, orig)

    # Zero-save-pollution bootstrap: the controller class and its singleton must
    # never live in the game store, or Ren'Py's save/rollback snapshots would try
    # to pickle patch objects and fail to unpickle them once the MOD is removed.
    # Instantiate in this local scope, park the instance on the engine namespace
    # (renpy._ub_osd) and drop both local names so nothing patch-related survives
    # in the store. All later references go through renpy._ub_osd.
    _ub_boot_instance = UniversalBilingualOSD()
    renpy._ub_osd = _ub_boot_instance
    del UniversalBilingualOSD
    del _ub_boot_instance

    _UB_UI_FONT = None

# Resolution-normalized styles isolated from per-game global style overrides
style _ub_panel_text is default:
    line_spacing 2
    outlines []
    drop_shadow None

style _ub_panel_button is default:
    padding (0, 0)
    margin (0, 0)

style _ub_panel_frame is default:
    padding (0, 0)
    margin (0, 0)

# ----------------------------------------------------------------------
# UI layer: global hotkey listener + resolution-adaptive settings panel.
# ----------------------------------------------------------------------
screen _ub_hotkey_listener():
    zorder 990
    if renpy._ub_osd.has_any_translation:
        key "K_HOME" action [SetField(renpy._ub_osd, "open_dropdown", None), ToggleScreen("_ub_osd_panel")]

# Resolution-Adaptive Fixed Overlay Dropdowns (Normalized against 1080p)
screen _ub_osd_panel():
    zorder 1000
    modal True

    key "K_HOME" action Function(renpy._ub_osd.close_panel)
    key "K_ESCAPE" action Function(renpy._ub_osd.close_panel)

    python:
        _ub_cur = renpy._ub_osd.get_active_cfg()
        # Suspend the wheel-down binding while the panel is displayed, so
        # wheel scrolling (dropdowns) never advances background dialogue.
        # Restored by close_panel() once the panel is hidden.
        renpy._ub_osd._apply_wheel_advance(panel_open=True)
        _ub_preview_str = renpy._ub_osd.get_preview_text()
        _ub_top_lang_str = renpy._ub_osd.get_lang_display(_ub_cur["top_lang"])
        _ub_bot_lang_str = renpy._ub_osd.get_lang_display(_ub_cur["bot_lang"])
        _ub_top_font_str = _ub_cur["top_font"]
        _ub_bot_font_str = _ub_cur["bot_font"]
        _ub_top_sz_str = u"{:+d}".format(int(_ub_cur["top_size"]))
        _ub_bot_sz_str = u"{:+d}".format(int(_ub_cur["bot_size"]))
        _ub_wheel_on = bool(_ub_cur.get("wheel_advance", False))

        _s = _ub_px

        _w_panel = _s(680)
        _pad_x = _s(24)
        _pad_y = _s(20)
        _sp_main = _s(16)
        _h_preview = _s(90)
        _pad_card_x = _s(14)
        _pad_card_y = _s(12)
        _sp_card = _s(10)
        _sp_row = _s(12)
        _sp_row2 = _s(14)
        _w_lbl_lang = _s(82)
        _w_lbl_font = _s(46)
        _w_btn_lang = _s(205)
        _w_btn_font = _s(195)
        _h_btn = _s(34)
        _h_dd_item = _s(32)
        _h_dd_max = _s(192)
        _sz_title = _s(20)
        _sz_preview = _s(22)
        _sz_card_title = _s(16)
        _sz_lbl = _s(16)
        _sz_btn = _s(15)
        _sz_arrow = _s(14)

        # Exact relative positions inside the centered frame's fit_first fixed container.
        # The -_s(3) / -_s(10) tweaks optically align dropdown edges with the button text.
        _dd_x_lang = _pad_card_x + _w_lbl_lang + _sp_row - _s(3)
        _dd_x_font = _pad_card_x + _w_lbl_lang + _sp_row - _s(10) + _w_btn_lang + _sp_row + _w_lbl_font + _sp_row
        _dd_y_top = _s(28) + _sp_main + _h_preview + _sp_main + _pad_card_y + _s(22) + _sp_card + _h_btn
        _dd_y_bot = _dd_y_top + _sp_card + _h_btn + _pad_card_y + _sp_main + _pad_card_y + _s(22) + _sp_card + _h_btn

    # Fullscreen backdrop dismiss
    button:
        style "_ub_panel_button"
        xfill True
        yfill True
        background "#00000080"
        action Function(renpy._ub_osd.close_panel)

    # Centered Main Window (Auto-height & 100% centered on any resolution)
    frame:
        style "_ub_panel_frame"
        xalign 0.5
        yalign 0.5
        xsize _w_panel
        padding (_pad_x, _pad_y)
        background "#181A1F"

        fixed:
            fit_first True

            vbox:
                spacing _sp_main

                # Header
                hbox:
                    xfill True
                    ysize _s(28)
                    text u"Bilingual Subtitle Settings (Press Home to Toggle)":
                        style "_ub_panel_text"
                        size _sz_title
                        bold True
                        color "#FFFFFF"
                        yalign 0.5
                        if _UB_UI_FONT:
                            font _UB_UI_FONT

                # Live Preview Box
                frame:
                    style "_ub_panel_frame"
                    xfill True
                    ysize _h_preview
                    padding (_pad_card_x, _pad_card_y)
                    background "#101216"
                    text "[_ub_preview_str]":
                        style "_ub_panel_text"
                        size _sz_preview
                        color "#F0F0F0"

                # Top Line Controls
                frame:
                    style "_ub_panel_frame"
                    xfill True
                    padding (_pad_card_x, _pad_card_y)
                    background "#22252C"
                    vbox:
                        spacing _sp_card
                        text u"Top Line (Primary)":
                            style "_ub_panel_text"
                            ysize _s(22)
                            size _sz_card_title
                            bold True
                            color "#66B2FF"
                            if _UB_UI_FONT:
                                font _UB_UI_FONT

                        hbox:
                            spacing _sp_row
                            text u"Language:":
                                style "_ub_panel_text"
                                xsize _w_lbl_lang
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT

                            button:
                                style "_ub_panel_button"
                                xsize _w_btn_lang
                                ysize _h_btn
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                action Function(renpy._ub_osd.toggle_dropdown, "top_lang")
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text "[_ub_top_lang_str]":
                                        style "_ub_panel_text"
                                        size _sz_btn
                                        color "#FFFFFF"
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT
                                    text u"v":
                                        style "_ub_panel_text"
                                        size _sz_arrow
                                        bold True
                                        color "#CCCCCC"
                                        xalign 1.0
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT

                            text u"Font:":
                                style "_ub_panel_text"
                                xsize _w_lbl_font
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT

                            button:
                                style "_ub_panel_button"
                                xsize _w_btn_font
                                ysize _h_btn
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                action Function(renpy._ub_osd.toggle_dropdown, "top_font")
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text "[_ub_top_font_str]":
                                        style "_ub_panel_text"
                                        size _sz_btn
                                        color "#FFFFFF"
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT
                                    text u"v":
                                        style "_ub_panel_text"
                                        size _sz_arrow
                                        bold True
                                        color "#CCCCCC"
                                        xalign 1.0
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT

                        hbox:
                            ysize _h_btn
                            spacing _sp_row2
                            text u"Size Offset:":
                                style "_ub_panel_text"
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT
                            textbutton u" - ":
                                style "_ub_panel_button"
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_color "#FFFFFF"
                                action Function(renpy._ub_osd.step_size, "top", -1)
                            text "[_ub_top_sz_str]":
                                style "_ub_panel_text"
                                yalign 0.5
                                xminimum _s(44)
                                size _sz_lbl
                                color "#FFFFFF"
                            textbutton u" + ":
                                style "_ub_panel_button"
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_color "#FFFFFF"
                                action Function(renpy._ub_osd.step_size, "top", 1)

                            textbutton u"Bold":
                                style "_ub_panel_button"
                                padding (_s(14), _s(4))
                                background ("#2B5B84" if _ub_cur["top_bold"] else "#323640")
                                hover_background "#3B75A8"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_bold True
                                text_color "#FFFFFF"
                                if _UB_UI_FONT:
                                    text_font _UB_UI_FONT
                                action Function(renpy._ub_osd.toggle_flag, "top", "bold")

                            textbutton u"Italic":
                                style "_ub_panel_button"
                                padding (_s(14), _s(4))
                                background ("#2B5B84" if _ub_cur["top_italic"] else "#323640")
                                hover_background "#3B75A8"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_italic True
                                text_color "#FFFFFF"
                                if _UB_UI_FONT:
                                    text_font _UB_UI_FONT
                                action Function(renpy._ub_osd.toggle_flag, "top", "italic")

                # Bottom Line Controls
                frame:
                    style "_ub_panel_frame"
                    xfill True
                    padding (_pad_card_x, _pad_card_y)
                    background "#22252C"
                    vbox:
                        spacing _sp_card
                        text u"Bottom Line (Secondary)":
                            style "_ub_panel_text"
                            ysize _s(22)
                            size _sz_card_title
                            bold True
                            color "#FFCC66"
                            if _UB_UI_FONT:
                                font _UB_UI_FONT

                        hbox:
                            spacing _sp_row
                            text u"Language:":
                                style "_ub_panel_text"
                                xsize _w_lbl_lang
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT

                            button:
                                style "_ub_panel_button"
                                xsize _w_btn_lang
                                ysize _h_btn
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                action Function(renpy._ub_osd.toggle_dropdown, "bot_lang")
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text "[_ub_bot_lang_str]":
                                        style "_ub_panel_text"
                                        size _sz_btn
                                        color "#FFFFFF"
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT
                                    text u"v":
                                        style "_ub_panel_text"
                                        size _sz_arrow
                                        bold True
                                        color "#CCCCCC"
                                        xalign 1.0
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT

                            text u"Font:":
                                style "_ub_panel_text"
                                xsize _w_lbl_font
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT

                            button:
                                style "_ub_panel_button"
                                xsize _w_btn_font
                                ysize _h_btn
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                action Function(renpy._ub_osd.toggle_dropdown, "bot_font")
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text "[_ub_bot_font_str]":
                                        style "_ub_panel_text"
                                        size _sz_btn
                                        color "#FFFFFF"
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT
                                    text u"v":
                                        style "_ub_panel_text"
                                        size _sz_arrow
                                        bold True
                                        color "#CCCCCC"
                                        xalign 1.0
                                        yalign 0.5
                                        if _UB_UI_FONT:
                                            font _UB_UI_FONT

                        hbox:
                            ysize _h_btn
                            spacing _sp_row2
                            text u"Size Offset:":
                                style "_ub_panel_text"
                                yalign 0.5
                                size _sz_lbl
                                color "#CCCCCC"
                                if _UB_UI_FONT:
                                    font _UB_UI_FONT
                            textbutton u" - ":
                                style "_ub_panel_button"
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_color "#FFFFFF"
                                action Function(renpy._ub_osd.step_size, "bot", -1)
                            text "[_ub_bot_sz_str]":
                                style "_ub_panel_text"
                                yalign 0.5
                                xminimum _s(44)
                                size _sz_lbl
                                color "#FFFFFF"
                            textbutton u" + ":
                                style "_ub_panel_button"
                                padding (_s(10), _s(4))
                                background "#323640"
                                hover_background "#424854"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_color "#FFFFFF"
                                action Function(renpy._ub_osd.step_size, "bot", 1)

                            textbutton u"Bold":
                                style "_ub_panel_button"
                                padding (_s(14), _s(4))
                                background ("#7A5821" if _ub_cur["bot_bold"] else "#323640")
                                hover_background "#9C712B"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_bold True
                                text_color "#FFFFFF"
                                if _UB_UI_FONT:
                                    text_font _UB_UI_FONT
                                action Function(renpy._ub_osd.toggle_flag, "bot", "bold")

                            textbutton u"Italic":
                                style "_ub_panel_button"
                                padding (_s(14), _s(4))
                                background ("#7A5821" if _ub_cur["bot_italic"] else "#323640")
                                hover_background "#9C712B"
                                text_style "_ub_panel_text"
                                text_size _sz_lbl
                                text_italic True
                                text_color "#FFFFFF"
                                if _UB_UI_FONT:
                                    text_font _UB_UI_FONT
                                action Function(renpy._ub_osd.toggle_flag, "bot", "italic")

                # Global: Wheel Down Advance segmented switch (pure code, no
                # images). Card matching the Top/Bottom cards above: same
                # fill width, background and inner padding. The track sits
                # at the right; either half toggles the setting.
                frame:
                    style "_ub_panel_frame"
                    xfill True
                    padding (_pad_card_x, _pad_card_y)
                    background "#22252C"
                    hbox:
                        xfill True
                        text u"Wheel Down Advance:":
                            style "_ub_panel_text"
                            xalign 0.0
                            yalign 0.5
                            size _sz_lbl
                            color "#CCCCCC"
                            if _UB_UI_FONT:
                                font _UB_UI_FONT
                        frame:
                            style "_ub_panel_frame"
                            xalign 1.0
                            yalign 0.5
                            padding (_s(3), _s(3))
                            background "#14161A"
                            hbox:
                                spacing _s(2)
                                textbutton u"OFF":
                                    style "_ub_panel_button"
                                    xsize _s(48)
                                    ysize _s(28)
                                    padding (_s(4), _s(2))
                                    background ("#4A505E" if not _ub_wheel_on else None)
                                    hover_background "#4A505E"
                                    text_style "_ub_panel_text"
                                    text_size _sz_lbl
                                    text_bold (not _ub_wheel_on)
                                    text_color ("#FFFFFF" if not _ub_wheel_on else "#707684")
                                    if _UB_UI_FONT:
                                        text_font _UB_UI_FONT
                                    action Function(renpy._ub_osd.toggle_wheel_advance)
                                textbutton u"ON":
                                    style "_ub_panel_button"
                                    xsize _s(48)
                                    ysize _s(28)
                                    padding (_s(4), _s(2))
                                    background ("#0078D7" if _ub_wheel_on else None)
                                    hover_background "#0078D7"
                                    text_style "_ub_panel_text"
                                    text_size _sz_lbl
                                    text_bold _ub_wheel_on
                                    text_color ("#FFFFFF" if _ub_wheel_on else "#707684")
                                    if _UB_UI_FONT:
                                        text_font _UB_UI_FONT
                                    action Function(renpy._ub_osd.toggle_wheel_advance)

                # Footer: Reset Default on Left, Apply (Close) on Right
                hbox:
                    xfill True
                    textbutton u"Reset Default":
                        style "_ub_panel_button"
                        xalign 0.0
                        padding (_s(14), _s(6))
                        background "#323640"
                        hover_background "#424854"
                        text_style "_ub_panel_text"
                        text_size _sz_btn
                        text_color "#FFFFFF"
                        if _UB_UI_FONT:
                            text_font _UB_UI_FONT
                        action Function(renpy._ub_osd.reset_cfg)

                    textbutton u"Apply":
                        style "_ub_panel_button"
                        xalign 1.0
                        padding (_s(22), _s(6))
                        background "#0078D7"
                        hover_background "#198CE6"
                        text_style "_ub_panel_text"
                        text_size _sz_btn
                        text_bold True
                        text_color "#FFFFFF"
                        if _UB_UI_FONT:
                            text_font _UB_UI_FONT
                        action Function(renpy._ub_osd.apply_and_close)

            # Topmost Dropdown Overlays (Rendered after vbox inside fit_first fixed)
            if renpy._ub_osd.open_dropdown == "top_lang":
                frame:
                    style "_ub_panel_frame"
                    xpos _dd_x_lang
                    ypos _dd_y_top
                    xsize _w_btn_lang
                    padding (1, 1)
                    background "#6E7681"
                    frame:
                        style "_ub_panel_frame"
                        xfill True
                        padding (0, 2)
                        background "#1C1F26"
                        viewport:
                            xsize (_w_btn_lang - 2)
                            ysize min(_h_dd_max, len(renpy._ub_osd.lang_choices) * _h_dd_item)
                            scrollbars "vertical"
                            mousewheel True
                            vscrollbar_xsize max(4, _s(6))
                            vscrollbar_base_bar "#2A2E38"
                            vscrollbar_thumb "#6E7681"
                            vbox:
                                spacing 0
                                for l_key in renpy._ub_osd.lang_choices:
                                    $ _dd_lbl = renpy._ub_osd.get_lang_display(l_key)
                                    textbutton "[_dd_lbl]":
                                        style "_ub_panel_button"
                                        xfill True
                                        ysize _h_dd_item
                                        padding (_s(10), _s(4))
                                        background ("#0078D7" if _ub_cur["top_lang"] == l_key else "#1C1F26")
                                        hover_background "#2B5B84"
                                        text_style "_ub_panel_text"
                                        text_size _sz_btn
                                        text_color "#FFFFFF"
                                        if _UB_UI_FONT:
                                            text_font _UB_UI_FONT
                                        action Function(renpy._ub_osd.select_lang, "top", l_key)

            elif renpy._ub_osd.open_dropdown == "top_font":
                frame:
                    style "_ub_panel_frame"
                    xpos _dd_x_font
                    ypos _dd_y_top
                    xsize _w_btn_font
                    padding (1, 1)
                    background "#6E7681"
                    frame:
                        style "_ub_panel_frame"
                        xfill True
                        padding (0, 2)
                        background "#1C1F26"
                        viewport:
                            xsize (_w_btn_font - 2)
                            ysize min(_h_dd_max, len(renpy._ub_osd.available_fonts) * _h_dd_item)
                            scrollbars "vertical"
                            mousewheel True
                            vscrollbar_xsize max(4, _s(6))
                            vscrollbar_base_bar "#2A2E38"
                            vscrollbar_thumb "#6E7681"
                            vbox:
                                spacing 0
                                for f_label, _ub_f_vars in renpy._ub_osd.available_fonts:
                                    textbutton "[f_label]":
                                        style "_ub_panel_button"
                                        xfill True
                                        ysize _h_dd_item
                                        padding (_s(10), _s(4))
                                        background ("#0078D7" if _ub_cur["top_font"] == f_label else "#1C1F26")
                                        hover_background "#2B5B84"
                                        text_style "_ub_panel_text"
                                        text_size _sz_btn
                                        text_color "#FFFFFF"
                                        if _UB_UI_FONT:
                                            text_font _UB_UI_FONT
                                        action Function(renpy._ub_osd.select_font, "top", f_label)

            elif renpy._ub_osd.open_dropdown == "bot_lang":
                frame:
                    style "_ub_panel_frame"
                    xpos _dd_x_lang
                    ypos _dd_y_bot
                    xsize _w_btn_lang
                    padding (1, 1)
                    background "#6E7681"
                    frame:
                        style "_ub_panel_frame"
                        xfill True
                        padding (0, 2)
                        background "#1C1F26"
                        viewport:
                            xsize (_w_btn_lang - 2)
                            ysize min(_h_dd_max, len(renpy._ub_osd.lang_choices) * _h_dd_item)
                            scrollbars "vertical"
                            mousewheel True
                            vscrollbar_xsize max(4, _s(6))
                            vscrollbar_base_bar "#2A2E38"
                            vscrollbar_thumb "#6E7681"
                            vbox:
                                spacing 0
                                for l_key in renpy._ub_osd.lang_choices:
                                    $ _dd_lbl = renpy._ub_osd.get_lang_display(l_key)
                                    textbutton "[_dd_lbl]":
                                        style "_ub_panel_button"
                                        xfill True
                                        ysize _h_dd_item
                                        padding (_s(10), _s(4))
                                        background ("#0078D7" if _ub_cur["bot_lang"] == l_key else "#1C1F26")
                                        hover_background "#2B5B84"
                                        text_style "_ub_panel_text"
                                        text_size _sz_btn
                                        text_color "#FFFFFF"
                                        if _UB_UI_FONT:
                                            text_font _UB_UI_FONT
                                        action Function(renpy._ub_osd.select_lang, "bot", l_key)

            elif renpy._ub_osd.open_dropdown == "bot_font":
                frame:
                    style "_ub_panel_frame"
                    xpos _dd_x_font
                    ypos _dd_y_bot
                    xsize _w_btn_font
                    padding (1, 1)
                    background "#6E7681"
                    frame:
                        style "_ub_panel_frame"
                        xfill True
                        padding (0, 2)
                        background "#1C1F26"
                        viewport:
                            xsize (_w_btn_font - 2)
                            ysize min(_h_dd_max, len(renpy._ub_osd.available_fonts) * _h_dd_item)
                            scrollbars "vertical"
                            mousewheel True
                            vscrollbar_xsize max(4, _s(6))
                            vscrollbar_base_bar "#2A2E38"
                            vscrollbar_thumb "#6E7681"
                            vbox:
                                spacing 0
                                for f_label, _ub_f_vars in renpy._ub_osd.available_fonts:
                                    textbutton "[f_label]":
                                        style "_ub_panel_button"
                                        xfill True
                                        ysize _h_dd_item
                                        padding (_s(10), _s(4))
                                        background ("#0078D7" if _ub_cur["bot_font"] == f_label else "#1C1F26")
                                        hover_background "#2B5B84"
                                        text_style "_ub_panel_text"
                                        text_size _sz_btn
                                        text_color "#FFFFFF"
                                        if _UB_UI_FONT:
                                            text_font _UB_UI_FONT
                                        action Function(renpy._ub_osd.select_font, "bot", f_label)

# ======================================================================
# Hook injection: activate the MOD once translation scanning is done.
# ======================================================================
init 1000 python:
    renpy._ub_osd.init_all()

    if renpy._ub_osd.has_any_translation:
        renpy._ub_osd._wrap_custom_tags()
        _UB_UI_FONT, _ub_unused1, _ub_unused2 = renpy._ub_osd.resolve_font_variant(u"Seg" + u"oe UI", False, False)

        @renpy._ub_osd.hook(renpy.text.text.Text, "__init__")
        def _ub_text_init(orig_init, self, *args, **kwargs):
            if args and isinstance(args[0], _ub_string_types) and _ub_to_text(args[0]).strip() in (u"[", u"]"):
                kwargs["substitute"] = False
            orig_init(self, *args, **kwargs)
            try:
                if getattr(renpy._ub_osd, "_in_custom_tag", 0) <= 0:
                    return
                if not hasattr(self, "style"):
                    return
                _ub_style_text = _ub_to_text(getattr(self.style, "name", u""))
                if u"_ub_panel" in _ub_style_text:
                    return
                # Preview now uses _ub_panel_text and is blocked by the
                # _ub_panel check above; it needs no hook routing.
                raw_t = u""
                if args:
                    if isinstance(args[0], _ub_string_types):
                        raw_t = _ub_to_text(args[0])
                    elif isinstance(args[0], (list, tuple)):
                        raw_t = u"".join(_ub_to_text(x[0]) if isinstance(x, (list, tuple)) and x else _ub_to_text(x) for x in args[0])
                has_cjk = any((u"\u3000" <= ch <= u"\u9fff") or (u"\uff00" <= ch <= u"\uffef") for ch in raw_t)
                who = getattr(renpy._ub_osd, "current_say_who", None)
                if (who is getattr(renpy.store, "centered", None) or u"centered" in _ub_to_text(getattr(who, "what_style", u"")) or u"centered" in _ub_to_text(getattr(self.style, "name", u""))) and not has_cjk:
                    return
                osd = renpy._ub_osd
                cfg = osd.get_active_cfg()
                # Unified routing for all language pairs: a char that
                # only occurs in one line identifies its line; shared
                # chars fall back to the top-line effect quota.
                vis = _ub_re.sub(r'\{[^}]*\}', u"", raw_t)
                _ub_top_only = any((c in getattr(osd, "_top_plain_chars", set()) and c not in getattr(osd, "_bot_plain_chars", set())) for c in vis)
                _ub_bot_only = any((c in getattr(osd, "_bot_plain_chars", set()) and c not in getattr(osd, "_top_plain_chars", set())) for c in vis)
                if _ub_top_only:
                    slot = "top"
                    osd._top_fx_quota -= max(1, len(vis))
                elif _ub_bot_only:
                    slot = "bot"
                elif getattr(osd, "_top_fx_quota", 0) > 0:
                    slot = "top"
                    osd._top_fx_quota -= max(1, len(vis))
                else:
                    slot = "bot" if cfg.get("bot_lang", "none") != "none" else "top"
                fnt, _ub_b, _ub_i = osd.resolve_font_variant(cfg.get(slot + "_font"), bool(cfg.get(slot + "_bold")), bool(cfg.get(slot + "_italic")))
                if fnt:
                    # Copy the style first (as in _1): writing font on a
                    # shared default_style singleton would pollute every
                    # UI Text in the game. A shallow copy keeps the
                    # change local to this Text only.
                    try:
                        self.style = _ub_copy.copy(self.style)
                    except Exception:
                        pass
                    self.style.font = fnt
            except Exception:
                pass


        @renpy._ub_osd.hook(renpy.text.text.Text, "apply_custom_tags")
        def _ub_apply_custom_tags(orig_apply, *args, **kwargs):
            # Handle both call shapes: instance form
            # self.apply_custom_tags(tokens) (args = [self, tokens]) and
            # static form Text.apply_custom_tags(tokens) (args = [tokens]).
            # Redraws do not re-call Text.__init__; apply_custom_tags
            # rebuilds ScareText children instead, so reset the quota
            # template before each effect build (dialogue only).
            if len(args) >= 2:
                self_obj, tokens = args[0], args[1]
                rest_args = args[2:]
                has_self = True
            elif len(args) == 1:
                self_obj, tokens = None, args[0]
                rest_args = ()
                has_self = False
            else:
                return orig_apply(*args, **kwargs)

            renpy._ub_osd._wrap_custom_tags()
            try:
                _ub_token_text = _ub_to_text(tokens)
                _ub_has_fx = any(k in _ub_token_text for k in (u"sc", u"jitter", u"rotat", u"wave", u"fade", u"bounce", u"shake", u"pulse", u"explode", u"typewriter", u"glitch", u"rainbow"))
                if _ub_has_fx and (getattr(renpy._ub_osd, "current_say_who", None) is not None or getattr(renpy._ub_osd, "_top_fx_quota_init", 0) > 0):
                    renpy._ub_osd._top_fx_quota = renpy._ub_osd._top_fx_quota_init
            except Exception:
                pass

            if has_self:
                try:
                    return orig_apply(self_obj, tokens, *rest_args, **kwargs)
                except TypeError:
                    return orig_apply(tokens, *rest_args, **kwargs)
            else:
                return orig_apply(tokens, *rest_args, **kwargs)



        if "_ub_hotkey_listener" not in config.overlay_screens:
            config.overlay_screens.append("_ub_hotkey_listener")

        @renpy._ub_osd.hook(renpy.ast.Say, "execute")
        def _ub_ast_say(orig_exec, self, *args, **kwargs):
            renpy._ub_osd.current_say_tid = getattr(self, "identifier", None)
            try:
                return orig_exec(self, *args, **kwargs)
            finally:
                renpy._ub_osd.current_say_tid = None

        @renpy._ub_osd.hook(renpy.exports, "say")
        def _ub_say(orig_say, who, what, *args, **kwargs):
            what = renpy._ub_osd.build_text(who, what)

            had_prefix = False
            had_suffix = False
            orig_prefix = None
            orig_suffix = None
            if who is not None and renpy._ub_osd.has_any_translation:
                try:
                    if hasattr(who, "what_prefix"):
                        had_prefix = True
                        orig_prefix = who.what_prefix
                        who.what_prefix = u""
                    if hasattr(who, "what_suffix"):
                        had_suffix = True
                        orig_suffix = who.what_suffix
                        who.what_suffix = u""
                except Exception:
                    had_prefix = False
                    had_suffix = False

            renpy._ub_osd.current_say_who = who
            try:
                return orig_say(who, what, *args, **kwargs)
            finally:
                renpy._ub_osd.current_say_who = None
                if had_prefix:
                    try:
                        who.what_prefix = orig_prefix
                    except Exception:
                        pass
                if had_suffix:
                    try:
                        who.what_suffix = orig_suffix
                    except Exception:
                        pass

    @renpy._ub_osd.hook(renpy.exports, "utter_restart")
    def _ub_restart(orig_restart, *args, **kwargs):
        renpy._ub_osd.unhook()
        return orig_restart(*args, **kwargs)

    @renpy._ub_osd.hook(renpy.exports, "load")
    def _ub_safe_load(orig_load, filename, *args, **kwargs):
        try:
            return orig_load(filename, *args, **kwargs)
        except Exception as e:
            err_msg = _ub_to_text(e)
            if u"stop rolling back" in err_msg:
                renpy._ub_osd.log(u"[Save Rescue] Incompatible legacy save blocked cleanly: {}".format(filename))
                renpy.full_restart()
                return None
            raise
