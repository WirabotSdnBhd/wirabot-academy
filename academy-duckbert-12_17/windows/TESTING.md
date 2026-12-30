# Testing and verifying the Windows 11 kit

Use one fresh Windows 11 x64 laptop as the pilot. The goal is to prove four
things before touching the rest of the fleet:

1. the installer works offline and needs no admin rights;
2. all six labs and Lab 1 work;
3. removal leaves no installer footprint;
4. a second install still works afterwards.

Allow 30-45 minutes for the first full pass.

## 0 · Before you start

On the laptop:

- Windows 11 x64, not S mode. If it is S mode: **Settings > System > Activation >
  Switch out of S mode**, then reboot.
- Smart App Control may block unsigned portable executables on a fresh install.
  If it blocks `python.exe`, allow the install folder or turn it off on this
  disposable laptop.
- 3 GB free on `C:`.
- USB stick with `windows/dist/DuckbertCourse-USB.zip` extracted, or the
  contents of `windows/dist/DuckbertCourse-USB/`. Open the
  `DuckbertCourse-USB` folder and use **1 - Start-Here.cmd**.
  Do **not** copy `windows/usb-template/` itself; that is the template source and has no
  `payload/`. If you see “payload not found”, you are running the template.
- Robot, charged battery, and a **USB data cable** (not a charge-only cable).
- Optional: venue Wi-Fi name/password if you want to test the Wi-Fi path.

### Establish a clean baseline

Plug in the USB stick. Open `DuckbertCourse-USB` and run **1 - Start-Here.cmd**.
Before installing, choose:

```text
5  Verify clean after removal
```

On a fresh laptop this should report **0 failed**. It checks that there is no
`C:\DuckbertCourse`, no Duckbert shortcut, no PATH/registry/service/firewall
footprint. This also proves the checker works before you rely on it later.

Expected warnings on a fresh machine:

- `Jupyter profile folders` if someone has already used Jupyter on it;
- `Windows execution history` is informational only.

If there are FAIL lines now, fix or note them before installing.

## 1 · Install

1. Run **1 - Start-Here.cmd** on the USB and choose `1 Install this course`.
2. Expect the payload verification, Python extraction, wheel install and smoke
   test to take roughly 3-8 minutes depending on the stick and laptop.
3. The final lines must include:

   ```text
   Baseline OK: SURVIVED 12 s
   Duckbert course installed.
   ```
   and the summary should show **≈ 0.95 m** walked.

If it fails, stop and collect:

```text
C:\DuckbertCourse\logs\install-*.log
```

Nothing system-wide is installed, so a failed attempt can always be removed with
the USB `3 - Remove Duckbert Course.cmd` or `4 - PANIC - Remove Duckbert Course.cmd`.

## 2 · Quick automated verification

Double-click the new desktop shortcut **Duckbert Course**, then choose:

```text
V  Verify this installation
```

Or run:

```text
C:\DuckbertCourse\Verify Install.cmd
```

This runs the fast checks (2-3 minutes):

- Windows 11 build, S mode;
- install marker and required files;
- portable Python + venv;
- MuJoCo, matplotlib, JupyterLab, pyserial and `windows-curses` imports;
- Lab 1 control module import and the 12 s baseline;
- the VC++ runtime DLLs MuJoCo needs;
- the offline simulator's HTTP/COOP/COEP headers and WASM MIME type;
- Lab 1/Wi-Fi helper argument parsing and COM-port enumeration;
- desktop shortcuts and root launchers;
- PATH, user environment, Add/Remove Programs, services, scheduled tasks and
  firewall-app-rule footprint.

Expected result:

```text
RESULT: N passed, 0 failed, M warning(s)
Installation verification passed.
```

Expected warnings on a laptop with no robot attached:

- `COM ports - none found; connect a robot over USB to test Lab 1`;
- `Headless notebooks - not run`;
- `Labs 2a and 2d - manual`.

The log is under `C:\DuckbertCourse\logs\verify-*.log`.

### Full automated verification

For the fleet dry run, run the four headless notebooks as well. From the menu
choose:

