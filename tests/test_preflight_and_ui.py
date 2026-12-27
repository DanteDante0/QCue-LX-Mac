"""Tests for pre-show Preflight validator and headless Qt booth UI."""

import os
import unittest

from core.preflight import run_preflight, summarize_issues
from core.show_model import LightCue, Show, StartCue


class PreflightTests(unittest.TestCase):
    def test_preflight_detects_bad_artnet_missing_targets_and_broken_cards(self) -> None:
        show = Show()
        show.settings.artnet_interface_ip = "not_an_ip"
        show.cues = [
            LightCue(number="1", name="Warm"),
            StartCue(number="2", name="Broken Target", target_cue_id="does-not-exist"),
        ]
        show.cards_grid = {
            "rows": 3,
            "cols": 4,
            "slots": [{"row": 0, "col": 0, "cue_number": "99", "label": "Missing Card"}],
        }
        issues = run_preflight(show)
        err, warn, _info = summarize_issues(issues)
        self.assertEqual(err, 3)
        self.assertEqual(warn, 0)

    def test_qt_booth_ui_smoke(self) -> None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        from ui.main_window import ShowCueMainWindow
        from ui.theme import BOOTH_QSS

        app = QApplication.instance() or QApplication([])
        app.setStyleSheet(BOOTH_QSS)
        win = ShowCueMainWindow(safe_mode=True, start_artnet=False)
        win.show()

        # Lighting is the default first tab in QCue LX
        self.assertIs(win.inspector_tabs.currentWidget(), win.light_inspector)
        self.assertEqual(win.inspector_tabs.tabText(0), "Lighting")
        self.assertEqual(win.inspector_tabs.tabText(1), "Special LX")
        self.assertEqual(win.inspector_tabs.tabText(2), "Basics")

        # Verify default show loaded, undo add cue, show lock, P/V/GO/Panic actions
        initial_count = len(win.engine.show.cues)
        win._add_cue("light")
        self.assertEqual(len(win.engine.show.cues), initial_count + 1)
        win.undo_stack.undo()
        self.assertEqual(len(win.engine.show.cues), initial_count)

        win._set_show_locked(True)
        win._add_cue("memo")
        self.assertEqual(len(win.engine.show.cues), initial_count)
        win._set_show_locked(False)

        win._trigger_go()
        win._pause_selected()
        win._preview_selected()
        win._on_escape_pressed()
        win.close()


if __name__ == "__main__":
    unittest.main()
