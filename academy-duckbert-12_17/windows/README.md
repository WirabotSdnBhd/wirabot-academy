# Windows 11 course kit

This folder installs the whole Duckbert course on a Windows laptop **without
touching the system**: no admin rights, no system Python, no PATH or registry
edits, no services, drivers or firewall rules. Everything lives under one
folder, and removal is a folder delete.

The intended deployment is a **fresh Windows 11 x64 laptop** and a **USB
stick**: build the offline bundle once on a machine with internet, copy it to
the USB, then install on the laptops with no network at all.

**Full pilot test protocol:** [`TESTING.md`](TESTING.md). The short version is
install, run `Verify Install.cmd`, run `F` (full verification with headless
notebooks), then the manual Lab 2a/2d and Lab 1 checks, then `5 - Verify Clean.cmd` after
removal.

## What gets installed

| Component | Detail |
| --- | --- |
| Python | 3.12.16 portable (`python-build-standalone`), under `tools\python` |
| Python packages | MuJoCo 3.17.0, matplotlib, JupyterLab, ipykernel, pyserial, windows-curses, Pillow |
| VC++ runtime | Microsoft's VC++ DLLs via the `msvc-runtime` wheel, installed only inside the venv; MuJoCo needs `MSVCP140.dll`, and this avoids a system-wide redistributable install |
| Duckbert | pinned commit `4d0f5d3d4b6340f495b426d909cc4c2824ffc520`, including `dist/assets/robot.xml` and the built browser simulator |
| Course | this repository's tracked course files, under `course` (internal `docs/`, instructor `tools/` and `windows/usb-template/` are not installed) |
| Launchers | menu, JupyterLab, Lab 1 USB/Wi-Fi, offline browser sim, slides, reset, check, remove, PANIC remove |

No Git, Node.js, Arduino IDE or system Python is needed. No system-wide
Visual C++ redistributable is installed either: the `msvc-runtime` wheel places
the required DLLs inside the venv.

## Build the USB bundle

On a machine with internet (Linux, macOS or Windows) and Python 3:

```sh
python3 windows/prepare-bundle.py        # Linux / macOS
python  windows\prepare-bundle.py        # Windows
```

This downloads the pinned portable Python, the Duckbert snapshot and every
Windows wheel, then writes:

```text
windows/dist/DuckbertCourse-USB/
├── 1 - Start-Here.cmd                      <- single entry point
├── 2 - Install Duckbert Course.cmd
├── 3 - Remove Duckbert Course.cmd
├── 4 - PANIC - Remove Duckbert Course.cmd
├── 5 - Verify Clean.cmd
├── README.txt
└── payload/
    ├── manifest.json
    ├── SHA256SUMS
    ├── course/
    ├── python/
    ├── duckbert/
    └── wheels/

windows/dist/DuckbertCourse-USB.zip          <- the single deployable artifact
windows/dist/DuckbertCourse-USB.zip.sha256
```

The zip contains the `DuckbertCourse-USB/` folder. Copy the zip to the USB,
extract it, open `DuckbertCourse-USB`, and run **1 - Start-Here.cmd**. The menu does
install, verify, remove, panic and clean-check from one place.

The zip is created by default. Use `--no-zip` to skip it, `--force` to replace an
existing build, and `--verify PATH` to re-check a bundle (either the USB folder
or its `payload` subfolder). Use `--wheel-cache DIR` to reuse an
already-downloaded wheel folder.

Copy the zip to a FAT32/exFAT USB stick (2 GB minimum, 4 GB recommended),
extract it, open the `DuckbertCourse-USB` folder, and run **1 - Start-Here.cmd**.
The laptop only reads the stick. You can also copy the folder itself if you
prefer.

