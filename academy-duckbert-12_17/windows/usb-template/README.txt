DUCKBERT ROBOTICS COURSE - WINDOWS 11 OFFLINE USB KIT

WHAT THIS IS
  A self-contained installer for the Duckbert robotics course. It needs no
  internet connection and no administrator rights on the target laptop.

  If you see "Offline payload not found", you are running windows\usb-template (the
  template source), not the built bundle. Copy the CONTENTS of
  windows\dist\DuckbertCourse-USB\ to the USB root and run the buttons there.
  Everything is installed under one folder:

      C:\DuckbertCourse

  Nothing is written to system Python, PATH, the registry, services, drivers,
  firewall rules or file associations.

HOW TO INSTALL
  1. Plug this USB stick into the Windows 11 x64 laptop.
  2. Double-click:  1 - Start-Here.cmd   and choose 1 (install).
     (2 - Install Duckbert Course.cmd also works if you prefer a direct shortcut.)
  3. Wait about 3-6 minutes. The installer verifies every file, extracts
     portable Python 3.12, installs the offline wheels, and runs the 12-second
     MuJoCo baseline. It should print:
         SURVIVED 12 s - walked about 0.95 m
  4. Use the desktop shortcut "Duckbert Course", or:
         C:\DuckbertCourse\Start Duckbert Course.cmd

FILES IN THIS FOLDER
  1 - Start-Here.cmd                     single menu: install, verify, remove,
                                         panic, clean-check
  2 - Install Duckbert Course.cmd        install directly, no menu
  3 - Remove Duckbert Course.cmd         [TEACHER / AFTER CLASS ONLY]
                                         normal removal, offers to save outputs
  4 - PANIC - Remove Duckbert Course.cmd [TEACHER / AFTER CLASS ONLY]
                                         permanent removal after typing PANIC
  5 - Verify Clean.cmd                   post-removal footprint check

START-HERE MENU
  1  Install this course on the laptop
  2  Verify the installation
  3  [TEACHER / AFTER CLASS ONLY] Remove the course (normal)
  4  [TEACHER / AFTER CLASS ONLY] PANIC - remove everything now
  5  Verify clean after removal
  0  Exit

WHAT IS ON THE INSTALLED MENU
  - JupyterLab with the six lab notebooks
  - Lab 1 real-robot control over USB
  - Lab 1 real-robot control over Wi-Fi
  - Join the robot to Wi-Fi over USB
  - Offline browser simulator (no GitHub/Node needed)
  - The three HTML slide decks
  - Reset sandbox between groups
  - Environment check and baseline rerun
  - Remove and PANIC remove

HOW TO REMOVE
  Teacher / after class only.
  Normal removal (offers to save student outputs; type REMOVE to confirm):
      C:\DuckbertCourse\Remove Duckbert Course.cmd
      or this USB:  3 - Remove Duckbert Course.cmd

  PANIC removal (type PANIC, then wait through the countdown):
      C:\DuckbertCourse\PANIC - Remove Duckbert Course.cmd
      or this USB:  4 - PANIC - Remove Duckbert Course.cmd

  After removal, run this USB:  5 - Verify Clean.cmd
  It checks the folder, shortcuts, PATH, registry, services, tasks and
  firewall rules for leftovers.

  Before/after install, run C:\DuckbertCourse\Verify Install.cmd for the
  automated verification (menu V), or menu F for the full headless-notebook
  check.

  The uninstaller only deletes the install folder and the shortcut(s) it
  created. For a factory-clean laptop, run the remover and then delete the
  disposable Windows account as planned (or reimage).

NOTES
  - Windows 11 x64 (tar.exe is built in). Switch out of S mode first if the
    laptop is a fresh Windows 11 Home S-mode machine.
  - USB stick: 2 GB minimum; 4 GB recommended.
  - No network is used by the installer. The browser simulator is local.
  - If SmartScreen appears for the .cmd, choose "More info" -> "Run anyway".
  - If a custom install folder is used, pass it to install.ps1/uninstall.ps1
    with -Root; the USB Remove buttons assume C:\DuckbertCourse.
  - Full guide: C:\DuckbertCourse\WINDOWS-README.md after install.
