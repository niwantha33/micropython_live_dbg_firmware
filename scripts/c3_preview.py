"""Validate and stage one immutable C3 preview artifact; never flash a device."""
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import zipfile

RUN = 49095976736
ARTIFACT = 16668976776
ARCHIVE_SHA = "207daaff5d4ef8940deaf5f711f3016c79d424dcc6937022653dd1b81a5dc706"
BUILD = "9702589784480603715ddf7d3a4cf571a6b08c11"
SOURCE = "412b1099add6ea06bdfbf396974379d33069520a"
UPSTREAM = "a129b2fba1a3348088c94d0462eef16d20874dea"
BIN = "firmware_esp32c3-serial-debugger.bin"
FILES = {BIN, "VERSION.txt", "SHA256SUMS", "sdkconfig", "flasher_args.json",
         "bootloader/bootloader.bin", "partition_table/partition-table.bin",
         "micropython.bin", "TESTING.md"}
EXPECTED = {
    "source_commit": SOURCE, "micropython_commit": UPSTREAM,
    "workflow_commit": BUILD, "esp_idf": "v5.5.5", "board": "ESP32_GENERIC_C3",
    "physical_transport": "usb-serial-jtag", "flash_frequency": "40m",
    "flash_mode": "dio", "flash_size": "4MB", "user_startup": "enabled",
    "serial_wire_revision": "1", "serial_credit_revision": "2", "pump_protocol": "5",
    "rta_ring_capacity": "16383", "qualification": "UNVALIDATED_SHARED_SERIAL_DEBUGGER",
    "transport_completion": "UNVERIFIED",
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def validate(archive, expected_archive_sha=ARCHIVE_SHA):
    require(archive.stat().st_size <= 32 * 1024 * 1024, "oversized archive")
    require(digest(archive.read_bytes()) == expected_archive_sha, "archive digest mismatch")
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        require(len(entries) <= 20, "too many ZIP entries")
        data = {}
        total = 0
        for entry in entries:
            name = entry.filename
            if entry.is_dir():
                require(name in {"ESP32C3/", "ESP32C3/bootloader/",
                                 "ESP32C3/partition_table/"}, "unexpected ZIP directory")
                continue
            require(name.startswith("ESP32C3/"), "unexpected ZIP path")
            relative = name[len("ESP32C3/"):]
            require(relative in FILES and relative not in data, "unexpected or duplicate ZIP file")
            mode = stat.S_IFMT(entry.external_attr >> 16)
            require(mode in (0, stat.S_IFREG), "non-regular ZIP file")
            total += entry.file_size
            require(0 < entry.file_size <= 8 * 1024 * 1024 and total <= 32 * 1024 * 1024,
                    "invalid ZIP entry size")
            data[relative] = z.read(entry)
    require(set(data) == FILES, "incomplete C3 artifact")
    hashes = {}
    for line in data["SHA256SUMS"].decode("utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        require(match is not None, "invalid SHA256SUMS line")
        sha, name = match.groups()
        require(name in FILES - {"SHA256SUMS"} and name not in hashes, "unexpected checksum path")
        require(digest(data[name]) == sha, "file digest mismatch: " + name)
        hashes[name] = sha
    require(set(hashes) == FILES - {"SHA256SUMS"}, "incomplete checksums")
    version = {}
    for line in data["VERSION.txt"].decode("utf-8").splitlines():
        key, sep, value = line.partition(": ")
        require(bool(sep) and key not in version, "invalid VERSION.txt")
        version[key] = value
    for key, value in EXPECTED.items():
        require(version.get(key) == value, "manifest mismatch: " + key)
    require(version.get("sha256") == hashes[BIN], "firmware digest mismatch")
    for name in (BIN, "bootloader/bootloader.bin", "micropython.bin"):
        image = data[name]
        require(len(image) >= 24 and image[0] == 0xe9 and
                int.from_bytes(image[12:14], "little") == 5, "non-C3 image: " + name)
    require(len(data[BIN]) <= 4 * 1024 * 1024, "merged image exceeds flash size")
    settings = set(data["sdkconfig"].decode("utf-8").splitlines())
    for key in ("CONFIG_ESPTOOLPY_FLASHFREQ_40M", "CONFIG_ESP_CONSOLE_NONE",
                "CONFIG_ESP_CONSOLE_SECONDARY_NONE", "CONFIG_ESPTOOLPY_FLASHMODE_DIO",
                "CONFIG_ESPTOOLPY_FLASHSIZE_4MB"):
        require(key + "=y" in settings, "SDK setting mismatch: " + key)
    for key in ("USB_SERIAL_JTAG", "SECONDARY_USB_SERIAL_JTAG", "USB_SERIAL_JTAG_ENABLED"):
        require("CONFIG_ESP_CONSOLE_" + key + "=y" not in settings, "unexpected IDF USB console")
    flash = json.loads(data["flasher_args.json"])
    require(isinstance(flash, dict) and isinstance(flash.get("flash_files"), dict),
            "missing flash layout")
    return data, version

def stage(archive, output):
    data, version = validate(archive)
    output.mkdir(parents=True, exist_ok=False)
    assets = {
        "ESP32C3-preview-bundle.zip": archive.read_bytes(),
        BIN: data[BIN],
        "VERSION.txt": data["VERSION.txt"],
        "ESP32C3-READ-ME-FIRST.md": (
            "# ESP32-C3 shared serial preview — TEST ONLY\n\n"
            "For ESP32_GENERIC_C3 with 4 MB flash only. Native USB Serial/JTAG "
            "carries REPL, file transfer and debugging; a separate UART bridge may be "
            "used for flashing. Never substitute ESP32-S3 firmware. Back up the device "
            "and close serial tools first. Verify SHA256SUMS.txt, the bundle's internal "
            "SHA256SUMS, VERSION.txt and generated flasher_args.json before manual "
            "installation. The merged image starts at offset zero. Do not erase flash "
            "or automatically flash through Studio. Follow the exact board instructions "
            "and qualification procedure in the pinned source documentation:\n\n"
            "https://github.com/niwantha33/micropython_live_debugger/blob/" + SOURCE +
            "/README.md#esp32-c3--physical-shared-serial-qualification-fw-c3-04\n\n"
            "Prior owner observations include REPL/package installation, debugger "
            "communication and RTA enable/disable. Those observations are not linked "
            "to the exact hash of this distributed binary. Full HIL, stepping and "
            "reconnect qualification remain outstanding. No production approval.\n"
        ).encode(),
        "PROVENANCE.json": (json.dumps({
            "channel": "TEST_ONLY", "hardware_validated": False,
            "workflow_run": RUN, "artifact_id": ARTIFACT,
            "archive_sha256": ARCHIVE_SHA, "distribution_commit": BUILD,
            "firmware_source_commit": SOURCE, "micropython_commit": UPSTREAM,
            "firmware_sha256": version["sha256"],
        }, indent=2) + "\n").encode(),
    }
    assets["SHA256SUMS.txt"] = "".join(
        f"{digest(value)}  {name}\n" for name, value in sorted(assets.items())
    ).encode()
    for name, value in assets.items():
        (output / name).write_bytes(value)
    print("Verified pinned C3 preview firmware SHA256:", version["sha256"])

if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
