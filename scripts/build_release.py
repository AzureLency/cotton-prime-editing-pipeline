"""Build and smoke-test a portable report bundle using a fixed set of files."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "pipeline"


def run(script, *args, cwd):
    return subprocess.check_output([sys.executable, script, *args], cwd=cwd)


def main():
    version = run(PIPELINE / "report.py", "--version", cwd=ROOT).decode().split()[-1]
    filename = f"cotton-pe-report-v{version}.zip"
    destination = ROOT / "results" / "release"
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        run(PIPELINE / "run_demo.py", "--output-dir", work, cwd=work)
        sample = work / "tables" / "ngs_summary.csv"
        files = {
            "report.py": PIPELINE / "report.py",
            "LICENSE": ROOT / "LICENSE",
            "README.md": ROOT / "docs" / "report.md",
            "samples.csv": sample,
        }
        for ext in ("html", "json"):
            path = work / f"example.{ext}"
            run(PIPELINE / "report.py", sample, "-o", path, cwd=work)
            files[path.name] = path
        archive = work / filename
        with ZipFile(archive, "w") as package:
            for name, path in files.items():
                # Keep timestamps, platform metadata and line endings stable across builds.
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, path.read_bytes().replace(b"\r\n", b"\n"))
        unpacked = work / "unpacked"
        with ZipFile(archive) as package:
            package.extractall(unpacked)
        for ext in ("html", "json"):
            run("report.py", "samples.csv", "-o", f"check.{ext}", cwd=unpacked)
            if (unpacked / f"check.{ext}").read_bytes() != files[f"example.{ext}"].read_bytes():
                raise RuntimeError(f"Packaged {ext} output differs from source")
        payload = archive.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        (destination / filename).write_bytes(payload)
        (destination / "SHA256SUMS.txt").write_text(
            f"{digest}  {filename}\n", encoding="ascii", newline="\n"
        )
        print(f"Verified {filename} ({digest})")


if __name__ == "__main__":
    main()
