# XDJ_RX3 — Standalone Mixxx 2.7 Skin

A **100% pure Mixxx 2.7** skin inspired by the Pioneer XDJ-RX3 interface and adapted from [`nauticsoftware/NauticMixxx`](https://github.com/nauticsoftware/NauticMixxx) (`skins/XDJ_RX3_Mixxx`) to run cleanly on standard Mixxx 2.7 builds — including [`gabba43/mixxx`](https://github.com/gabba43/mixxx/tree/bpm-improvements_v1.2) (`bpm-improvements_v1.2`) — **without any custom C++ patches**.

## Features

- **Pure Standard Mixxx 2.7 XML/QSS**: Zero custom C++ tags (`<Rx3Browser>`, `<ReferenceSize>`, `[RX3Display]`, `[RX3Controller]`, etc.). Responsive layout starting at `1024×640`.
- **Tabbed Navigation (`PERFORMANCE` / `BROWSE` / `SAMPLERS`)**: Clickable top-bar view tabs compatible with both mouse/touch and `[Tab],*` controller mappings.
- **Always-Accessible Auto-DJ Bar**:
  - Top-bar `AUTO DJ` toggle (`[AutoDJ],enabled`) with orange active indicator, plus instant `FADE`, `SKIP`, `SHUFFLE`, and `+RND` triggers available from every tab.
  - Full native Mixxx **Library & Auto-DJ (`DlgAutoDJ`)** workspace in the `BROWSE` tab (Auto-DJ queue, transition mode dropdown, transition duration spinbox, Repeat/Shuffle/Add Random/Fade Now/Skip Next/Enable Auto DJ, Preview Deck, Search, Cover Art, and compact bottom Deck 1/2 monitors).
- **Compact RX3 Display + Transport (No On-Screen Mixer/EQ)**:
  - Stacked parallel waveforms with RX3 color palette and left deck metadata rail (Key + Keylock, Quantize, Slip, active loop size, track progress).
  - Compact `PLAY`, `CUE`, `SYNC` (right-click for Master/Leader), and `EJECT` controls directly on each deck header (both in `PERFORMANCE` and `BROWSE`).
  - Clickable `REMAIN / TIME` readout, `TEMPO` range + pitch bend/reset buttons, and `BPM / MASTER` box with inline `<BpmEditor>` tap/edit overlay.
- **Performance Pads & Beatgrid Tools**:
  - Per-deck clickable pad modes: **HOT CUE** (A–H), **BEAT LOOP** (`1/4`–`32`), **SLIP LOOP** (`1/16`–`8`), **BEAT JUMP** (`1`–`8`), and **GRID** (`SNAP CUE`, `◂ MOVE`, `MOVE ▸`, `1/2 SHIFT`, `1/2x BPM`, `2x BPM`, `LOCK`, `UNDO` — designed to pair naturally with `bpm-improvements_v1.2`).
- **Standard Mixxx Beat FX Panel & Strip**:
  - Right-hand `BEAT FX` panel wired to `EffectRack1_EffectUnit1` (Effect Selector, Chain Preset menu, `DK 1` / `DK 2` / `MAIN` routing, `FX 1 ON`, `WET/DRY` mix slider, `SUPER/DEPTH` slider, `ZOOM −/+`, and global `GRID` toggle).
  - Switchable `BEAT FX` bottom strip exposing all 3 effect slots, meta sliders, `DRY/WET` mix mode, and `PFL CUE`.
- **16-Sampler Grid**: Two banks of 8 drag-and-drop samplers with Play/Stop, Loop, Keylock, Sync, and Eject.

## Installation

### Linux (Recommended for `gabba43/mixxx` `bpm-improvements_v1.2`)

Install into your user Mixxx skins directory (no rebuild needed):

```bash
./install-linux.sh
```

Or symlink for live editing while developing:

```bash
./install-linux.sh --symlink
```

Or install directly into a local Mixxx source checkout's `res/skins/` directory:

```bash
./install-linux.sh --mixxx-src /path/to/mixxx
```

For a custom `--settings-path` / `--resource-path` launch (e.g. `~/.cache/mixxx-bpm-improvements/build/mixxx --resource-path ~/mixxx/res --settings-path ~/.config/mixxx-bpm-improvements`), install into your custom settings folder (keeps `~/mixxx` clean):

```bash
./install-linux.sh --target ~/.config/mixxx-bpm-improvements/skins/XDJ_RX3
```

Or copy an already installed skin from `~/.mixxx/skins/XDJ_RX3`:

```bash
mkdir -p ~/.config/mixxx-bpm-improvements/skins && cp -r ~/.mixxx/skins/XDJ_RX3 ~/.config/mixxx-bpm-improvements/skins/
# Or into --resource-path (~/mixxx/res/skins):
cp -r ~/.mixxx/skins/XDJ_RX3 ~/mixxx/res/skins/
```

### macOS

```bash
./install-macos.sh
```

### Windows (PowerShell)

```powershell
.\install-windows.ps1
```

Then open Mixxx → **Preferences → Interface → Skin** → select **`XDJ_RX3`**.

## Validation

You can validate XML well-formedness, Mixxx 2.7 widget tags, TooltipIds, ControlObjects, assets, and QSS syntax against a local Mixxx source checkout:

```bash
python3 tests/validate_skin.py --skin XDJ_RX3 --mixxx-src /path/to/mixxx
```

To verify at runtime with strict parser warnings:

```bash
mixxx --developer
```

## License & Attribution

Licensed under **GNU GPL v3.0** (see [`LICENSE`](LICENSE) and [`XDJ_RX3/SOURCE.md`](XDJ_RX3/SOURCE.md)).
Visual design and base icons adapted from [`nauticsoftware/NauticMixxx`](https://github.com/nauticsoftware/NauticMixxx) and [`ntamas94/pioneered-by-ntamas`](https://github.com/ntamas94/pioneered-by-ntamas).
