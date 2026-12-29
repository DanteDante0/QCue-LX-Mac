# QCue LX

**QCue LX** is the lightweight, lights-only macOS edition of QCue focused on **40 Hz Art-Net DMX lighting**, **Chases**, **Cue Sequencing**, **OSC/MIDI Show Control**, **Trigger Cards**, and a **Local-Network Web Remote** — without audio, video, GStreamer, FFmpeg, or OpenGL dependencies.

## Screenshots

### Main Booth Window
![QCue LX Main Window](docs/screenshots/qcue-lx-main.png)

### Web Remote (Cue List & Cards)
![QCue LX Web Remote](docs/screenshots/qcue-lx-web-remote.png)

## Show File Interoperability (`.cueshow`)

- QCue LX uses the exact same `.cueshow` JSON schema as full QCue.
- Opening a **QCue LX** `.cueshow` in full **QCue** works out of the box so you can add audio/video cues on top of an existing lighting show.
- Opening a full **QCue** `.cueshow` in **QCue LX** automatically omits non-lighting cue types (`audio`, `video`, `image`, `text`, `fade`, `devamp`) and shows a status-bar notice (use **Save As** to avoid overwriting the original multimedia show).
- Preferences (`QSettings("QCue", "QCueLX")`), bundle name (`QCue LX.app`), and default Web Remote port (**`7774`**) are isolated so both apps can run cleanly on the same Mac.

## Features

- **40 Hz Art-Net DMX Lighting**:
  - Bundled library of **29 fixture profiles** (`fixtures/profiles.json`) covering mainstream LED pars, bars, bi-color panels, blinders, strobes, hazers, and moving heads (wash/spot/beam), with a **searchable profile picker** (recently used profiles pinned to the top) and **Edit / Save as New Profile** editor.
  - Clean empty patch on new shows with a proactive **`Load patch from show:`** bar to import fixtures, groups, and custom profiles from existing `.cueshow` files; plus CSV/JSON patch export/import.
  - Smart DMX **auto-addressing**, **batch fixture patching** (`×1`–`×99`), narrower universe/address fields, and `Enter` in **Fixture Label** triggers **`+ Add Fixture`**.
  - HSV color wheel with **21-slot (3×7) persistent favorite colors** (right-click a swatch to add it as a Joystick color preset), expanded full-width dimmer/RGBWAUV/extra channel sliders with non-elided clickable labels (extract parameter & value into Joystick mappings), **`Match Color`** compact toggle, and a 16-bit pan/tilt **2D Stage Pad** with compact `50`-step `Pan`/`Tilt` spinboxes, boot-recalled **`Home`** + **`Reset`**, **`Invert H` / `Invert V` / `Joystick`** toggle buttons, and a **4-column scrollable grid of per-fixture Position Palettes** (green = saved for selected fixtures, amber = unassigned with click-to-save & `Cmd+Z` undo, batch recall for groups).
  - Triggering any `LightCue` or `ChaseCue` clears stale live inspector overrides so programmed cues transition smoothly.