```text
F  Full verification (headless notebooks)
```

or run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\DuckbertCourse\tools\verify-install.ps1" -RunNotebooks
```

This executes `lab2b`, `lab2c`, `lab2e` and `lab3` with `jupyter nbconvert`, writes the
executed notebooks to `logs\notebooks-<timestamp>\`, then resets the sandbox.
It should finish with **0 failed**. `lab2a` and `lab2d` are deliberately manual because
they open a viewer / are checked by eye.

## 2b · Remote verification over SSH (optional)

A tester off-site can drive the whole automated pass on Windows 11. Enable the
server once, in an **elevated** PowerShell on the laptop:

```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Set-Service sshd -StartupType Automatic; Start-Service sshd
New-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name DefaultShell `
  -Value "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Force
```

Three things that cost an hour if you meet them cold:

- An account in `Administrators` does **not** read `%USERPROFILE%\.ssh\authorized_keys`.
  The default `sshd_config` sends it to
  `C:\ProgramData\ssh\administrators_authorized_keys`, and that file must carry
  `icacls <file> /inheritance:r /grant *S-1-5-32-544:F /grant *S-1-5-18:F` or
  the key is ignored **without an error in the log**.
- A Windows OpenSSH session runs with an **elevated token**. Installing over SSH
  therefore cannot demonstrate the "needs no admin rights" claim; log in as a
  standard local user for that.
- Drive the `.ps1` entry points, never the `.cmd` menus: they block on `set /p`
  and `pause`, and a menu fed by a pipe needs CRLF input.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<stick>\payload\course\windows\install.ps1" -BundlePath "<stick>\payload"
powershell -NoProfile -ExecutionPolicy Bypass -File C:\DuckbertCourse\tools\verify-install.ps1 -NoPause -RunNotebooks
powershell -NoProfile -ExecutionPolicy Bypass -File C:\DuckbertCourse\tools\uninstall.ps1 -Force -KeepOutputs
powershell -NoProfile -ExecutionPolicy Bypass -File "<stick>\payload\course\windows\verify-clean.ps1" -NoPause
```

Shortcuts and the `%USERPROFILE%` checks follow the account you log in as, so
install as the user who will actually use the laptop. The GUI checks — Lab 2a's
viewer, the Edge simulator, the Lab 1 record button — cannot run in an SSH
session and stay manual.

## 3 · Manual notebook checks

Open **Start JupyterLab.cmd** and run the cells top to bottom. Use the plain
Python 3 kernel.

### Lab 2a · First flight

- Run the `TURN` dial cell, then the viewer launch cell. A MuJoCo window opens and the robot walks, drawing an orange ground trail behind him and a red heading arrow.
- Change `TURN` in the dial cell (try `1.0` to straighten his natural right arc, `2.0` to veer left, or `-1.0` to hug the right arc tighter), re-run the dial cell, then run the launch cell again.
- Close the window and run the no-window film cell **in the same notebook**. The
  walk should play under the cell and `labs\output\flight.gif` should appear.
  (This checks drawing still works after the viewer has been open.)
- If the viewer cannot open, install the laptop vendor GPU driver; the GIF
  fallback is the safety net.

### Replays and pictures (all notebooks)

- Every notebook shows its still pictures (no broken-image icons).
- Every experiment cell prints its score, then a replay plays under it
  (lab 2e: two puppets above the chart). Time it on this laptop: more than about
  5 s after the score is too slow.
- No cell dumps a wall of numbers under it.

### Lab 2b · Five dials

- Baseline cell: `SURVIVED 12 s - walked about 0.95 m`.
- Double the stride: `FELL`.
- Deep crouch: `FELL`.
- Period ×0.9 and ×0.8: faster and still survives; ×0.7 falls.

### Lab 2c · Make him fall

- `SHOVE = 2, 3, 4`: survives.
- `SHOVE = 4.5, 5`: falls.
- The gyro trace saves to `labs\output\gyro_trace.png`.

### Lab 2d · Bigger feet

- In the foot-dial cell set `FOOT_LENGTH_MM = 110` and `FOOT_WIDTH_MM = 70`.
- Re-run the notebook: he survives larger shoves but moves only about `0.30 m`
  (walking on skis).
- The replays show large orange plates under his feet.
- The last code cell plays and saves `clown_feet.gif` (or opens the viewer when there is no offscreen
  renderer); optionally confirm he shuffles rather than walks.

### Lab 2e · Model vs reality

- With a Lab 1 recording present, the chart uses the newest real CSV.
- Without one, it uses `demo_walk.csv`.
- The chart renders one row per joint (6 joints + gyro, 7 stacked panels) over the first `ZOOM_S = 3.0` seconds. On the bundled demo, `NOISE = 1.0` adds synthetic servo chatter (`NOISE = 0` shows the clean synth), and raising `SERVO_LAG_MS` (try `40, 80, 120`) visibly shifts the orange trace late.

### Lab 3 · Be the controller

- `ROLL_GAIN = 0`: `FELL` after about `5.5 s`.
- Wave-recipe chart cell: draws the 4-panel movement story (foot airborne bars, left hip wave, left knee wave, left leg pose strip).
- Optional stretch cells: 40-try random search (`TRIES = 40`) runs in a few seconds; double-time wave cell (`WHICH = 1`, knee double-time off) falls after about `4.7 s`.
- `ROLL_GAIN = 0.4`: survives, about `0.89 m`.
- Bonus `P_FACTOR = 0.85` with gain 0.4: about `0.98 m`.
- Values can vary slightly with the runtime; MuJoCo is pinned to 3.17.0.

## 4 · Lab 1 real robot

1. Check Device Manager: the ESP32-C3 should appear as a COM port when the robot
   is connected by a data USB cable.
2. Run **Start Lab 1 - Real Robot.cmd** (or menu option 2).
3. The browser opens `http://localhost:8080/` (or the next free port).
4. Press **Wake up**, then hold ▲. He walks; ⟲ ⟳ turn; release to stop.
5. Hit **● record** during one walk, then stop. A CSV should appear in:

   ```text
   C:\DuckbertCourse\duckbert\control\logs\walk_*.csv
   ```

