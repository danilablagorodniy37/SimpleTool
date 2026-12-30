# SimpleTool

A Windows 10 and 11 tweaker for privacy, system features, File Explorer and the taskbar, with a memory limiter
for programs such as Chrome and Discord, a troubleshooting check for lags, crashes and conflicts, an uninstaller
that finds what programs leave behind, missing components and program updates, what takes the disk space, and a
startup manager. Tick the tweaks you want, press **Apply**, and
press **Revert** to put the original values back.

> **Beta.** This is a test version and it is not stable yet. Use it at your own risk.

**Download:** [blagotech.uk/simpletool](https://blagotech.uk/simpletool/) or the
[latest release](https://github.com/danilablagorodniy37/SimpleTool/releases/latest) on GitHub.

On the first run SimpleTool shows its [terms of use](TERMS.md) and works only after you accept them.
They are shown again if they change; the sidebar has a link to read them at any time. What changed
in each version is in the [changelog](CHANGELOG.md).

SimpleTool asks blagotech.uk for the number of the latest version once a day (this can be turned off) and when you
press **Check for updates** in the **Help** menu at the top of the window. The other things that go online are the
buttons of the [Packages](#packages) page and the connection test of Troubleshooting. The same menu has
**What's new** (also shown once after an update) and **Report a problem**: bug reports go to service@blagotech.uk
with the PC's specifications filled in.

The interface is in English, Russian and Ukrainian, with three colour themes (Navy, Midnight and
Light). SimpleTool picks the language of Windows; switch language and theme in the top right corner.

## System overview

At startup SimpleTool scans the system and shows which Windows services related to telemetry,
location, performance, Xbox and security are on, off or not installed; a running service carries a
blue bar along the left edge of its card. If something cannot be read,
it says why and how to fix it (usually: run as administrator). Every tweak and service has a
detailed explanation, and each tweak lists exactly which registry values, services and tasks it
changes and their current state.

## Troubleshooting

The **Troubleshooting** page looks for the usual causes of lags, freezes, crashes and conflicts. It only
reads: nothing is changed, and nothing about the PC leaves it. The check runs the first time the page is opened;
**Scan again** repeats it. The quick checks take a few seconds, then the live tests take about two minutes: half a minute of watching the whole PC, a minute of full processor load, the drive's read speed and a
connection test that pings the router and two internet addresses. The window stays usable meanwhile, and the
scan screen shows each part as it finishes. Run the check during a game or right when the PC slows down: what
happens during the watch goes into the findings. Every finding says what it means and how to fix it, and most
have a button that opens the right Windows tool or settings page.

| Group | What is checked |
|---|---|
| Performance | memory use and the programs that take most, installed memory and memory Windows cannot use, one memory module, mixed modules or a kit below its rated speed, memory held by drivers (a leak), the page file and the commit limit with the low-memory warnings Windows logs, processor load and its top programs, hardware interrupts that keep a processor busy, the microcode of Intel 13th and 14th Gen processors, AMD's driver for Ryzen 9 X3D processors, the power plan, the power mode, turbo boost and processor caps, a processor that never rests and sleep taken away, the graphics driver (or none: the Microsoft Basic Display Adapter), a disabled graphics card, a monitor plugged into the processor's graphics while a graphics card is installed, a card on too few PCIe lanes, programs set to the power-saving graphics, Resizable BAR turned off for a card that has it, GPU scheduling turned off (DLSS Frame Generation needs it), a network card whose speed is set by hand, the refresh rate, the desktop running out of video memory, startup programs and what each costs at the start, what slows the start and the shutdown of Windows (as Windows measures it), several lighting programs at once, background game recording, the network settings Xbox games need (Teredo, the IP Helper service, merged services) and IPv6 turned off, boot options that limit processors or memory, test mode, kernel debugging, a forced HPET timer, Driver Verifier and disabled graphics driver recovery, a desktop slowed down by its firmware, time since the last restart, programs and drivers with documented problems (Nahimic and Sonic Studio, the inpoutx64 driver, Killer and cFosSpeed, an old RivaTuner next to Overwolf, VMware under core isolation, unwanted "optimizers" and "repair tools") |
| Drives | free space, drive health as NVMe drives and hard disks report it themselves, SSD wear (as administrator), Windows on a hard disk, eMMC, a memory card or a USB drive, TRIM turned off for an SSD, an NVMe drive on fewer PCIe lanes or an older generation than it supports, file system errors Windows found, drive and file system errors in the event log, temporary files and who fills them, the servicing log fault that fills the disk |
| Stability | blue screens and what their stop codes usually mean, sudden shutdowns (with the power button held, or a hang while shutting down or going to sleep), program crashes and hangs and the module they crash in (overlays, the graphics driver, the drive, unstable memory or processor settings), graphics driver crashes, NVIDIA driver errors and graphics engine hangs, hardware (WHEA) errors, the last Windows Memory Diagnostic, devices with driver problems or resource conflicts, services that keep failing, important services disabled by "optimization" tools, parts of Windows removed by "debloat" tools (the Store, Windows Security, App Installer, WebView2), damaged system files (as administrator), the recovery environment turned off, WMI not answering or damaged, a clock Windows cannot synchronise, an old or missing Visual C++ runtime, components the installed programs and games need and this PC lacks, environment variables (PATH without the Windows folders or too long, dead and repeated entries, a TEMP folder that does not exist, JAVA_HOME without Java or with another one than PATH starts), the Media Feature Pack on N editions, battery wear and charge cycles, crash reports that browsers, Electron apps, Steam and game launchers keep outside the Windows log, hangs recovered without a blue screen (live kernel dumps), the dump files of blue screens and of program crashes |
| Protection, updates and network | antivirus (none, out of date, or two at once), threats Microsoft Defender did not remove, exclusions Microsoft names as mistakes and Tamper Protection turned off, UAC, the Spectre and Meltdown mitigations, SmartScreen and the internet mark of downloaded files turned off, Microsoft Defender policies and Windows Security hidden, programs blocked from starting and tools locked by policies, security software blocked in the firewall or by untrusted certificates, the blocklist of vulnerable drivers turned off, memory integrity and its cost in games, UEFI, Secure Boot and TPM 2.0 for anti-cheats and the Secure Boot certificates of 2023, Windows Update (turned off, blocked by policies or another server, paused for months, idle, or updates that keep failing), a pending restart, the end of support of this version of Windows, versions of widespread programs with known vulnerabilities (first the ones used in attacks) and versions their makers no longer fix, IP address conflicts and a wired connection at 100 Mb/s, the firewall turned off, SMB1, Remote Desktop without Network Level Authentication or with RDP Wrapper, a proxy server, the hosts file, browser settings forced by policies, root certificates added beyond Microsoft's program, the Guest account or the built-in Administrator turned on, hidden accounts and a stored sign-in password, remote control programs, BitLocker and its recovery key |
| Live tests | half a minute of watching the PC once a second: pauses of the whole system (a thread at the highest priority that notes how late it wakes up) and the processor time drivers take in interrupts, every drive's load and answer time with the program that read and wrote most when a drive answered late, the lowest free memory and seconds of swapping, the processor at its limit, one core at 100%, its speed under load and Windows slowing it to cool it, each graphics adapter's load and video memory, programs that stop responding and what their window thread waits for (another program, a network share, the network, a lock, a deadlock) read the moment they are seen stuck; a minute of full processor load with its speed read every second (holds, settles from turbo, fades as it warms up, held back from the start; a note on battery); the drive's read speed past the cache (large reads in a row and small reads at random places: very slow, an SSD that reads like a hard disk, an NVMe drive below its class); the router and two internet addresses pinged side by side (lost pings, delay, jitter, a name lookup, the Wi-Fi signal) to tell a problem inside the home from one on the line; mapped network drives whose server does not answer |

Findings are **Problem**, **Warning**, **Note** or **OK**; what could not be read is listed as **Not checked**
with the reason. Most checks work without administrator rights.

## What it changes

| Category | Tweaks | Examples |
|---|---|---|
| Privacy | 13 | Windows and NVIDIA telemetry, advertising ID, settings sync, data collection tasks, location |
| System | 11 | startup delay, AutoPlay, Ctrl+Shift layout switch, classic Photo Viewer, automatic registry backup, detailed sign-in messages, pointer acceleration, Sticky Keys prompts, lock screen tips |
| File Explorer | 9 | file extensions, This PC on Win+E, long paths, recent files history, menu delay, no Store in Open with, no Spotlight icon |
| Taskbar and Start | 10 | Start on the left, Task View and search buttons, Widgets, labels on taskbar buttons, End task, seconds in the clock, tips and account notifications in Start, web results in search |
| Context menu | 11 | classic Windows 11 menu, Copy to and Move to folder, take ownership, block a program in the firewall, file checksums, copy image, This PC tools |

Every tweak shows its current state: **Applied**, **Partly**, **Not applied**, or **Not found**
when the service or task it targets is not on this PC. Applied tweaks carry a teal bar along the left edge
of their card, and each page starts with how many of its tweaks are applied.

**Recommended** at the top of a page ticks the tweaks marked with a star: each turns off something that only sends
data, nags, shows ads or is a known risk, and no feature goes with it. Nothing changes until you press **Apply**.

The search field under the logo (**Ctrl+F**) finds tweaks on every page by the words of their name, description or
details; the results are grouped by page and can be ticked and applied right there. **Esc** goes back.
**Tweak set** on the System snapshots page saves the applied tweaks to a file; **Apply a set…** on another PC shows
the tweaks of that file not applied there yet and applies them after the usual restore point check.

**F5** reads the page again (the overview, Troubleshooting, Programs, Packages, Startup, Disk space) and **Ctrl+A** ticks every tweak of
the page.

## Programs

The **Programs** page lists the installed programs with their own icons (from the program's entry, the icon
Windows Installer keeps for it, or its exe), publisher, version, size and installation date. Search by name or
publisher, and order by name, size or date.

**Uninstall** works like full uninstallers such as Reg Organizer:

1. A Windows restore point first, by the same rule as **Apply**.
2. The program's own uninstaller, which knows what it installed. SimpleTool waits for it and for the copies of
   itself it starts (Inno Setup and NSIS uninstallers quit at once and leave the work to a copy in the temporary
   folder): they run in a job object, which counts them. Windows Installer products are removed with
   `msiexec /x`, not through the repair screen their entries often open.
3. A search for what is left: folders named after the program in Program Files, ProgramData and AppData (Local,
   Roaming, LocalLow and Local\Programs), directly or in its publisher's folder; its install folder; Start menu
   folders and shortcuts, and desktop shortcuts, that lead nowhere now; registry keys named after it under
   Software (its publisher's whole key when nothing else of the publisher is there); startup entries and App
   Paths that start its removed files; its entry in the list, if the uninstaller left it.
4. The list of leftovers, each with a tick box. Registry keys are exported to .reg files before they are deleted,
   removed values are written down, and files and folders go to the Recycle Bin. **Saved copies** opens
   `%LOCALAPPDATA%\SimpleTool\uninstalled`.

Leftovers are matched by the program's own names, never by parts of words. A name another installed program
shares or begins ("python" belongs to every Python), short and generic names, Windows and user folders, the
folders of other installed programs and the folders that hold them, and shared registry keys (Microsoft,
Classes, Policies and the like) are never offered. Files on network drives are not checked: a share that is not
there could keep the list waiting.

An entry whose uninstaller is already gone gets **Remove leftovers**. Programs Windows marks as not removable
(Microsoft Edge) have no button.

Tick several programs to uninstall them together with **Uninstall selected** at the bottom of the window: after one
restore point check their uninstallers run one after another in a window that shows each program's state and can
stop after the current one, and then everything they left is shown in one list, under each program's name. **Open
file location** opens a program's folder in File Explorer with its exe selected. After an uninstall or a refresh
the list stays where it was scrolled to.

SimpleTool remembers the list it read (`%LOCALAPPDATA%\SimpleTool\programs.json`, never sent anywhere). When a
program disappears from it because it was removed through Windows settings or its own uninstaller, SimpleTool
looks for what it left, and if something is there, lists the program at the top of the page with **Remove
leftovers** and **Hide**.

### Microsoft Store apps

The switch at the top of the page shows the **Microsoft Store apps** of this account instead: the apps that have
an entry in Start, with their own names (in the language of Windows) and logos, publisher, version, size and the
date of the installed version. Search, order and ticks work as for programs. **Uninstall** removes an app for this
account with `Remove-AppxPackage`, and **Uninstall selected** removes the ticked ones one after another; Windows
deletes their data itself, so there are no leftovers to look for. No restore point is made: System Restore does not
bring Store apps back, and Microsoft Store can install any of them again. Frameworks, codecs, language packs, shell
extensions of desktop programs and the parts of Windows that come as packages are not listed, and neither are the
packages Windows relies on: Microsoft Store, Windows Security, App Installer, the Xbox sign-in, Microsoft Edge and
the runtimes apps share. Store apps need no administrator rights; when SimpleTool runs as another account than the
one signed in, it says so instead of listing that account's apps.

Programs installed for every account are removed with administrator rights, and those installed for one
account without them.

## Packages

The **Packages** page has three views.

**Missing components** reads the installed programs, the games of Steam and Epic Games, and the programs with a
Start menu shortcut: which libraries each exe loads at its start (its import table and those of the libraries next
to it), which .NET its `runtimeconfig.json` asks for, and whether Windows finds them. Only libraries of known
packages are judged: Visual C++ 2005 to 2026, .NET and ASP.NET Core, .NET Framework 3.5, the DirectX runtime of June
2010, OpenAL and PhysX. A missing one is named with the programs that need it and installed with one button; under it
is the list of what is installed, who uses it and whether it still gets fixes. Nothing is started and nothing goes
online for this. A game that was only unpacked is in no list: **Add a folder**.

**Program updates** asks winget, the package manager of Windows, for newer versions of the installed programs, only
when you press the button. Update one, or tick several and update them one after another in a window that shows each
program's state. Versions with a known vulnerability come first; test versions and new main versions are marked, and
**Select all** leaves them out. **Hide** skips one version until the next one comes out. SimpleTool installs only
from winget's own catalogue, which checks every download, and asks for a restore point first.

**Windows and drivers** shows the updates and drivers Windows Update has for this PC and has not installed.
SimpleTool only lists them; the buttons open the right page of Settings.

## Startup

The **Startup** page lists the programs that start when you sign in, from the same places Task Manager reads: the
Run keys of the account and of the PC (64-bit and 32-bit programs), the Startup folders of the account and of
every account, and the startup tasks of Microsoft Store apps. Each has its icon, publisher, where it starts from and
the command it runs, and, with administrator rights, what it costs at sign-in as Windows measured it over the last
starts (processor time and data read, the programs it starts included); a heavy one is marked **High impact**.
Show all, only those that are on, or only those that are off.

The switch turns a program off the way Task Manager and Settings do: its own entry is not touched, Windows keeps the
choice next to it (`StartupApproved`, or the state of a Store app's task), so the program can be turned on again at
any time and its own settings still find their entry. The change takes effect at the next sign-in. Programs that
start for every account are changed with administrator rights; tasks a policy sets are shown as such.

An entry whose file is gone starts nothing: it is listed first with **Remove entry**. A registry value is saved to
`%LOCALAPPDATA%\SimpleTool\startup-removed.json` before it is deleted, and a shortcut goes to the Recycle Bin.
Troubleshooting's startup findings open this page.

## Disk space

The **Disk space** page reads the names and sizes of all files on a drive (a million files take about a quarter of a
minute on an SSD) and sorts what it finds: what can be cleared (temporary files, caches of browsers, games and
development tools, crash dumps), what is yours to decide (the Recycle Bin, phone backups, recordings, Docker, AI
models, emulators) and what Windows needs. Every place says what it is and has the tool or the official command that
frees it properly. Under them are the largest other folders and the largest files. Sizes are what files really take:
files that are only in the cloud count as nothing, links are not counted twice. SimpleTool deletes nothing here.

## Memory limiter

The **Memory limiter** page keeps chosen programs within a RAM limit. SimpleTool lists the programs
installed on this PC (from Start menu shortcuts, the installed programs list and known Microsoft Store
apps), with the ones running now first and the memory they use. Pick one, or choose any running
program, then set the limit and the mode:

- **Soft** (default). The limit is for the whole program, all of its processes together. When it is
  exceeded, SimpleTool trims the working sets of the largest processes first until the program is
  back under the limit, and leaves the program alone while it stays within it.
- **Hard.** Windows caps the RAM of every process of the program (a hard working-set maximum). It
  holds the limit firmly, but a program that really needs more memory can slow down. SimpleTool
  removes the caps when you turn the limiter off, switch the program to soft mode, remove it or exit.

Neither mode takes memory away from a program or closes it: pages it is not using right now move out
of RAM to the standby list or the page file, and Windows brings them back when they are needed, which
can cause a short pause. System processes (Explorer, svchost, csrss and others) cannot be added.

The limiter checks the programs every 2–30 seconds while SimpleTool is open. When it is on, closing
the window hides SimpleTool to the notification area; open it again or exit from the tray icon.
Starting SimpleTool a second time shows the running copy instead of starting another one. The list is
saved in `%LOCALAPPDATA%\SimpleTool\limiter.json`. Programs that run as administrator can only be
limited when SimpleTool also runs as administrator.

## Run it

You need Windows 10 or 11 and Python 3 with Tkinter (tested with Python 3.12).

```powershell
python main.py
```

Run it as administrator. Without administrator rights SimpleTool says so at startup and locks the
tweaks that change system-wide settings, services and scheduled tasks; per-user tweaks still work.

Run it from an account that has administrator rights. If a standard user starts SimpleTool with
another account's administrator password, Windows runs it as that other account: per-user settings
(File Explorer, the context menu) and SimpleTool's own data then belong to that account, and
SimpleTool warns about it at startup.

If something goes wrong, SimpleTool writes the details to `%LOCALAPPDATA%\SimpleTool\error.log`.
Send that file to service@blagotech.uk when you report a problem (**Help → Report a problem**).

## Portable version

Build a single `SimpleTool.exe` that runs without Python installed:

```powershell
python build.py
```

The file appears in `dist\SimpleTool.exe`, next to `dist\THIRD-PARTY-NOTICES.txt` with the licences of
Python, Tcl/Tk and PyInstaller that the exe contains; publish both. The build needs Python 3.12 and
uses a pinned PyInstaller. Copy the exe to a USB stick and run it on any 64-bit Windows 10 or 11 PC. Snapshots, backups and settings stay on each PC in `%LOCALAPPDATA%\SimpleTool`, because a
snapshot describes that particular PC and must not travel to another one.

The exe is not code-signed, so the first time Windows SmartScreen may say "Windows protected your
PC": choose **More info → Run anyway**. Some antivirus products flag PyInstaller executables by
mistake.

## Before you apply anything

- SimpleTool changes the registry, services and scheduled tasks. Before it applies anything it asks
  for a Windows restore point: if there is none from the last 24 hours, it offers to create one, and
  turns System Protection on for the Windows drive if it is off. Going on without a restore point
  takes a second warning and a tick that you take the risk. The **System snapshots** page has a
  button for a restore point too.
- **Snapshots.** SimpleTool saves the state of every setting it can change before each Apply,
  Revert and restore. The first time it runs as administrator it also saves the original state,
  which is kept forever, as are the snapshots you make yourself; of the automatic ones the latest 20
  are kept. Restore any snapshot from the **System snapshots** page. Snapshots are JSON files in
  `%LOCALAPPDATA%\SimpleTool\snapshots`.
- Before a tweak is applied for the first time, its original values are also saved to
  `%LOCALAPPDATA%\SimpleTool\backup.json`. **Revert** restores them; without a backup it sets the
  Windows defaults.
- Some changes take effect after you restart Explorer, sign out or restart the PC.
- On Windows 11 the context menu items are under **Show more options**.

## Development

The repository is public, so every commit is checked for secrets, personal data and files that
must not be published. Turn the pre-commit hook on once per clone:

```powershell
git config core.hooksPath .githooks
python tools/check_secrets.py --history   # manual run over the whole history
```

GitHub Actions runs the same check and [gitleaks](https://github.com/gitleaks/gitleaks) on every
push and pull request.

### Releases

The release workflow (`.github/workflows/release.yml`) builds and publishes a version when its tag is
pushed. Nothing is built or uploaded by hand:

1. Set `VERSION` in `main.py` and describe the version in a `## <version>` section of
   [CHANGELOG.md](CHANGELOG.md); a test fails until both match.
2. If the terms of use changed: change `VERSION` in `terms.py` too (SimpleTool then asks everyone to
   accept them again) and run `python tools/terms_md.py`, which writes `TERMS.md` and `terms.json`.
   On the website, `node tools/sync-terms.js` copies `terms.json` into the terms page; deploy it with
   the release.
3. Commit, push, then tag: `git tag v0.6.1` and `git push origin v0.6.1`.

The workflow checks that the tag matches `VERSION`, runs the tests, builds the exe with `build.py`,
signs a build provenance attestation for it, and creates the release with `SimpleTool.exe`,
`THIRD-PARTY-NOTICES.txt` and notes made of the changelog section and the SHA-256. Anyone can check
that a downloaded exe was built by this workflow:

```powershell
gh attestation verify SimpleTool.exe -R danilablagorodniy37/SimpleTool
```

The website's download button, its counter and the update check read the latest release that is not
a prerelease, and the asset named exactly `SimpleTool.exe`. The last step of the workflow warns if
the terms on blagotech.uk are not the ones the program shows.

### Tests

```powershell
python -m unittest discover -s tests -t . -v
```

The tests cannot change your system. Registry access is redirected to a sandbox key
(`HKCU\Software\SimpleToolTest`) and any access outside it fails the test; `sc.exe` and `schtasks.exe`
are replaced with fakes, and so is the service manager. Nothing goes online: the update check is
tested against fake answers. Inside the sandbox every tweak is applied and reverted, alone and all at
once, and the result must match the original state exactly. A catalog audit checks that no tweak
touches UAC, Defender, Winlogon, startup entries, the boot configuration, critical services or
Windows Update tasks. The memory limiter is tested on fake processes and, with real Windows calls,
only on a copy of Python that the test starts under its own unique name, so no other program is
trimmed or capped. The leftover search runs on a made-up profile in a temporary folder with a made-up
registry, and in the window test running an uninstaller and removing leftovers fail the test unless the
test itself replaces them. GitHub Actions runs the tests on Windows for every push.

## License and trademarks

The source code is released under the [MIT License](LICENSE). It is provided as is, without
warranty of any kind: you use SimpleTool at your own risk. The [terms of use](TERMS.md) that the
program shows on the first run say the same in plain words; they are generated from `terms.py` by
`python tools/terms_md.py`.

The MIT License does not cover the blagotech brand. The blagotech name, the b!t mark and the
images in [`assets/`](assets/) are trademarks and artwork of blagotech, all rights reserved.
You may not use them to name or identify your own software or services. If you publish a fork or a
modified version of SimpleTool, replace the logo and remove the "by blagotech" label.