- **Followspot / Joystick Control (`Lighting → Joystick`)**:
  - Multi-slot controller support via `pygame-ce` (USB/Bluetooth Xbox, DualSense, etc.) with bundled profiles (`fixtures/joystick_profiles.json`), **Auto-Link** to moving heads, calibration (`Travel Speed`, mandatory `Ease In/Out`, `Deadzone`, `Curve`, soft Pan/Tilt limits), and auto-detecting `[0, 1]` / `[-1, 1]` analog trigger dimmer control.
  - **Explicit input isolation** per slot: `Unassigned (None)`, `Web Remote Only`, or a specific local controller (preventing accidental overlap or cross-talk across spots).
  - Cue-level **`Joystick`** toggle on the 2D Stage Pad (disarming waits until an off-cue's fade duration finishes) plus sticky **Joystick Override** lock with live status badge showing the overridden slot name (`● OVERRIDE: <Spot>`).
  - **Button Mappings** table (`Input` | `Parameter / Utility` | `Mode` | `Value` | `Press` | `Time` | `Color` on Web Remote profile) supporting `Value` vs live `Slider` ride mode, **`Trigger` / `Hold` / `Toggle`** behavior (dimmer and color targets default to `Toggle` at `255`), **timed fade-in/fade-out** (`0.00–30.00 s`, safe under rapid repeated taps), **Hot Strobe**, **Color/Gobo steps**, and **live press-glow** (green = mapped, amber = double-mapped).
  - **Web Remote Custom Buttons profile** (`web_remote_custom`): auto-applies when selected (with **`Cmd+Z` undo**), auto-selects **Web Remote** as the controller, displays numbered buttons (`1–8` default, expandable with `+ Add Mapping`), and adds a per-button color picker column shown beside the Web Remote joystick pad.
- **Special LX (Independent Lighting Overlays)**:
  - Dedicated **`Special LX`** tab (compact centered card) for toggleable house lights, work lights, or specials that **ignore GO, Stop, and Panic** and **persist across regular Light Cue changes**.
  - Right-click fixtures or groups in **`Lighting`** to create or update a Special LX with only the selected fixtures and their current parameters.
  - Inline editable **`Name`**, **`Duration (ms)`**, and **`Hotkey`** columns (plus fixture count and live **`● ACTIVE` / `OFF`** status); multiple Specials stack independently.
  - Active Specials appear in the **Active / Running Cues** sidebar in amber with an **`×`** manual override button, and link cleanly to **Cards** and **Web Remote** cards.
- **Chase Library & Effects**: Step builder, persistent `ChasePreset` library, `0 ms` nonstop crossfades, live **`▶ Preview Chase`**, and quick **`+ Chase Step`**.
- **OSC & MIDI Show Control**: Offline library (`core/osc_profiles.json`) with **21 mainstream sound/lighting/VJ console presets**, filtered templates, live dB/% → argument slider, `● Record New Cue`, and incoming OSC/MIDI triggers.
- **Cards Inspector & Web Remote (`http://<local-ip>:7774`)**:
  - Up to **8×6 responsive trigger cards**, right-click **`Add to Card(s)`** from the cuelist (auto-assigns `C1`, `C2`, … numbers), **`Clear All`** with confirmation, and full undo/redo.
  - Browser Web Remote on port **`7774`** with collapsible, **drag-to-reorder panels** (`⠿` left handle, persisted across restarts): **Transport** (`GO` / `Pause` / `Stop`), **Next Cue** prompter (single-line auto-fit `Q# Cue Name` matched to cue color with **`⛶ Full Screen`** mode for performers), **Cue List**, **Cards**, and **Followspot / Joystick** (touch thumbstick + absolute pad, side-by-side **Custom Buttons** 2×4+ card with live Toggle/Hold indicators, **Invert H / Invert V** synced both ways with Joystick Setup, opt-in **`Gamepad: Off`** toggle to prevent browser Gamepad API cross-talk with desktop controllers, `HOLD STROBE`, `OVERRIDE`, `Fine`/`Fast`, `Park`/`Home`, `Spot Dim`, `Zoom`, Color/Gobo chips; defaults to `Unassigned (None)` and greys out disabled or local-only slots).
  - **Access Control (`Access` tab)**: optional **Require PIN** authentication with per-user PINs, `HttpOnly; SameSite=Strict` sessions, CSRF protection, and a live Web Remote access log.
- **Show Safety & Exit Prompt**: Single-row `GO`/`STOP` toolbar with debounce countdown (`Safety On`), click-to-capture **Clicker / Alt `GO`, `STOP`, `Prev Cue`, and `Next Cue` keys** in Show Settings (with `×` / `Backspace` clear), configurable **`Double-Esc Lights`** setting (`Ignore lights (default)` / `Blackout lights`), granular **Show Lock** (`Cmd+L`), opening full QCue `.cueshow` files safely prompts **Save As `<filename> LX.cueshow`**, Audition mode, Preflight checker, and combined **Exit QCue** prompt (Save/Discard + optional **Zero out all lights** with **Keep Pan/Tilt positions**).

## Quick Start (macOS 12+ Intel / Apple Silicon)

1. Double-click **`Start QCue LX.command`** (or run `./scripts/setup_mac.sh` then `./scripts/start_mac.sh`).
2. If blocked by Gatekeeper on first run, run:
   ```bash
   xattr -cr "Start QCue LX.command" "Build QCue LX.command" scripts/*.sh && chmod +x "Start QCue LX.command" "Build QCue LX.command" scripts/*.sh
   ```

## Building `QCue LX.app`

Double-click **`Build QCue LX.command`** (or run `./scripts/build_mac_app.sh`) to produce standalone `dist/QCue LX.app`.

## Running Tests

```bash
.venv/bin/python3 -m unittest tests/test_artnet.py tests/test_engine.py tests/test_show_model.py tests/test_custom_fixtures_and_groups.py tests/test_preflight_and_ui.py tests/test_cuelist_rules_and_reorder.py tests/test_grouping_timeline_playlist.py tests/test_joystick_followspot.py -v
```

## License

Copyright (C) 2026 Dante (`DanteDante0`).

**QCue LX** is free, open-source software released under the **[GNU General Public License v3.0 (GPL-3.0)](LICENSE)**. You are free to use, study, share, and modify it under the terms of GPL-3.0; any distributed forks or derivative works must remain open-source under GPL-3.0 with appropriate credit.

This software is provided **"AS IS"**, without warranty of any kind. Forks or redistributed modified versions should use a distinct name and icon rather than **QCue** / **QCue LX**.