> **Do not copy `windows/usb-template/` itself to the stick.** That folder is the template
> source and has no `payload/`. If you run its `2 - Install` or
> `5 - Verify Clean` buttons directly, they say the payload/script is missing. The deployable
> folder is `windows/dist/DuckbertCourse-USB/`.
>
> The builder also leaves `windows/usb-template` out of the installed `course\windows`
> copy, so the USB uninstaller buttons exist only on the stick. The USB `3` and
> `4` buttons refuse to run if they are ever copied inside an installed course.

The builder refuses source distributions and non-Windows wheels, and fails if
any required wheel is missing. It also evaluates every wheel's dependency
metadata against a Windows target (`sys_platform == "win32"`,
`os_name == "nt"`), because pip only evaluates those markers on the machine
that downloads: Windows-only dependencies such as `colorama` and `pywinpty`
must be pinned in `requirements-lock.txt` or the offline install would fail on
the laptop. Every payload file is covered by `SHA256SUMS`; the installer
verifies all of them before changing the laptop.

## Install on a laptop

1. Plug in the USB stick and open the extracted `DuckbertCourse-USB` folder.
2. Run **1 - Start-Here.cmd** and choose `1` (install).
3. Wait 3-6 minutes (USB 2.0 is fine).
4. Expect the baseline line:

   ```text
   SURVIVED 12 s - walked 0.95 m
   ```

The install root is `C:\DuckbertCourse`. If `C:\` is not writable, pass a
different `-Root` to `install.ps1`; the USB Remove/PANIC buttons assume the
default.

If SmartScreen appears for the `.cmd`, choose **More info -> Run anyway**. The
installer asks for no elevation and makes no network calls.

## Day-to-day

On the USB, **1 - Start-Here.cmd** is the single entry point. After installation,
use the desktop shortcut **Duckbert Course**, or run
`C:\DuckbertCourse\Start Duckbert Course.cmd`. The installed menu offers:

- **JupyterLab** for the six labs (`lab2a` … `lab2e`, `lab3`).
- **Lab 1 USB** - pyserial + a COM-port shim for the real robot.
- **Lab 1 Wi-Fi** - `tcp://duckbert.local:2323`.
- **Join robot Wi-Fi** - runs the upstream `wifi_join.py` over USB with a COM-port shim (venv Wi-Fi setup before the first walk).
- **Offline browser simulator** - the built `dist/` served with the COOP/COEP
  headers threaded WebAssembly needs. No GitHub, no Node.
- **Slides** - the three local HTML decks.
- **Reset sandbox** - asks `[y/N]`, then restores pristine notebooks/data,
  empties `output/` and removes `.ipynb_checkpoints`; it warns when JupyterLab
  is open. Reload the browser tab and choose **Kernel -> Restart Kernel**
  afterwards so old variables do not linger.
- **Check environment** - versions, COM ports, baseline, optional offscreen
  render test.
- **Verify installation** - automated checks + baseline + simulator headers +
  footprint; `F` also runs four notebooks headless.
- **Open the labs folder** - opens `course\labs`, not `course\windows`.
- **Remove** and **PANIC remove** - shown under a separate **TEACHER ONLY**
  heading in the menu.

Between groups, use **Reset Sandbox**. It does not delete Lab 1 recordings in
`duckbert\control\logs`; Lab 2e needs them.

## Windows-specific fixes

The pinned Duckbert control scripts were written for macOS/Linux. The kit
handles two issues without editing the Duckbert checkout:

- `duckbert_console.py` imports `curses`; native Windows Python does not have
  it, so `windows-curses` is installed in the venv.
- `board_ports()` only globs `/dev/cu.usbmodem*` and `/dev/ttyACM*`. The
  `tools\run-control.py` wrapper replaces it with pyserial COM enumeration,
  preferring Espressif VID `0x303A` and known USB-serial bridges. This matters
  after an ESP32-C3 reset, when the port can return under a new COM number.

The simulator is served locally by `tools\serve-sim.py` (Python stdlib) with
the same cross-origin isolation headers as GitHub Pages. It is laptop-only;
phone controllers would need a LAN server and a firewall rule, which conflicts
with the zero-footprint goal.

