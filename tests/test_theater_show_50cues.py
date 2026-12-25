"""Integration test: 50-cue automated LX show, OSC/MIDI, GroupCue, and full 5-tab LX UI."""

import os
import unittest

from core.artnet import ArtNetEngine
from core.engine import CueEngine
from core.osc_midi import OscMidiBridge
from core.show_model import (
    ChaseCue,
    CueState,
    GroupCue,
    GroupMode,
    LightCue,
    MemoCue,
    OscCue,
    PatchedFixture,
    Show,
    WaitCue,
)


class FakeClock:
    def __init__(self, start_ns: int = 100_000_000_000) -> None:
        self.now = start_ns

    def __call__(self) -> int:
        return self.now

    def advance_ms(self, ms: int) -> None:
        self.now += ms * 1_000_000


class TheaterShow50CueTests(unittest.TestCase):
    def test_50_cue_automated_lx_show_and_osc_midi(self) -> None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication

        _app = QApplication.instance() or QApplication([])
        clk = FakeClock()

        show = Show(show_name="50-Cue LX Stress Test")
        show.settings.go_debounce_ms = 0
        show.patch = [
            PatchedFixture(channel_num=1, label="Front", profile_id="dimmer_1ch", universe=0, dmx_address=1),
            PatchedFixture(channel_num=2, label="Wash", profile_id="rgbw_4ch", universe=0, dmx_address=2),
            PatchedFixture(channel_num=3, label="Mover", profile_id="mover_8ch", universe=0, dmx_address=10),
        ]

        cues = []
        # Build 50 varied LX cues mixing LightCue, ChaseCue, OscCue, WaitCue, MemoCue
        for i in range(1, 51):
            mod = i % 5
            if mod == 1:
                cues.append(
                    LightCue(
                        number=str(i),
                        name=f"LX Warm {i}",
                        fade_time_ms=100,
                        duration_ms=100,
                        osc_trigger=f"/custom/lx/{i}",
                        midi_trigger={"channel": 0, "note": 60} if i == 1 else None,
                        fixture_states={"1": {"dimmer": (i * 5) % 255}},
                    )
                )
            elif mod == 2:
                cues.append(
                    LightCue(
                        number=str(i),
                        name=f"LX {i}",
                        fade_time_ms=100,
                        duration_ms=100,
                        fixture_states={
                            "1": {"dimmer": (i * 5) % 255},
                            "2": {"dimmer": 255, "rgbwauv": [20, 120, 255, 0]},
                            "3": {"dimmer": 200, "pan_16bit": 32768, "tilt_16bit": 16384},
                        },
                    )
                )
            elif mod == 3:
                cues.append(
                    ChaseCue(
                        number=str(i),
                        name=f"Chase {i}",
                        step_duration_ms=100,
                        crossfade_ms=50,
                        steps=[{"1": {"dimmer": 255}}, {"1": {"dimmer": 0}}],
                    )
                )
            elif mod == 4:
                cues.append(OscCue(number=str(i), name=f"OSC {i}", osc_address="/cue/1/go"))
            else:
                cues.append(WaitCue(number=str(i), name=f"Wait {i}", duration_ms=50))

        show.cues = cues
        self.assertEqual(len(show.cues), 50)

        artnet = ArtNetEngine(enable_socket=False)
        artnet.configure_from_show(show)
        eng = CueEngine(show=show, artnet=artnet, clock_ns=clk)

        # Fire all 50 cues sequentially via GO + tick
        for _ in range(50):
            eng.go()
            clk.advance_ms(60)
            eng.tick()
            artnet.evaluate_frame(clk())

        # Test OSC & MIDI bridge triggers
        bridge = OscMidiBridge()
        bridge.inject_osc("/custom/lx/1")
        bridge.inject_midi({"type": "note_on", "channel": 0, "note": 60, "velocity": 100})
        processed = bridge.drain_into_engine(eng)
        self.assertEqual(processed, 2)

        # Test GroupCue playlist_sequential
        g_a = MemoCue(number="51a", duration_ms=50)
        g_b = MemoCue(number="51b", duration_ms=50)
        grp = GroupCue(
            number="51",
            name="Playlist",
            mode=GroupMode.PLAYLIST_SEQUENTIAL.value,
            children=[g_a.id, g_b.id],
        )
        show.cues.extend([g_a, g_b, grp])
        eng.trigger_out_of_band(grp.id)
        self.assertEqual(eng.get_state(g_a.id), CueState.RUNNING)
        clk.advance_ms(60)
        eng.tick()
        self.assertEqual(eng.get_state(g_a.id), CueState.LOADED)
        self.assertEqual(eng.get_state(g_b.id), CueState.RUNNING)

        # Panic under load -> smooth fade -> double Escape hard blackout
        self.assertEqual(eng.panic(), "fade_out")
        clk.advance_ms(200)
        self.assertEqual(eng.panic(), "hard_blackout")
        u0 = artnet.get_universe_snapshot(0)
        self.assertEqual(u0[0], 0)
        self.assertEqual((u0[9] << 8) | u0[10], 32768)  # Mover pan stayed parked!

    def test_full_5tab_lx_ui_smoke(self) -> None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        from ui.main_window import ShowCueMainWindow
        from ui.theme import BOOTH_QSS

        app = QApplication.instance() or QApplication([])
        app.setStyleSheet(BOOTH_QSS)
        win = ShowCueMainWindow(safe_mode=True, start_artnet=False)
        win.show()

        for ctype in ("light", "chase", "group", "start", "load", "stop", "goto", "wait", "osc", "memo"):
            win._add_cue(ctype)
        self.assertGreaterEqual(len(win.engine.show.cues), 10)

        # Switch across all 5 LX inspector tabs cleanly (Lighting, Basics, Groups, OSC, Cards)
        self.assertEqual(win.inspector_tabs.count(), 5)
        for tab_idx in range(win.inspector_tabs.count()):
            win.inspector_tabs.setCurrentIndex(tab_idx)
        win._on_tick()
        win.close()


if __name__ == "__main__":
    unittest.main()