6. Run the Lab 2e notebook and confirm it can chart the real recording.
7. Close the Lab 1 window before starting `duckbert_console.py` or Wi-Fi setup;
   only one program can hold the serial port.

If there is no COM port:

- try a different USB cable/port (must be data, not charge-only);
- close Arduino IDE Serial Monitor or anything else using the port;
- check Device Manager for a missing driver;
- use the Wi-Fi path instead.

### Wi-Fi path (optional)

1. Run **Join Robot Wi-Fi.cmd** (menu `J`). It uses the USB COM port and asks for
   the 2.4 GHz WPA2 network name and hidden password.
2. Then run **Start Lab 1 - Wi-Fi.cmd**.
3. If `duckbert.local` does not resolve on Windows, use USB for the lesson; the
   course itself recommends USB for walking.

## 5 · Offline browser simulator and slides

### Simulator

1. Run **Start Browser Sim.cmd** (menu 4).
2. Edge opens `http://127.0.0.1:8768/`.
3. Walk with WASD/arrows; space pauses.
4. In DevTools > Console, `crossOriginIsolated` should be `true`. This proves the
   COOP/COEP headers are working and the threaded WASM will run.
5. Close the server window when done.

No GitHub and no Node.js are involved.

### Slides

1. Run **Open Slides.cmd** (menu 5).
2. Open deck 1, 2 and 3.
3. Check arrow/space navigation, `F` fullscreen, `N` notes, and that the GIFs load.
4. All three decks are local HTML files.

## 6 · Reset between groups

1. Edit `labs\my_gait.json` or a notebook cell.
2. Run **Reset Sandbox.cmd** (menu 6).
3. If JupyterLab is open, expect the save-conflict warning; answer `y` at the
   `Reset all notebooks, my_gait.json and my_robot.xml to pristine? [y/N]` prompt.
