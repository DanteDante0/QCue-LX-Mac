"""Tests for .cueshow v1.0 schema serialization and cross-compatibility in QCue LX."""

import json
import tempfile
import unittest
from pathlib import Path

from core.show_model import (
    ChaseCue,
    GotoCue,
    GroupCue,
    LightCue,
    LoadCue,
    MemoCue,
    OscCue,
    StartCue,
    StopCue,
    WaitCue,
    autosave_path,
    create_default_show,
    load_show,
    save_show,
    show_to_dict,
)


class ShowModelTests(unittest.TestCase):
    def test_roundtrip_lx_cue_types(self) -> None:
        show = create_default_show()
        self.assertEqual(show.cues, [])
        self.assertEqual(show.settings.web_remote_port, 7774)
        l1 = LightCue(number="1", name="Warm Preset", duration_ms=2000)
        l2 = LightCue(number="2", name="Blue Wash", duration_ms=1500)
        show.cues.extend([l1, l2])
        show.cues.extend(
            [
                ChaseCue(number="3", name="Chase", steps=[{"1": {"dimmer": 255}}]),
                GroupCue(number="4", name="Scene 1 Group", children=[l1.id]),
                StartCue(number="5", name="Retrigger", target_cue_id=l1.id),
                LoadCue(number="6", name="Prearm", target_cue_id=l2.id),
                StopCue(number="7", name="Stop", target_cue_id=l1.id),
                GotoCue(number="8", name="Loop Back", target_cue_id=l1.id),
                WaitCue(number="9", name="Beat", duration_ms=500),
                OscCue(number="10", name="Console Scene", osc_address="/-action/goscene", osc_args="1"),
                MemoCue(number="11", name="SM Note", notes="Standby fixtures"),
            ]
        )

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.cueshow"
            save_show(show, path)
            loaded = load_show(path)

        self.assertEqual(loaded.schema_version, "1.0")
        self.assertEqual(loaded.settings.go_debounce_ms, 500)
        self.assertEqual(len(loaded.cues), len(show.cues))
        self.assertEqual([c.type for c in loaded.cues], [c.type for c in show.cues])
        self.assertEqual(autosave_path(path).name, "test.cueshow.autosave")

    def test_omits_non_lighting_cues_from_full_qcue_shows(self) -> None:
        show = create_default_show()
        l1 = LightCue(number="1", name="Stage Warm")
        show.cues = [l1]
        raw = show_to_dict(show)
        raw["cues"].extend(
            [
                {"id": "aud-1", "type": "audio", "number": "2", "name": "Thunder"},
                {"id": "vid-1", "type": "video", "number": "3", "name": "Backdrop"},
                {"id": "fade-1", "type": "fade", "number": "4", "name": "Fade Out"},
            ]
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mixed.cueshow"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = load_show(path)

        self.assertEqual([c.type for c in loaded.cues], ["light"])
        self.assertEqual(getattr(loaded, "_skipped_cue_types", []), ["audio", "video", "fade"])


if __name__ == "__main__":
    unittest.main()
