#!/usr/bin/env python3
"""Build the offline Windows USB bundle for the Duckbert course.

Run on any machine with Python 3 and internet access (Linux, macOS or Windows):

    python3 windows/prepare-bundle.py

The result is a folder, windows/dist/DuckbertCourse-USB by default. Copy its
contents to the root of a FAT32/exFAT USB stick. The target Windows laptop needs
no network, no admin rights and no system Python.

The bundle contains:
  * this course snapshot (tracked + not-ignored files only; windows/usb-template
    and the internal docs/ and tools/ folders are excluded)
  * portable CPython 3.12 for Windows x64
  * the pinned Duckbert snapshot
  * every Windows wheel needed by the labs
  * manifest.json + SHA256SUMS, verified by install.ps1
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
VERSIONS = json.loads((HERE / "versions.json").read_text(encoding="utf-8"))

USB_FILES = (
    "1 - Start-Here.cmd",
    "2 - Install Duckbert Course.cmd",
    "3 - Remove Duckbert Course.cmd",
    "4 - PANIC - Remove Duckbert Course.cmd",
    "5 - Verify Clean.cmd",
    "README.txt",
)

REQUIRED_COURSE_FILES = (
    "labs/duckbert_common.py",
    "labs/duckbert_replay.py",
    "labs/pictures/five_dials.png",
    "labs/lab2b_five_dials.ipynb",
    "slides/1_meet_the_machines.html",
    "windows/install.ps1",
    "windows/uninstall.ps1",
    "windows/verify-install.ps1",
    "windows/verify-clean.ps1",
    "windows/requirements-windows.txt",
    "windows/requirements-lock.txt",
    "windows/launchers/Start Duckbert Course.cmd",
    "windows/launchers/PANIC - Remove Duckbert Course.cmd",
    "windows/py/run-control.py",
    "windows/py/serve-sim.py",
    "windows/py/wifi-join.py",
    "windows/py/smoke.py",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_windows_script(source: Path, target: Path) -> None:
    """Copy a .cmd/.bat file with CRLF line endings.

    cmd.exe parses CRLF. A checkout on Linux or macOS has LF, and `goto` inside
    an LF-only batch file can fail with "The syntax of the command is
    incorrect.", so the bundle normalises these files regardless of the source.
    """
    data = source.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    target.write_bytes(data)
    shutil.copystat(source, target)


def should_skip(relative: str) -> bool:
    relative = relative.replace("\\", "/")
    parts = relative.split("/")
    if any(part in (".git", ".venv", "__pycache__", ".ipynb_checkpoints") for part in parts):
        return True
    if relative.startswith("labs/output/") and relative != "labs/output/.gitkeep":
        return True
    # windows/usb-template holds the USB-stick buttons. They must never be
    # copied into the installed course (course\windows\usb-template), where a
    # double-click would run an uninstaller from inside the live install.
    if relative.startswith(("windows/dist/", "windows/bundle/", "windows/payload/",
                            "windows/usb-template/")):
        return True
    # internal design notes and instructor tooling are not for student laptops
    if relative.startswith(("slideImages/", "docs/", "tools/")):
        return True
    name = parts[-1]
    if name in (".DS_Store", "Thumbs.db", "PLAN.md", "IMPROVEMENTS.md"):
        return True
    if name in ("bom.csv", "bom_price_per_set.csv", "bom_sourcing.csv", "robotics_classes_malaysia.csv"):
        return True
    if name.endswith((".pyc", ".pyo")):
        return True
    if relative.startswith("windows/dist"):
        return True
    return False


def git_output(*args: str) -> str | None:
    if shutil.which("git") is None:
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(REPO), *args],
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout.decode("utf-8", "replace")


def course_files() -> tuple[list[str], str, bool]:
    """Return (relative paths, commit, dirty)."""
    commit = "unknown"
    dirty = True
    raw = git_output("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if raw is not None:
        commit_raw = git_output("rev-parse", "HEAD")
        if commit_raw:
            commit = commit_raw.strip()
        status = git_output("status", "--porcelain")
        dirty = bool(status and status.strip())
        files = [item for item in raw.split("\0") if item]
    else:
        files = []
        for dirpath, dirnames, filenames in os.walk(REPO):
            dirnames[:] = [
                name for name in dirnames
                if name not in (".git", ".venv", "__pycache__", ".ipynb_checkpoints", "dist", "bundle")
            ]
            for filename in filenames:
                path = Path(dirpath) / filename
                relative = path.relative_to(REPO).as_posix()
                if not should_skip(relative):
                    files.append(relative)

    files = [item for item in files if not should_skip(item)]
    return sorted(set(files)), commit, dirty


def copy_course(destination: Path) -> tuple[int, str, bool]:
    files, commit, dirty = course_files()
    copied = 0
    for relative in files:
        source = REPO / relative
        if not source.is_file():
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative.lower().endswith((".cmd", ".bat")):
            copy_windows_script(source, target)
        else:
            shutil.copy2(source, target)
        copied += 1

    missing = [item for item in REQUIRED_COURSE_FILES if not (destination / item).is_file()]
    if missing:
        raise SystemExit("Course snapshot is incomplete; missing: " + ", ".join(missing))
    return copied, commit, dirty


def download(url: str, destination: Path, expected: str) -> None:
    if destination.is_file() and sha256_file(destination) == expected:
        print(f"  cached {destination.name}")
        return

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")
    print(f"  downloading {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "DuckbertCourseBuilder/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response, partial.open("wb") as handle:
            total = int(response.headers.get("Content-Length") or 0)
            done = 0
            last_pct = -10
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                handle.write(chunk)
                done += len(chunk)
                if total:
                    pct = int(done * 100 / total)
                    if pct >= last_pct + 10:
                        print(f"    {pct:3d}%  {done / 1048576:.1f} / {total / 1048576:.1f} MB")
                        last_pct = pct
        actual = sha256_file(partial)
        if actual != expected:
            partial.unlink(missing_ok=True)
            raise SystemExit(f"Checksum mismatch for {url}\n  expected {expected}\n  got      {actual}")
        partial.replace(destination)
    finally:
        if partial.exists():
            partial.unlink(missing_ok=True)


def wheel_files(wheels_dir: Path, cache: Path | None) -> int:
    wheels_dir.mkdir(parents=True, exist_ok=True)
    if cache:
        if not cache.is_dir():
            raise SystemExit(f"Wheel cache not found: {cache}")
        for wheel in sorted(cache.glob("*.whl")):
            shutil.copy2(wheel, wheels_dir / wheel.name)
    else:
        lock = HERE / "requirements-lock.txt"
        requirement = lock if lock.is_file() else HERE / "requirements-windows.txt"
        command = [
            sys.executable, "-m", "pip", "download",
            "--dest", str(wheels_dir),
            "--only-binary=:all:",
            "--platform", VERSIONS["wheels"]["platform"],
            "--python-version", VERSIONS["wheels"]["python"],
            "--implementation", "cp",
        ]
        for abi in VERSIONS["wheels"]["abi"]:
            command += ["--abi", abi]
        command += ["--disable-pip-version-check", "--no-cache-dir", "-r", str(requirement)]
        print("  " + " ".join(command))
        subprocess.run(command, check=True)

    bad = [path.name for path in wheels_dir.iterdir() if not path.name.endswith(".whl")]
    if bad:
        raise SystemExit(
            "The wheel set is not binary-only. These are not wheels: " + ", ".join(sorted(bad))
        )

    incompatible = []
    for wheel in wheels_dir.glob("*.whl"):
        name = wheel.name.lower()
        if "win_amd64" not in name and "none-any" not in name:
            incompatible.append(wheel.name)
    if incompatible:
        raise SystemExit(
            "These wheels are not Windows x64 / pure-Python wheels: " + ", ".join(sorted(incompatible))
        )

    names = " ".join(path.name.lower() for path in wheels_dir.glob("*.whl"))
    for required in ("mujoco-3.17.0", "windows_curses", "pyserial", "jupyterlab", "matplotlib", "ipykernel", "msvc_runtime", "colorama", "pywinpty"):
        if required not in names:
            raise SystemExit(f"Wheel set is missing {required}")
    check_windows_dependencies(wheels_dir)
    return len(list(wheels_dir.glob("*.whl")))


def check_windows_dependencies(wheels_dir: Path) -> None:
    """Fail if a dependency that only exists on Windows has no wheel.

    pip evaluates environment markers on the machine that runs the download.
    A dependency like ``colorama; sys_platform == "win32"`` (ipython) or
    ``pywinpty; os_name == "nt"`` (terminado/jupyter-server) is therefore
    skipped when the bundle is built on Linux or macOS, and only fails later
    on the student laptop with "Could not find a version that satisfies...".
    Evaluate each wheel's metadata the way pip does on the target instead.
    """
    try:
        from packaging.requirements import Requirement
        from packaging.utils import canonicalize_name
    except ImportError:
        try:
            from pip._vendor.packaging.requirements import Requirement
            from pip._vendor.packaging.utils import canonicalize_name
        except ImportError:
            print("  WARNING: packaging is unavailable; skipped the Windows dependency check")
            return

    version = str(VERSIONS["python"]["version"])
    environment = {
        "implementation_name": "cpython",
        "implementation_version": version,
        "os_name": "nt",
        "platform_machine": "AMD64",
        "platform_python_implementation": "CPython",
        "platform_release": "10",
        "platform_system": "Windows",
        "platform_version": "10.0.26100",
        "python_full_version": version,
        "python_version": ".".join(version.split(".")[:2]),
        "sys_platform": "win32",
    }

    present = set()
    for wheel in wheels_dir.glob("*.whl"):
        present.add(canonicalize_name(wheel.name.split("-", 1)[0]))

    missing: dict[str, list[str]] = {}
    for wheel in sorted(wheels_dir.glob("*.whl")):
        package = canonicalize_name(wheel.name.split("-", 1)[0])
        with zipfile.ZipFile(wheel) as archive:
            metadata = next(
                (name for name in archive.namelist() if name.endswith(".dist-info/METADATA")),
                None,
            )
            if metadata is None:
                continue
            text = archive.read(metadata).decode("utf-8", "replace")
        for line in text.splitlines():
            if not line.startswith("Requires-Dist:"):
                continue
            try:
                requirement = Requirement(line.split(":", 1)[1].strip())
            except Exception:
                continue
            if requirement.marker is None or not requirement.marker.evaluate(environment):
                continue
            if canonicalize_name(requirement.name) not in present:
                missing.setdefault(canonicalize_name(requirement.name), []).append(
                    f"{package} needs {requirement}"
                )

    if missing:
        details = "".join(
            f"\n  {name}" + "".join(f"\n    {line}" for line in reasons)
            for name, reasons in sorted(missing.items())
        )
        raise SystemExit(
            "The wheel set is missing dependencies that Windows asks for"
            f"{details}\n"
            "Add each one, pinned, to requirements-lock.txt and rebuild so the\n"
            "installer's --no-index pip run can resolve it offline."
        )
    print("  Windows dependency closure OK")


def write_manifest(payload: Path, course_count: int, commit: str, dirty: bool, wheel_count: int) -> Path:
    python = VERSIONS["python"]
    duckbert = VERSIONS["duckbert"]
    top_level = [
        line.strip()
        for line in (HERE / "requirements-windows.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    manifest = {
        "schema": 1,
        "bundleVersion": dt.datetime.now().strftime("%Y%m%d-%H%M"),
        "createdAt": dt.datetime.now(dt.timezone.utc).isoformat(),
        "course": {
            "commit": commit,
            "dirty": dirty,
            "files": course_count,
        },
        "duckbert": {
            "commit": duckbert["commit"],
            "url": duckbert["url"],
            "sha256": duckbert["sha256"],
            "archive": f"duckbert-{duckbert['commit'][:7]}.zip",
        },
        "python": {
            "version": python["version"],
            "build": python["build"],
            "url": python["url"],
            "sha256": python["sha256"],
            "archive": f"python-{python['version']}.tar.gz",
        },
        "wheels": {
            "count": wheel_count,
            "platform": VERSIONS["wheels"]["platform"],
            "python": VERSIONS["wheels"]["python"],
            "abi": VERSIONS["wheels"]["abi"],
        },
        "requirements": top_level,
        "requirementsLock": "requirements-lock.txt" if (HERE / "requirements-lock.txt").is_file() else None,
    }
    path = payload / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path


def write_checksums(payload: Path) -> int:
    checksum_path = payload / "SHA256SUMS"
    lines = []
    for path in sorted(payload.rglob("*")):
        if not path.is_file() or path == checksum_path:
            continue
        relative = path.relative_to(payload).as_posix()
        lines.append(f"{sha256_file(path)}  {relative}")
    checksum_path.write_text("\n".join(lines) + "\n", encoding="ascii")
    return len(lines)


def verify_bundle(root: Path) -> bool:
    if not (root / "SHA256SUMS").is_file() and (root / "payload" / "SHA256SUMS").is_file():
        root = root / "payload"
    checksum_path = root / "SHA256SUMS"
    if not checksum_path.is_file():
        print(f"not a bundle: {root}")
        return False
    failures = []
    count = 0
    for line in checksum_path.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        expected, _, relative = line.partition("  ")
        path = root / relative
        if not path.is_file():
            failures.append(f"missing {relative}")
            continue
        actual = sha256_file(path)
        if actual != expected:
            failures.append(f"bad hash {relative}")
        count += 1
    if failures:
        print(f"FAILED {len(failures)} of {count} checks:")
        for failure in failures[:20]:
            print("  " + failure)
        return False
    print(f"OK: {count} files verified in {root}")
    return True


def human_size(path: Path) -> str:
    total = sum(item.stat().st_size for item in path.rglob("*") if item.is_file())
    return f"{total / (1024 ** 3):.2f} GB"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=str(HERE / "dist" / "DuckbertCourse-USB"))
    parser.add_argument("--wheel-cache", default=None, help="copy an existing folder of win_amd64 wheels")
    parser.add_argument("--force", action="store_true", help="replace an existing output folder")
    parser.add_argument("--zip", dest="zip", action="store_true", default=True, help=argparse.SUPPRESS)
    parser.add_argument("--no-zip", dest="zip", action="store_false", help="skip the single deployable zip")
    parser.add_argument("--verify", default=None, metavar="PATH", help="verify an existing bundle and exit")
    args = parser.parse_args()

    if args.verify:
        return 0 if verify_bundle(Path(args.verify)) else 1

    out = Path(args.out).resolve()
    if out == REPO or out == HERE or out in REPO.parents or out == Path.home() or out == Path(out.anchor):
        raise SystemExit(f"Refusing to use this as the bundle output: {out}")
    if out.exists():
        if not args.force:
            raise SystemExit(f"Output already exists: {out}\nUse --force to replace it.")
        print(f"Removing old bundle: {out}")
        shutil.rmtree(out)

    payload = out / "payload"
    (payload / "course").mkdir(parents=True)
    (payload / "python").mkdir()
    (payload / "duckbert").mkdir()
    (payload / "wheels").mkdir()

    print("Copying the USB launchers...")
    for name in USB_FILES:
        source = HERE / "usb-template" / name
        if not source.is_file():
            raise SystemExit(f"Missing USB template: {source}")
        if source.suffix.lower() in (".cmd", ".bat"):
            copy_windows_script(source, out / name)
        else:
            shutil.copy2(source, out / name)

    print("Copying the course snapshot (tracked + not-ignored files only)...")
    course_count, commit, dirty = copy_course(payload / "course")
    print(f"  {course_count} files, course commit {commit}{' (dirty)' if dirty else ''}")

    print("Fetching portable Python and the Duckbert snapshot...")
    python = VERSIONS["python"]
    duckbert = VERSIONS["duckbert"]
    python_archive = payload / "python" / f"python-{python['version']}.tar.gz"
    duckbert_archive = payload / "duckbert" / f"duckbert-{duckbert['commit'][:7]}.zip"
    download(python["url"], python_archive, python["sha256"])
    download(duckbert["url"], duckbert_archive, duckbert["sha256"])

    print("Downloading the Windows wheel set...")
    wheel_cache = Path(args.wheel_cache) if args.wheel_cache else None
    wheel_count = wheel_files(payload / "wheels", wheel_cache)
    print(f"  {wheel_count} wheels")

    print("Writing manifest and checksums...")
    write_manifest(payload, course_count, commit, dirty, wheel_count)
    checksum_count = write_checksums(payload)
    print(f"  {checksum_count} files hashed")

    print(f"\nBundle folder ready: {out}")
    print(f"Folder size: {human_size(out)}")
    if not args.zip:
        print('Copy the contents of this folder to the USB and run "1 - Start-Here.cmd".')

    if args.zip:
        archive = out.parent / (out.name + ".zip")
        if archive.exists():
            archive.unlink()
        print(f"Creating single deployable zip: {archive}...")
        # Include the DuckbertCourse-USB folder itself, so extracting the zip
        # gives one clean folder with "1 - Start-Here.cmd" and payload\.
        shutil.make_archive(str(out), "zip", root_dir=str(out.parent), base_dir=out.name)
        digest = sha256_file(archive)
        checksum = archive.with_name(archive.name + ".sha256")
        checksum.write_text(f"{digest}  {archive.name}\n", encoding="ascii")
        print(f"Zip size: {archive.stat().st_size / (1024 ** 3):.2f} GB")
        print(f"Zip SHA-256: {digest}")
        print(f"Checksum:    {checksum}")
        print("")
        print("Deploy: copy this zip to the USB, extract it, open DuckbertCourse-USB,")
        print('        and run "1 - Start-Here.cmd" (option 1 installs).')

    return 0 if verify_bundle(payload) else 1


if __name__ == "__main__":
    raise SystemExit(main())