## Remove / PANIC

Normal removal:

```text
C:\DuckbertCourse\Remove Duckbert Course.cmd
```

It asks the teacher to type `REMOVE` in all caps, offers to save
`labs\output`, `duckbert\control\logs`, and student `my_gait.json`,
`my_robot.xml` and `*.ipynb` files (into `labs-work` in the Desktop backup
folder), then deletes the install root and its shortcuts. The USB stick has the
same button for a corrupted install. After removal, run `5 - Verify Clean.cmd`
from the USB root to prove the folder, shortcuts, PATH, registry, services,
tasks and firewall rules are clean.

PANIC removal:

```text
C:\DuckbertCourse\PANIC - Remove Duckbert Course.cmd
```

It asks the teacher to type `PANIC` in all caps, then deletes everything after a
5-second countdown (Ctrl+C cancels). Use it when a laptop must be handed back
immediately. The root launcher schedules the final delete outside the folder, so
the `.cmd` file being open cannot block removal.

A new install creates only the **Duckbert Course** Desktop shortcut by default.
Pass `-CreatePanicShortcut` to `install.ps1` on teacher laptops that want the
PANIC shortcut too; the PANIC `.cmd` is always present under the install root.
An unattended removal script can pass `-Force` to `uninstall.ps1` to skip the
typed `REMOVE`/`PANIC` confirmation.

The uninstaller refuses to delete a folder that does not carry the installer
marker, so a user folder named `DuckbertCourse` is not eaten.

### What "no trace" really means

The installer writes nothing outside `C:\DuckbertCourse` except a removable
Desktop shortcut (opt-in `-CreatePanicShortcut` adds a second, teacher-only
shortcut). It makes no PATH, registry, service, driver, firewall or
file-association changes.

Windows itself still records process execution (Prefetch, event logs, USN
journal, Defender history, USB device history), and the browser profile records
local URLs. A script cannot safely erase those. The practical clean sequence is:

1. Run **Remove** (or **PANIC**) *before* deleting the disposable Windows
   account.
2. Delete the disposable account.
3. Reimage if you need a forensic-clean laptop.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `Offline payload not found` | You ran `windows\usb-template\...` (template) instead of the built bundle. Copy `windows\dist\DuckbertCourse-USB\*` to the USB root |
| Installer says payload checksum mismatch | Rebuild the USB bundle, or recopy it; do not use a corrupted stick |
| Antivirus quarantines `python.exe` or a wheel | Restore it and allow the install folder; the payload hashes prove the files are the ones you built |
| SmartScreen blocks the `.cmd` | More info -> Run anyway |
| Windows 11 is in S mode | Settings > System > Activation > Switch out of S mode before installing |
| Smart App Control blocks `python.exe` | Allow the install folder, or turn Smart App Control off on the disposable laptop before class |
| `The syntax of the command is incorrect.` after picking a menu option | The stick was built with LF-only `.cmd` files. Rebuild with the current `prepare-bundle.py` (it forces CRLF) and recopy the bundle |
| Verify stops with `parameter cannot be found that matches parameter name 'and'` | Old bundle: `verify-install.ps1` had a `Test-Path ... -and` parsing bug. Rebuild the bundle; existing installs recover with `-Repair` or a reinstall |
| `tar.exe` missing | It is built into Windows 11; run `sfc /scannow` or repair Windows |
| MuJoCo viewer won't open | Install the laptop vendor GPU driver; use the Lab 2a film cell |
| Replays are slow on a laptop | Set `REPLAYS = False` in `course\labs\duckbert_common.py` and restart the kernel |
| Offscreen GIF fails or `(no replay: ...)` | Check Environment with the render test; RDP/VM machines often lack a GL context |
| No COM port in Lab 1 | Use a data USB cable; close Arduino Serial Monitor; check Device Manager; try the Wi-Fi launcher |
| Wrong COM port picked | Run `start-lab1.ps1 -Port COMx` |
| Lab 1 page says DISCONNECTED | Plug the robot in, or use Wi-Fi; the bridge retries |
| `duckbert.local` does not resolve | Use USB, or pass `-WifiUrl tcp://<robot-ip>:2323` |
| JupyterLab port busy | It picks another port automatically |
| Removal says folder in use | Close Explorer/terminal windows pointing inside it; the scheduled cleanup retries |
| Laptop must be factory clean | Remove/PANIC, delete the disposable account, reimage |