4. Confirm the edit is gone, `labs\output\` is empty except `.gitkeep`,
   `labs\.ipynb_checkpoints\` is gone, and `duckbert\control\logs\` still
   contains the Lab 1 recording for Lab 2e.
5. Reload the JupyterLab browser tab and choose **Kernel -> Restart Kernel**.

`verify-install.ps1 -RunNotebooks` calls the reset with `-Force`, so it never
waits for the prompt.

## 7 · Reboot test

Restart the laptop. Do not reinstall. Then:

- launch **Duckbert Course** from the desktop;
- start JupyterLab;
- run the Lab 2b baseline cell;
- start the offline simulator.

This proves nothing depended on the installer process or a temporary PATH.

## 8 · Remove, verify, reinstall

### Normal removal

1. Run **Remove Duckbert Course.cmd** from the root (or `3 - Remove Duckbert Course.cmd` on the USB).
2. Type `REMOVE` in all caps at the teacher confirmation prompt.
3. Answer **yes** to saving student outputs.
4. Confirm it says removed and that the folder and the **Duckbert Course**
   desktop shortcut are gone (the PANIC shortcut is only present if the install
   used `-CreatePanicShortcut`).
5. Check the Desktop for `Duckbert outputs <timestamp>\` containing
   `labs-output`, `lab1-recordings` and/or `labs-work` (edited `my_gait.json`,
   `my_robot.xml` and `*.ipynb`).

### PANIC removal

1. Reinstall from the USB.
2. Run **PANIC - Remove Duckbert Course.cmd** (or `4 - PANIC - Remove Duckbert Course.cmd` on the USB).
3. Type `PANIC` in all caps at the teacher confirmation prompt.
4. Wait through the 5-second countdown without cancelling.
5. Confirm `C:\DuckbertCourse` and the desktop shortcut(s) disappear.
6. Confirm the USB stick itself is untouched.

### Verify clean

From the USB run **1 - Start-Here.cmd** and choose:

```text
5  Verify clean after removal
```

Expected:

```text
RESULT: 0 failed, ...
No installer footprint found. This laptop is clean at the software level.
```

What it checks: root, processes, desktop shortcuts, user/machine PATH, user
environment, Add/Remove Programs, services, scheduled tasks, firewall
application rules, and leftover `duckbert-remove-*.ps1` cleanup files. The
process check ignores `powershell.exe`, `cmd.exe`, `conhost.exe` and
`explorer.exe` so the verifier's own shell is not reported as a leftover, and it
waits 3 seconds and re-checks once if the root still exists in case scheduled
background cleanup is finishing.

Expected warnings:

- `Jupyter profile folders` if Jupyter was launched outside the launchers;
- `Windows execution history` is informational.

If there are FAIL lines, stop and report them before handing the laptop back.
Then delete the disposable Windows account (run removal first), and reimage if
you need a forensic-clean machine.

## 9 · What to send if something fails

Include:

- which step failed;
- `C:\DuckbertCourse\logs\install-*.log`;
- `C:\DuckbertCourse\logs\verify-*.log`;
- Windows edition/build from `winver`;
- whether the robot was connected over USB and which COM port appeared;
- a screenshot of the failing output.

The scripts are designed to be re-run; `Verify Install` and `Verify Clean` do not
change the installation.

## Quick command reference

```text
1 - Start-Here.cmd                     single USB menu: install/verify/remove/panic/clean
2 - Install Duckbert Course.cmd        direct install shortcut
3 - Remove Duckbert Course.cmd         [TEACHER / AFTER CLASS ONLY] normal removal (USB)
4 - PANIC - Remove Duckbert Course.cmd [TEACHER / AFTER CLASS ONLY] permanent removal (USB)
5 - Verify Clean.cmd                   post-removal footprint check (USB)
Start Duckbert Course.cmd              installed course menu
Verify Install.cmd                     fast automated verification
Remove Duckbert Course.cmd             [TEACHER ONLY] normal removal (installed)
PANIC - Remove Duckbert Course.cmd     [TEACHER ONLY] permanent removal (installed)
```

```powershell
# full verification, including headless notebooks
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\DuckbertCourse\tools\verify-install.ps1" -RunNotebooks

# fast verification
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\DuckbertCourse\tools\verify-install.ps1"
```
