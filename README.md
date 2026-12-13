# MicroPython Studio — Debugger Firmware

Choose your board. **Only flash firmware built for your exact model.**

## Firmware distribution and Monday safety policy

**This repository is the sole public firmware download location.** Development
source and experimental pull requests in `micropython_live_debugger` are build
inputs only; MicroPython Studio must never link directly to development-branch
images or build artifacts as approved releases.

- **Monday 03:17 UTC:** Build four Pico boards from the immutable
  `.github/approved-pico-source.sha`. Update the stable Pico directories only
  if that source was separately approved for hardware and its SHA changed.
- **Monday 04:53 UTC:** Build four integrated frozen Pico/RTA test candidates
  plus ESP32-S3 and ESP32-C3 from *pinned source commit SHAs*. Verify each build, board and
  checksum; publish all six to `TestBuilds/` only when every job succeeds.
- A manual run, pull request or workflow-file push of the weekly candidate
  workflow is **build-only**: it cannot publish or replace firmware downloads.
- REG-03B is a separately reviewed, one-time C3 TEST ONLY prerelease exception.
  Its manual workflow requires explicit repository-owner confirmation on main,
  verifies one immutable distribution CI artifact, and refuses existing tags.
  It never changes the approved releases or the weekly TestBuilds manifest.
- The historical v2.6.0 Pico W release and ESP32-S3 preview release are
  immutable. They never point to `TestBuilds` or track a moving branch.
- When tests fail, preserve all existing published files and the previous
  `TestBuilds/LATEST.json`. Revert an accidental candidate commit instead of
  overwriting the approved release.
- For ESP32-S3, retain the bootloader, partition table, firmware and
  board-specific flashing instructions together. A raw .bin alone is not
  sufficient guidance.
- ESP32-C3 candidates retain the merged image, component images, generated
  flash settings, VERSION.txt and SHA256SUMS. The pinned C3 source is
  `412b1099add6ea06bdfbf396974379d33069520a` (credit revision 2).

**Hardware caution:** CI compile success is not proof of Windows CDC
enumeration, USB reconnection, correct boot.py migration or 30-second RTA
stability. Test candidates remain explicitly UNVALIDATED until board checks.

## Candidate source and qualification

The candidate build configuration pins the consolidated Pico source and the
ESP32-S3 scope/step candidate by exact commit. Both must expose native
`dbg.scope_step_revision()` revision 1 and pass build-time checks. The frozen
Pico pump and ESP32-S3 pump are checked by content hash. `TestBuilds/LATEST.json`
continues to identify the files actually published, not merely the newest CI run.
The stable source pin is separate and is not advanced by candidate builds.
The ESP32-C3 candidate retains its independently pinned shared-serial source
and separate native transport qualification.

## Board folder inventory — 13 December 2026

These root folders contain preserved board-specific images and evidence. A test
checkpoint is not an approval for automatic flashing or production.

| Board folder | Preserved debugger image | Evidence |
| --- | --- | --- |
| [Picow](Picow/) | [v2.6.0](Picow/v2.6.0/) | Hardware-tested published release |
| [Pico2w](Pico2w/) | [QA-04 candidate](Pico2w/QA-04-20261211/) | 32/32 reported physical checks; exact flashed hash not recorded |
| [ESP32S3](ESP32S3/) | [v2.6.0 preview](ESP32S3/v2.6.0-preview/) | Historical preview; newer Octal QA-08 image not yet archived |
| [ESP32C3](ESP32C3/) | Pinned shared-serial image | TEST ONLY; physical debugger qualification incomplete |
| [Pico](Pico/) / [Pico2](Pico2/) | Existing legacy files | No exact current hardware-qualified debugger image established |
| [ESP32S2](ESP32S2/) | None | Unsupported |

Preserve legacy files, immutable release tags, and the separate weekly
TestBuilds manifest. Do not substitute CI-only builds for tested images.

## Releases

| Board | Firmware | Status |
| --- | --- | --- |
| **Raspberry Pi Pico W** | [**Download v2.6.0 UF2**](https://github.com/niwantha33/micropython_live_dbg_firmware/releases/download/v2.6.0/micropython-studio-picow-debugger-v2.6.0.uf2) | Hardware-tested frozen debugger |
| **ESP32-S3** | [**Download v2.6.0 Preview**](https://github.com/niwantha33/micropython_live_dbg_firmware/releases/tag/v2.6.0-esp32s3-preview) | Preview — long RTA/reset test pending |

The Pico W needs **no separate debugger Python files**. Its USB CDC0 is REPL/upload; CDC1 is debugger.

ESP32-S3 requires **two USB connections**: Serial/JTAG for REPL/upload and native USB for debugging. [Read the flashing instructions](https://github.com/niwantha33/micropython_live_dbg_firmware/releases/download/v2.6.0-esp32s3-preview/ESP32S3-READ-ME-FIRST.txt) before installing the preview.

## Other boards

[**Board-specific test builds**](TestBuilds/README.md)

Other Pico frozen-debugger images still need their own hardware checks.
**ESP32-C3 has no approved debugger release.** Its native USB shared-serial
candidate is TEST ONLY. Weekly downloads become available after a successful
scheduled six-board publication lists `esp32-c3` in
[TestBuilds/LATEST.json](TestBuilds/LATEST.json). A pinned TEST ONLY preview is already available in [ESP32C3](ESP32C3/). It is not an approved release. The separate REG-03B prerelease and weekly publication policies remain unchanged. ESP32-S2 remains
unavailable. Do not use an S3 image on a C3.

Previously published files remain in the legacy board folders; they are not necessarily the newest debugger images.

[MicroPython Studio v2.6.0 VSIX](https://github.com/niwantha33/micropython-studio/releases/download/v2.6.0/micropython-studio-2.6.0.vsix) · [Source code](https://github.com/niwantha33/micropython_live_debugger) · [Roadmap](ROADMAP.md)

Test candidates are rebuilt weekly; releases are pinned and do not change when new candidates are built.