## Validation checklist

Before fleet day, on a fresh Windows 11 x64 laptop or VM with the network
disabled:

- [ ] Run `5 - Verify Clean.cmd` before install; 0 failed.
- [ ] USB installer reports every payload hash OK.
- [ ] Baseline prints `SURVIVED 12 s` at 0.9-1.0 m.
- [ ] `Verify Install.cmd` reports 0 failed.
- [ ] Menu `F` (headless notebooks) reports 0 failed.
- [ ] Lab 2a opens the interactive viewer; the film cell also works afterwards.
- [ ] Replays play under the experiment cells and the pictures show (see `TESTING.md`).
- [ ] Lab 1 drives the real robot over USB; the ● record button writes to
      `duckbert\control\logs`.
- [ ] Lab 2e charts a real recording.
- [ ] Offline browser simulator loads (`crossOriginIsolated` is true).
- [ ] Slides open from disk.
- [ ] Reset restores the sandbox.
- [ ] Remove deletes the root and the Desktop shortcut; a fresh install still
      works afterwards.
- [ ] `5 - Verify Clean.cmd` after removal reports 0 failed.
- [ ] A before/after check shows no PATH, registry, installed-program, service,
      driver or firewall changes.

## Updating

The laptops do not run `git pull`. Build a new USB bundle from the updated
course, then either use `-Repair` on each laptop or run Remove followed by a
fresh install. `-Repair` stops running toolkit processes first (so locked
venv/JupyterLab files do not fail the repair), keeps `labs\output` and Lab 1
recordings, and recreates the venv and course files.

## Files

| File | Purpose |
| --- | --- |
| `install.ps1` | Offline installer |
| `uninstall.ps1` | Normal and panic remover |
| `common.ps1` | Shared helpers, env redirection, process/shortcut cleanup |
| `menu.ps1` | Control panel |
| `start-*.ps1` | JupyterLab, Lab 1, local simulator |
| `join-wifi.ps1` | USB Wi-Fi setup for the real robot |
| `reset-sandbox.ps1` | Pristine reset between groups |
| `check-environment.ps1` | Support report and baseline |
| `verify-install.ps1` | Automated post-install verification; `-RunNotebooks` for the full check |
| `verify-clean.ps1` | Post-removal footprint checker (run from USB) |
| `TESTING.md` | Pilot-laptop test protocol and expected results |
| `open-slides.ps1` | Deck picker |
| `py/run-control.py` | Windows COM shim around the upstream Lab 1 bridge |
| `py/wifi-join.py` | Windows COM shim around the upstream Wi-Fi join script |
| `py/serve-sim.py` | COOP/COEP static server for the browser simulator |
| `py/smoke.py` | Installer baseline test |
| `py/render-test.py` | Offscreen GIF renderer test |
| `requirements-windows.txt` | Top-level Windows dependencies |
| `requirements-lock.txt` | Exact 111-package Windows wheel set used by the validated bundle |
| `versions.json` | Pinned Python/Duckbert URLs and hashes |
| `prepare-bundle.py` | Builds the offline folder and the single deployable zip |
| `usb-template/1 - Start-Here.cmd` | One menu on the USB: install, verify, remove, panic, clean-check |
| `launchers/` | Root `.cmd` files copied by the installer |
| `usb-template/` | USB-root `.cmd` files and README |
