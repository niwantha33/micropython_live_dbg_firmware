import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile
import c3_preview as p

class PreviewTests(unittest.TestCase):
    def fixture(self, root, change=None, extra=None):
        image = bytearray(24)
        image[0] = 0xe9
        image[12] = 5
        files = {name: b"test" for name in p.FILES - {"SHA256SUMS"}}
        for name in (p.BIN, "bootloader/bootloader.bin", "micropython.bin"):
            files[name] = bytes(image)
        files["sdkconfig"] = ("\n".join(key + "=y" for key in (
            "CONFIG_ESPTOOLPY_FLASHFREQ_40M", "CONFIG_ESP_CONSOLE_NONE",
            "CONFIG_ESP_CONSOLE_SECONDARY_NONE", "CONFIG_ESPTOOLPY_FLASHMODE_DIO",
            "CONFIG_ESPTOOLPY_FLASHSIZE_4MB")) + "\n").encode()
        files["flasher_args.json"] = b'{"flash_files":{"0x0":"bootloader/bootloader.bin"}}'
        fields = {**p.EXPECTED, "sha256": p.digest(files[p.BIN])}
        files["VERSION.txt"] = "".join(f"{k}: {v}\n" for k, v in fields.items()).encode()
        if change:
            change(files)
        files["SHA256SUMS"] = "".join(f"{p.digest(v)}  {k}\n" for k, v in files.items()).encode()
        archive = Path(root) / "test.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for name, data in files.items():
                z.writestr("ESP32C3/" + name, data)
            if extra:
                z.writestr(extra, b"bad")
        return archive, hashlib.sha256(archive.read_bytes()).hexdigest()

    def test_valid_fixture(self):
        with tempfile.TemporaryDirectory() as root:
            archive, sha = self.fixture(root)
            data, version = p.validate(archive, sha)
            self.assertEqual(set(data), p.FILES)
            self.assertEqual(version["board"], "ESP32_GENERIC_C3")

    def test_reject_wrong_archive_hash(self):
        with tempfile.TemporaryDirectory() as root:
            archive, _ = self.fixture(root)
            with self.assertRaisesRegex(ValueError, "archive digest"):
                p.validate(archive)

    def test_reject_wrong_board(self):
        with tempfile.TemporaryDirectory() as root:
            archive, sha = self.fixture(root, lambda f: f.update(
                {"VERSION.txt": f["VERSION.txt"].replace(b"ESP32_GENERIC_C3", b"ESP32_GENERIC_S3")}))
            with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                p.validate(archive, sha)

    def test_reject_wrong_image_even_with_matching_file_hash(self):
        with tempfile.TemporaryDirectory() as root:
            def change(f):
                f["bootloader/bootloader.bin"] = b"\xe9" + b"\x00" * 23
            archive, sha = self.fixture(root, change)
            with self.assertRaisesRegex(ValueError, "non-C3 image"):
                p.validate(archive, sha)

    def test_reject_extra_path(self):
        with tempfile.TemporaryDirectory() as root:
            archive, sha = self.fixture(root, extra="ESP32C3/../unexpected")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                p.validate(archive, sha)

if __name__ == "__main__":
    unittest.main()
