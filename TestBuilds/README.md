# Test firmware downloads

These files are **Monday-only published, pinned-source candidates**; a CI build does not mean hardware validation. They are replaced only after all six independent board builds pass and validate checksums. Manual runs and pull-request builds cannot update downloads. For a pinned release use the [official download page](../README.md).

| Board | Latest candidate |
| --- | --- |
| Pico 2 W | [UF2](Pico2w/firmware_pico2_w.uf2?raw=1) |
| Pico 2 | [UF2](Pico2/firmware_pico2.uf2?raw=1) |
| Pico W | [UF2](Picow/firmware_pico_w.uf2?raw=1) |
| Pico | [UF2](Pico/firmware_pico.uf2?raw=1) |
| ESP32-C3 | TEST ONLY — see availability and instructions below |
| ESP32-S3 | [Preview release](https://github.com/niwantha33/micropython_live_dbg_firmware/releases/tag/v2.6.0-esp32s3-preview) · [latest candidate files](ESP32S3/) |

[Build versions and checksums](LATEST.json) · [CI history](https://github.com/niwantha33/micropython_live_dbg_firmware/actions/workflows/weekly-candidate-builds.yml)

Pico: match the exact board and back up user files before entering BOOTSEL. ESP32-S3: use Serial/JTAG for REPL/upload and native USB for debugger. Read the preview flashing instructions before installation. ESP32-C3 has **no approved debugger release**.

Normal serial compatibility is separate from native debugger qualification. Check `LATEST.json` and each `VERSION.txt` for the actual published revision; successful PR builds are not published downloads.

## ESP32-C3 candidate availability and manual testing

The C3 uses the native USB Serial/JTAG shared transport, not the ESP32-S3 dual-USB firmware. The first successful Monday publication will add `esp32-c3` to [LATEST.json](LATEST.json) and populate `TestBuilds/ESP32C3/`. If that entry is missing, the weekly candidate is not yet available. A separately pinned TEST ONLY preview may exist on the repository Releases page; it does not modify LATEST.json. Do not guess a binary URL or substitute an image from another board.

After publication, use the exact candidate directory recorded in LATEST.json. Retain `firmware_esp32c3-serial-debugger.bin`, `VERSION.txt`, `SHA256SUMS`, `flasher_args.json`, `sdkconfig`, component images and `TESTING.md` together. Confirm the board, source commit, firmware checksum, native USB transport, credit revision 2 and 40 MHz/DIO/4 MB settings. The merged candidate is for a dedicated backed-up ESP32-C3 test board; follow the [pinned board qualification instructions](https://github.com/niwantha33/micropython_live_debugger/blob/412b1099add6ea06bdfbf396974379d33069520a/README.md#esp32-c3--physical-shared-serial-qualification-fw-c3-04). No automatic flashing or production use. The instructions' source CI artifact reference is engineering provenance; the distributed binary and its own checksum must be used once published.

