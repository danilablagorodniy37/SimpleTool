"""English texts."""

TEXTS = {
    "ui": {
        "startup_loading": "Reading the programs that start with Windows…",
        "startup_count": "Start at sign-in: {on} of {n}",
        "startup_found": "Found: {n} of {total}",
        "startup_filter_all": "All",
        "startup_filter_on": "On",
        "startup_filter_off": "Off",
        "startup_source_run_HKCU": "Registry, this account",
        "startup_source_run_HKLM": "Registry, every account",
        "startup_source_folder_HKCU": "Startup folder",
        "startup_source_folder_HKLM": "Startup folder, every account",
        "startup_source_app_HKCU": "Microsoft Store app",
        "startup_impact": "at sign-in {seconds} s of processor time, {size} read",
        "startup_off_since": "off since {date}",
        "startup_high": "High impact",
        "startup_missing": "The file it starts is gone: this entry starts nothing",
        "startup_remove": "Remove entry",
        "startup_removed": "Entry removed: {name}",
        "startup_on": "{name} will start at sign-in",
        "startup_off": "{name} will no longer start at sign-in",
        "startup_failed": "Could not change {name}: {error}",
        "startup_policy": "Set by a policy",
        "startup_admin": "Programs that start for every account are turned on and off with administrator rights. Windows' measurements of the start are also read with them.",
        "startup_other_account": "SimpleTool runs as {account}, not as the account signed in to Windows: these are {account}'s programs. Open SimpleTool from the signed-in account to change its own.",
        "startup_note": "Turning a program off takes effect at the next sign-in. The time at sign-in is what Windows measured over the last starts, the programs it starts included.",
        "startup_empty": "Nothing starts with Windows.",
        "startup_settings": "Open in Settings",
        "startup_footer": "A program turned off keeps its entry and can be turned on again.",
        "startup_location": "File location",
        "by": "by",
        "language": "Language",
        "theme": "Theme",
        "admin_yes": "Administrator",
        "admin_no": "Limited mode",
        "apply": "Apply",
        "revert": "Revert",
        "recommended": "Recommended",
        "recommended_mark": "Recommended",
        "recommended_done": "The recommended tweaks of this page are already applied",
        "set_title": "Tweak set",
        "set_intro": "The same tweaks on another PC: save the applied ones to a file, then apply that file there.",
        "set_export": "Save…",
        "set_import": "Apply a set…",
        "set_files": "SimpleTool tweak sets",
        "set_empty": "No tweak is applied on this PC yet: there is nothing to save",
        "set_saved": "Saved: {n} applied tweaks. Apply it on another PC with Apply a set",
        "set_bad": "This file is not a SimpleTool tweak set",
        "set_nothing": "Every tweak of the set ({n}) is already applied here, or cannot be applied on this PC",
        "set_heading": "Apply {n} tweaks from the set?",
        "set_text": "The set has {total} tweaks; these are not applied on this PC yet. SimpleTool checks for a restore point first, as for any Apply.",
        "set_locked": "{n} more need administrator rights.",
        "set_apply": "Apply ({n})",
        "select_all": "Select all",
        "clear": "Clear",
        "rescan": "Scan again",
        "selected": "Selected: {n}",
        "hint_select": "Select tweaks to apply or revert.",
        "progress": "Applied: {applied} of {total}",
        "checking": "Scanning the system…",
        "working_apply": "Applying…",
        "working_revert": "Reverting…",
        "done_apply": "Applied: {n}.{after}",
        "done_revert": "Reverted: {n}.{after}",
        "after_explorer": " Explorer was restarted, so the change shows at once.",
        "after_signout": " Sign out and back in for the change to take effect.",
        "after_restart": " Restart the PC for the change to take effect.",
        "explorer_restart_failed": "Explorer could not be restarted; sign out and back in instead.",
        "nothing_to_apply": "The selected tweaks are already applied.",
        "nothing_to_revert": "The selected tweaks are not applied, there is nothing to revert.",
        "errors_title": "Some changes failed",
        "errors_intro": "These changes could not be made:",
        "close": "Close",
        "terms_link": "Terms of use",
        "terms_accept": "I accept",
        "terms_exit": "Exit",
        "back": "Back",
        "update_link": "Check for updates",
        "update_checking": "Checking for updates…",
        "update_latest": "You have the latest version, {version}.",
        "update_title": "Update available",
        "update_heading": "SimpleTool {version} is available",
        "update_text": "You have version {current}. Download the new SimpleTool.exe and run it instead of this one: "
                       "settings, backups and snapshots stay where they are. Close this copy first.",
        "update_download": "Download",
        "update_notes": "What's new",
        "update_later": "Later",
        "update_failed_title": "Could not check for updates",
        "update_failed_text": "SimpleTool got no answer from blagotech.uk: {error}\n\nCheck the internet "
                              "connection, or look for a new version on the website.",
        "update_open_site": "Open the website",
        "report_link": "Report a problem",
        "report_title": "Report a problem",
        "report_text": "Found a bug, or did something go wrong? Write to the address below: what you did, what you "
                       "expected and what happened. If SimpleTool saved an error log, attach it: “Open error log” "
                       "shows the file. The letter already has your PC's specifications, shown below: they help to "
                       "find the cause.",
        "report_write": "Write an email",
        "report_log": "Open error log",
        "report_copy": "Copy address",
        "report_copied": "Address copied: {email}",
        "report_subject": "SimpleTool {version}: a problem",
        "report_body": "{system}\n\nWhat I did:\n\n\nWhat happened:\n\n\n(Attach error.log if there is one.)\n",
        "rp_checking": "Checking Windows restore points…",
        "rp_gate_title": "First, a restore point",
        "rp_gate_text": "SimpleTool is about to change Windows settings. If something goes wrong, a Windows restore "
                        "point is the reliable way back: it saves the whole registry and system files, and System "
                        "Restore can return to it even when Windows does not start.\n\nThere is no restore point "
                        "from the last 24 hours. Creating one takes a minute or two. If System Protection is off "
                        "for the Windows drive, SimpleTool turns it on.",
        "rp_gate_admin_text": "SimpleTool is about to change Windows settings. Before that it creates a Windows "
                              "restore point: the reliable way back if something goes wrong. Windows lets only "
                              "administrators create restore points.\n\nRestart SimpleTool as administrator: it "
                              "creates the restore point, and then you apply the tweaks.",
        "rp_gate_create": "Create restore point and apply",
        "rp_gate_skip": "Continue without a restore point…",
        "rp_open_protection": "Open System Protection settings",
        "rp_done_enabled": "System Protection turned on, Windows restore point created.",
        "rp_skip_title": "Without a restore point you are on your own",
        "rp_skip_text": "If a change breaks Windows, there may be no way back: you may lose programs, settings or "
                        "files and have to reinstall Windows.\n\nSimpleTool is provided as is, without any warranty "
                        "(see the terms of use). Neither SimpleTool nor blagotech can repair your system.",
        "rp_skip_confirm": "I understand the risk. Whatever happens to my computer is my own responsibility.",
        "rp_skip_apply": "Apply without a restore point",
        "rp_gate_text_programs": "SimpleTool is about to remove a program or what it left behind. If something goes "
                                 "wrong, a Windows restore point is the reliable way back: it saves the whole "
                                 "registry and system files, and System Restore can return to it even when Windows "
                                 "does not start.\n\nThere is no restore point from the last 24 hours. Creating one "
                                 "takes a minute or two. If System Protection is off for the Windows drive, "
                                 "SimpleTool turns it on.",
        "rp_gate_admin_text_programs": "SimpleTool is about to remove a program or what it left behind. Before that "
                                       "it creates a Windows restore point: the reliable way back if something goes "
                                       "wrong. Windows lets only administrators create restore points.\n\nRestart "
                                       "SimpleTool as administrator: it creates the restore point, and then you "
                                       "continue the removal.",
        "rp_gate_create_programs": "Create restore point and remove",
        "rp_skip_apply_programs": "Remove without a restore point",
        "snap_delete_title": "Delete this snapshot?",
        "snap_delete_text": "The snapshot from {date} will be deleted for good: you will not be able to restore it.",
        "snap_delete_ok": "Delete",
        "mem_on_idle_text": "Nothing is being limited yet: add a program below or turn one on. Until then, closing "
                            "the window exits SimpleTool.",
        "help": "Help",
        "whatsnew_link": "What's new",
        "whatsnew_title": "What's new in SimpleTool {version}",
        "whatsnew_intro": "SimpleTool has been updated. Here is what changed:",
        "whatsnew_all": "All changes on GitHub",
        "whatsnew_ok": "Got it",
        "report_specs": "Your PC (added to the letter):",
        "report_copy_specs": "Copy",
        "report_copied_specs": "PC specifications copied.",
        "update_install": "Update",
        "update_text_install": "You have version {current}. SimpleTool downloads the new version, checks it and "
                               "restarts; settings, backups and snapshots stay where they are.",
        "update_preparing": "Preparing the update…",
        "update_downloading": "Downloading the update… {percent}%",
        "update_busy": "Wait until the current operation finishes.",
        "update_install_failed_title": "The update was not installed",
        "update_install_failed_text": "{error}\n\nThis version keeps working. You can download the new one by hand.",
        "update_download_manual": "Download by hand",
        "update_restart_failed": "The update is installed, but SimpleTool could not start again: {error}. Start "
                                 "SimpleTool.exe yourself.",
        "update_available_toast": "SimpleTool {version} is out: Help → Update",
        "update_install_menu": "Update to {version}",
        "update_daily": "Check for updates daily",
        "crash_title": "Something went wrong",
        "crash_intro": "SimpleTool hit an unexpected error and keeps working. If something looks wrong, restart it. "
                       "The details are saved in the error log, "
                       "please send it to {email}:",
        "start_failed": "SimpleTool could not start: {error}\n\nThe details are saved in {path}. Please send "
                        "this file to {email}.",
        "other_account_title": "SimpleTool runs as another account",
        "other_account_text": "SimpleTool was started as {account}, but Windows is signed in as {user}. Settings of "
                              "the current user (File Explorer, the context menu, privacy settings of the account) "
                              "will change for {account}, not for {user}, and backups are saved in that account's "
                              "folder.\n\nTo change your own settings, sign in to an account with administrator "
                              "rights and run SimpleTool there.",
        "mem_denied_protected": "No access to processes: {count}. Windows protects them, so they cannot be limited.",
        "admin_title": "Administrator rights needed",
        "admin_text": "SimpleTool is running without administrator rights. Tweaks that change system-wide "
                      "settings, services and scheduled tasks are locked.\n\nRestart SimpleTool as "
                      "administrator to use every tweak.",
        "admin_restart": "Restart as administrator",
        "admin_continue": "Continue without rights",
        "admin_failed": "Could not restart as administrator.",
        "status_applied": "Applied",
        "status_partial": "Partly",
        "status_not_applied": "Not applied",
        "status_unavailable": "Not found",
        "status_admin": "Admin only",
        "status_checking": "Checking…",
        "status_unknown": "Unknown",
        "details_show": "Details",
        "details_hide": "Hide details",
        "what_changes": "What changes",
        "backup_saved": "Original values are saved. Revert restores exactly them.",
        "backup_none": "No backup yet: the first Apply saves the current values. Without a backup, Revert sets the "
                       "Windows defaults.",
        "op_value": "{path} → {name} = {data}",
        "op_default_name": "(Default)",
        "op_label": "menu text",
        "op_key": "Registry key {path}",
        "op_service": "Service {name}: startup type Disabled, stopped",
        "op_task": "Scheduled task {path}: disabled",
        "op_shortcut": "Desktop shortcut “{name}”",
        "op_missing": "not on this PC",
        "op_missing_many": "Not on this PC, will be skipped: {n}",
        "op_unknown": "could not check",
        "scan_title": "Scanning the system",
        "scan_text": "SimpleTool reads services, registry settings and scheduled tasks. Nothing is changed.",
        "scan_services": "Windows services",
        "scan_registry": "Registry settings",
        "scan_tasks": "Scheduled tasks",
        "summary_on": "Services on",
        "summary_off": "Services off",
        "summary_missing": "Not installed",
        "summary_unknown": "Could not check",
        "glance_diag": "Need attention",
        "glance_diag_none": "Troubleshooting not run yet",
        "glance_programs": "Programs installed",
        "glance_startup": "Start at sign-in",
        "overview_footer": "The overview is read at every start; Scan again reads it now.",
        "snapshots_footer": "A snapshot is saved before every change; restore one to put those values back.",
        "search_hint": "Search tweaks",
        "search_title": "Search",
        "search_desc": "Tweaks of every page that mention “{query}”. Press Esc to go back.",
        "search_pages": "Pages:",
        "search_none": "No tweak mentions “{query}”.",
        "summary_tweaks": "Tweaks applied",
        "unknown_title": "Some things could not be checked",
        "unknown_intro": "They are marked Unknown. Here is why and how to fix it:",
        "service_on": "On",
        "service_off": "Off",
        "service_missing": "Not installed",
        "service_unknown": "Unknown",
        "startup": "Startup: {start}",
        "now": "now {state}",
        "start_0": "boot",
        "start_1": "system",
        "start_2": "automatic",
        "start_2d": "automatic (delayed)",
        "start_3": "manual",
        "start_4": "disabled",
        "start_unknown": "unknown",
        "run_1": "stopped",
        "run_2": "starting",
        "run_3": "stopping",
        "run_4": "running",
        "run_5": "resuming",
        "run_6": "pausing",
        "run_7": "paused",
        "run_unknown": "state unknown",
        "service_name": "Service name: {name}",
        "managed_by": "Changed by the tweak “{name}” →",
        "beta": "BETA",
        "beta_note": "Test version, not stable yet. Use it at your own risk.",
        "snap_intro": "A snapshot records every setting SimpleTool can change: registry values, services, scheduled "
                      "tasks, context menu items and shortcuts. SimpleTool takes one automatically before every Apply, "
                      "Revert and restore, and keeps the very first one as the original state. Restoring a snapshot "
                      "returns all of these settings to how they were at that moment.",
        "snap_rp_hint": "A Windows restore point goes further: Windows saves the whole registry and system files, "
                        "and you can return to it through System Restore (Control Panel → Recovery), or from the "
                        "Windows recovery environment if Windows does not start. It needs administrator rights; if "
                        "System Protection is off for the Windows drive, SimpleTool turns it on. By default Windows "
                        "allows one per day. Before Apply SimpleTool asks for a restore point when there is none "
                        "from the last 24 hours.",
        "snap_create": "Take snapshot",
        "snap_restore_point": "Create Windows restore point",
        "snap_folder": "Open snapshots folder",
        "snap_restore": "Restore",
        "snap_delete": "Delete",
        "snap_empty": "No snapshots yet. The first one is taken right after the scan.",
        "snap_empty_limited": "No snapshots yet. The original state is saved the first time SimpleTool runs as "
                              "administrator, and you can take a snapshot now.",
        "kind_initial": "Original state",
        "kind_before_apply": "Before Apply",
        "kind_before_revert": "Before Revert",
        "kind_before_restore": "Before restore",
        "kind_manual": "Taken manually",
        "snap_summary": "Tweaks applied: {applied} of {total}  ·  settings saved: {ops}",
        "snap_initial_note": "How the PC was before SimpleTool changed anything. Kept permanently.",
        "snap_confirm_title": "Restore this snapshot?",
        "snap_confirm_text": "SimpleTool will return all of its settings to how they were on {date}. A new snapshot is "
                             "taken first, so you can undo this too. Some changes take effect after restarting Explorer "
                             "or the PC.",
        "snap_confirm_ok": "Restore",
        "cancel": "Cancel",
        "snap_working": "Restoring the snapshot…",
        "snap_saving": "Taking a snapshot…",
        "snap_saved": "Snapshot saved.",
        "snap_restored": "Settings restored to the snapshot from {date}.{after}",
        "snap_admin": "Restoring snapshots and restore points needs administrator rights.",
        "rp_working": "Creating a Windows restore point… This can take a minute.",
        "rp_done": "Windows restore point created.",
        "rp_failed": "Windows did not create a restore point.",
        "snap_failed": "Could not save the snapshot.",
        "mem_on": "Memory limiter is on",
        "mem_off": "Memory limiter is off",
        "mem_on_text": "Programs are checked every {seconds} s. When you close the window, SimpleTool keeps working "
                       "in the tray.",
        "mem_off_text": "Turn it on to keep the programs below within their limits.",
        "mem_interval": "Check every",
        "mem_seconds": "{n} s",
        "mem_freed": "Freed so far",
        "mem_apps": "Programs",
        "mem_add": "Add a program",
        "mem_installed_hint": "Programs installed on this PC. The ones running now come first, with the memory "
                              "they use.",
        "mem_installed_loading": "Looking for programs installed on this PC…",
        "mem_installed_empty": "No other installed programs were found. Choose one from the running programs.",
        "mem_show_all": "Show all ({n})",
        "mem_show_less": "Show fewer",
        "mem_pick": "Choose from running…",
        "mem_now": "Now {size}, processes: {count}",
        "mem_idle": "Not running",
        "mem_denied": "No access to processes: {count}. Run SimpleTool as administrator.",
        "mem_largest": "largest process {size}",
        "mem_procs": "processes: {n}",
        "mem_added": "Added",
        "mem_limit": "Limit",
        "mem_soft": "Soft",
        "mem_hard": "Hard",
        "mem_soft_hint": "When the program as a whole uses more than the limit, SimpleTool moves its unused memory "
                         "out of RAM.",
        "mem_hard_hint": "Windows keeps each process of the program below the limit in RAM. Stronger, but the program "
                         "can slow down.",
        "mem_remove": "Remove",
        "mem_empty": "No programs yet. Add one below.",
        "mem_how_title": "How it works",
        "mem_how": "SimpleTool does not take memory away from a program. It moves pages the program is not using right "
                   "now out of RAM (to the standby list or the page file). The program keeps working, and Windows "
                   "brings the pages back when they are needed again, which can cause a short pause, for example when "
                   "you switch back to an old browser tab.\n\nSoft limit: the limit is for the whole program, all of "
                   "its processes together. When it is exceeded, SimpleTool trims the largest processes first until "
                   "the program is under the limit, and does nothing while the program stays within it.\n\nHard limit: "
                   "Windows caps the RAM of every process of the program. It holds the limit firmly, but a program that "
                   "really needs more memory can become noticeably slower. The caps are removed when you turn the "
                   "limiter off or exit SimpleTool.\n\nSystem processes (Explorer, svchost and others) cannot be "
                   "added: limiting them could freeze Windows.",
        "mem_pick_title": "Running programs",
        "mem_pick_text": "Choose a program to limit. System processes are not shown.",
        "mem_pick_empty": "No other programs are running.",
        "mem_size_kb": "{n} KB",
        "mem_size_mb": "{n} MB",
        "mem_size_gb": "{n} GB",
        "mem_size_tb": "{n} TB",
        "prog_reload": "Refresh the list",
        "prog_loading": "Reading the installed programs…",
        "prog_footer": "Uninstalling runs the program's own uninstaller, then SimpleTool shows what it left behind.",
        "prog_sort_name": "Name",
        "prog_sort_size": "Size",
        "prog_sort_date": "Date",
        "prog_count": "Programs installed: {n}, {size} in all",
        "prog_found": "Found: {n} of {total}",
        "prog_not_removable": "Cannot be removed",
        "prog_uninstall": "Uninstall",
        "prog_clean_up": "Remove leftovers",
        "prog_confirm_title": "Uninstall a program",
        "prog_confirm_text": "SimpleTool makes sure there is a restore point, then runs the program's own "
                             "uninstaller: answer its questions as usual. When it finishes, SimpleTool looks for what "
                             "the program left behind and shows it before removing anything.",
        "prog_confirm_missing": "The uninstaller of this program is already gone: only its entry and what it left "
                                "behind remain. SimpleTool shows them before removing anything.",
        "prog_uninstalling": "The program's uninstaller is running…",
        "prog_failed": "The program could not be uninstalled",
        "prog_kept": "{name} is still installed: the uninstaller was cancelled or did not finish",
        "prog_clean": "{name} is uninstalled and left nothing behind",
        "prog_left_title": "Leftovers",
        "prog_left_heading": "{name} left things behind",
        "prog_left_text": "Found: {found}. Untick what you want to keep.",
        "prog_kind_folder": "Folder",
        "prog_kind_file": "Shortcut",
        "prog_kind_key": "Registry key",
        "prog_kind_value": "Startup entry",
        "prog_left_note": "Registry keys are saved to a .reg file before they are deleted, and files and folders go "
                          "to the Recycle Bin: everything can be brought back.",
        "prog_left_remove": "Remove selected",
        "prog_left_keep": "Keep all",
        "prog_cleaning": "Removing the leftovers…",
        "prog_left_done": "Leftovers removed: {n}",
        "prog_admin": "Programs installed for every account are removed with administrator rights: restart "
                      "SimpleTool as administrator to remove them.",
        "prog_saved": "Saved copies",
        "prog_location": "Open file location",
        "prog_location_missing": "The program's folder is no longer there",
        "prog_selected": "Selected: {n}",
        "prog_batch_remove": "Uninstall selected",
        "prog_batch_title": "Uninstall programs",
        "prog_batch_heading": "Uninstall the selected programs ({n})?",
        "prog_batch_text": "SimpleTool makes sure there is a restore point, then runs the uninstallers one after "
                           "another: answer their questions as usual. When they have all finished, SimpleTool looks "
                           "for what the programs left behind and shows it before removing anything.",
        "prog_batch_go": "Uninstall ({n})",
        "prog_batch_running": "Uninstalling programs: {done} of {n}",
        "prog_batch_running_text": "The uninstallers run one after another. If a program asks something, answer in "
                                   "its own window.",
        "prog_batch_finished": "Done: {removed} of {n} uninstalled",
        "prog_batch_stop": "Stop after this one",
        "prog_batch_next": "Show leftovers",
        "prog_batch_close": "Close",
        "prog_batch_working": "The uninstallers are running…",
        "prog_batch_left_title": "Leftovers",
        "prog_batch_left_heading": "What the uninstalled programs left behind ({n})",
        "prog_state_waiting": "Waiting",
        "prog_state_running": "Uninstalling…",
        "prog_state_removed": "Uninstalled",
        "prog_state_kept": "Still installed",
        "prog_state_failed": "Failed",
        "prog_state_skipped": "Skipped",
        "prog_gone_title": "Left by programs removed without SimpleTool",
        "prog_gone_text": "These programs were removed through Windows settings or their own uninstaller, and left "
                          "things behind.",
        "prog_gone_info": "Removed {date}  ·  left: {left}",
        "prog_gone_hide": "Hide",
        "prog_source_desktop": "Programs",
        "prog_source_store": "Microsoft Store apps",
        "store_loading": "Reading the Microsoft Store apps…",
        "store_note": "Store apps are removed for this account together with their data; Microsoft Store can install "
                      "them again. The Store, Windows Security and the parts of Windows that come as apps are not "
                      "listed.",
        "store_none": "This account has no Store apps that can be removed.",
        "store_other_account": "Store apps belong to each account, and SimpleTool runs as another account than the one "
                               "signed in to Windows: open it from the signed-in account to see its apps.",
        "store_page": "In Microsoft Store",
        "store_count": "Store apps: {n}, {size} in all",
        "store_footer": "A Store app is removed for this account; Microsoft Store can install it again.",
        "store_confirm_title": "Remove a Store app",
        "store_confirm_text": "The app is removed for this account together with its data and settings. A restore "
                              "point cannot bring it back, but Microsoft Store can install it again.",
        "store_removing": "Removing the app…",
        "store_removed": "{name} is removed",
        "store_kept": "{name} is still installed: Windows did not remove it",
        "store_failed": "{name} could not be removed",
        "store_batch_title": "Remove Store apps",
        "store_batch_heading": "Remove the selected Store apps ({n})?",
        "store_batch_text": "They are removed one after another for this account, together with their data and "
                            "settings. Microsoft Store can install any of them again.",
        "store_batch_running": "Removing apps: {done} of {n}",
        "store_batch_running_text": "Windows removes the apps one after another; a large app takes a little while.",
        "store_batch_finished": "Done: {removed} of {n} removed",
        "store_batch_failed": "The apps could not be removed",
        "store_batch_working": "Removing the apps…",
        "tray_open": "Open SimpleTool",
        "tray_limiter": "Memory limiter",
        "tray_exit": "Exit",
        "tray_tip_on": "SimpleTool: memory limiter is on",
        "tray_tip_off": "SimpleTool: memory limiter is off",
        "tray_hidden_title": "SimpleTool is in the tray",
        "tray_hidden_text": "The memory limiter keeps working. Open or exit SimpleTool from this icon.",
        "busy_wait": "Wait until the current operation finishes, then exit.",
        "diag_scan_title": "Looking for problems",
        "diag_scan_text": "SimpleTool checks memory, the processor, drives, drivers, the Windows event logs and "
                          "settings, then watches the PC for half a minute, loads the processor for a minute, reads "
                          "the drive and tests the connection. It only reads and changes nothing. The whole check "
                          "takes about two minutes; you can keep working, and what happens meanwhile goes into the "
                          "findings.",
        "diag_step_performance": "Memory, processor and startup",
        "diag_step_storage": "Drives and free space",
        "diag_step_stability": "Crashes, drivers and hardware errors",
        "diag_step_security": "Protection, updates and network",
        "diag_step_watch": "Half a minute of watching: pauses, drives, memory, frozen programs, connection",
        "diag_step_speed": "Drive speed",
        "diag_step_stress": "A minute of full processor load",
        "diag_tile_problem": "Problems",
        "diag_tile_warning": "Warnings",
        "diag_tile_info": "Worth knowing",
        "diag_tile_ok": "All good",
        "diag_checked": "Checked at {time}. SimpleTool only read the system and changed nothing.",
        "diag_sec_attention": "Needs attention",
        "diag_sec_info": "Worth knowing",
        "diag_sec_ok": "All good",
        "diag_sec_unknown": "Could not check",
        "diag_problem": "Problem",
        "diag_warning": "Warning",
        "diag_info": "Note",
        "diag_ok": "OK",
        "diag_unknown": "Not checked",
        "diag_clear_title": "Nothing needs attention",
        "diag_clear_text": "SimpleTool found no problems. If the PC still slows down or crashes, run the check again right "
                           "after it happens: the logs then show what went wrong.",
        "diag_running": "Looking for problems…",
        "diag_footer": "Troubleshooting only reads the system. Open Details to see what a finding means and how to fix it.",
        "diag_open_failed": "Windows could not open it on this PC.",
        "act_memory": "Memory limiter",
        "act_taskmgr": "Task Manager",
        "act_resmon": "Resource Monitor",
        "act_virtual_memory": "Virtual memory",
        "act_power": "Power plans",
        "act_power_mode": "Power settings",
        "act_display": "Display settings",
        "act_startup": "Startup apps",
        "act_captures": "Capture settings",
        "act_storage": "Storage settings",
        "act_temp": "Open the folder",
        "act_events": "Event Viewer",
        "act_reliability": "Reliability Monitor",
        "act_devices": "Device Manager",
        "act_security": "Windows Security",
        "act_update": "Windows Update",
        "act_proxy": "Proxy settings",
        "act_hosts": "Open the hosts file",
        "act_system_config": "System Configuration",
        "act_services": "Services",
        "act_core_isolation": "Core isolation",
        "act_graphics_settings": "Graphics settings",
        "act_network_status": "Network status",
        "act_optional_features": "Optional features",
        "act_recovery": "Recovery",
        "act_apps": "Installed apps",
        "act_system_properties": "Startup and Recovery",
        "act_uac": "UAC settings",
        "act_date_time": "Date & time",
        "act_accounts": "Other users",
        "act_firewall": "Firewall",
        "act_encryption": "Device encryption",
        "act_packages": "Packages",
        "act_updates": "Program updates",
        "act_space": "What takes the space",
        "act_environment": "Environment variables",
        "rp_gate_text_packages": "SimpleTool is about to install or update programs. If something goes wrong, a "
                                 "Windows restore point is the reliable way back: it saves the whole registry and "
                                 "system files, and System Restore can return to it even when Windows does not "
                                 "start.\n\nThere is no restore point from the last 24 hours. Creating one takes a "
                                 "minute or two. If System Protection is off for the Windows drive, SimpleTool turns "
                                 "it on.",
        "rp_gate_admin_text_packages": "SimpleTool is about to install or update programs. Before that it creates a "
                                       "Windows restore point: the reliable way back if something goes wrong. "
                                       "Windows lets only administrators create restore points.\n\nRestart "
                                       "SimpleTool as administrator: it creates the restore point, and then you "
                                       "continue the installation.",
        "rp_gate_create_packages": "Create restore point and install",
        "rp_skip_apply_packages": "Install without a restore point",
        "pkg_view_missing": "Missing components",
        "pkg_view_updates": "Program updates",
        "pkg_view_windows": "Windows and drivers",
        "pkg_about_missing": "SimpleTool reads which libraries the installed programs and games ask for (Visual C++, "
                             ".NET, DirectX, OpenAL, PhysX) and whether this PC has them. Nothing is started and "
                             "nothing is sent anywhere.",
        "pkg_about_updates": "Newer versions of the installed programs from the catalogue of winget, the package "
                             "manager built into Windows. The search goes online to Microsoft's servers and starts "
                             "only when you press the button.",
        "pkg_about_windows": "Updates and drivers Windows Update has for this PC but has not installed. SimpleTool "
                             "only shows them; Windows installs them itself in its settings.",
        "pkg_footer": "Components and updates are downloaded by winget from their makers' own addresses",
        "pkg_reload": "Check again",
        "pkg_working": "Installing…",
        "pkg_running": "Installing: {done} of {n}",
        "pkg_running_text": "Installers run one after another. Some may show their own window or ask for "
                            "administrator rights.",
        "pkg_finished": "Done: {done} of {n}.",
        "pkg_restart": "Restart the PC to finish.",
        "pkg_state_running": "Installing…",
        "pkg_state_done": "Installed",
        "pkg_state_restart": "Installed, restart needed",
        "pkg_state_current": "Already installed",
        "pkg_errors_title": "Not everything was installed",
        "pkg_errors_intro": "The rest is installed. What went wrong:",
        "pkg_out_restart_first": "the PC has to be restarted first",
        "pkg_out_in_use": "the program is running: close it and try again",
        "pkg_out_busy": "another installation is running: wait for it to finish",
        "pkg_out_disk_full": "not enough space on the drive",
        "pkg_out_offline": "no connection to the internet",
        "pkg_out_cancelled": "the installation was cancelled",
        "pkg_out_policy": "a policy of this PC forbids it",
        "pkg_out_hash": "the downloaded file does not match the one in the catalogue, so it was not started. The "
                        "maker has probably just released a new version: try again in a day or two",
        "pkg_out_no_admin": "this installer refuses to run as administrator: start SimpleTool without administrator "
                            "rights",
        "pkg_out_need_admin": "administrator rights are needed",
        "pkg_out_not_found": "winget has no suitable installer for this PC",
        "comp_add_folder": "Add a folder",
        "comp_folder_broad": "This folder is too large: choose the folder of the game or program itself",
        "comp_scanning": "Reading programs: {done} of {n}",
        "comp_error": "The programs could not be read. Press “Check again”.",
        "comp_count": "Program files read: {files}, in {n} places. A game that was only unpacked is not in the list "
                      "of installed programs: add its folder.",
        "comp_sec_missing": "MISSING",
        "comp_sec_installed": "INSTALLED",
        "comp_clear_title": "Nothing is missing",
        "comp_clear_text": "Every library the programs and games found on this PC ask for is there.",
        "comp_needed": "Needed by {names}",
        "comp_more": "{names} and {n} more",
        "comp_more_files": "…and {n} more files",
        "comp_used": "used by {names}",
        "comp_unused": "no program found needs it; it may still be used by one that SimpleTool did not find",
        "comp_ended_short": "no security fixes since {date}",
        "comp_ended": "Its maker stopped supporting this version on {date}: install it only because the program "
                      "below does not start without it. A newer version does not replace it.",
        "comp_details": "Without this component the programs below do not start or close with an error about a "
                        "missing file. It is free and comes from its maker; several versions can be installed side "
                        "by side.",
        "comp_install": "Install",
        "comp_page": "Maker's page",
        "comp_enable": "Turn on",
        "comp_install_all": "Install all ({n})",
        "comp_batch_title": "Install components",
        "comp_batch_heading": "Install components: {n}",
        "comp_batch_text": "winget downloads them from their makers' addresses, checks the files and installs them "
                           "without questions. By continuing you accept the makers' licence terms.",
        "comp_batch_go": "Install ({n})",
        "upd_check": "Check for updates",
        "upd_again": "Try again",
        "upd_loading": "winget is comparing the installed programs with its catalogue…",
        "upd_error_missing": "winget was not found. It comes with “App Installer” from the Microsoft Store.",
        "upd_error_failed": "winget could not read its catalogue. Check the internet connection and try again.",
        "upd_error_timeout": "winget did not answer in time. Try again.",
        "upd_get_winget": "Open App Installer in the Store",
        "upd_other_account": "SimpleTool runs as {account}: programs installed only for your account are not in the "
                             "list.",
        "upd_count": "Updates: {n}  ·  checked at {time}",
        "upd_show_hidden": "show hidden ({n})",
        "upd_hide_hidden": "do not show hidden ({n})",
        "upd_tick": "Select all except test and new main versions",
        "upd_clear_title": "Everything is up to date",
        "upd_clear_text": "winget knows no newer versions of the installed programs. It does not know every program: "
                          "some update only themselves.",
        "upd_attacked": "Used in attacks: {cve}",
        "upd_hole": "Vulnerability: {cve}",
        "upd_early": "Test version",
        "upd_major": "New main version",
        "upd_hide": "Hide",
        "upd_unhide": "Show again",
        "upd_update": "Update",
        "upd_selected": "Selected updates: {n}",
        "upd_update_selected": "Update selected",
        "upd_batch_title": "Update programs",
        "upd_batch_heading": "Update programs: {n}",
        "upd_batch_text": "winget downloads the new versions from their makers' addresses, checks the files and "
                          "installs them over the old ones; settings stay. Close these programs first. A new main "
                          "version may work differently or need a new licence. By continuing you accept the makers' "
                          "licence terms.",
        "upd_batch_go": "Update ({n})",
        "win_footer": "Windows installs these itself; drivers are under Optional updates",
        "win_check": "Ask Windows Update",
        "win_loading": "Windows Update is searching. This can take a minute or more…",
        "win_error": "Windows Update could not complete the search.",
        "win_clear_title": "Nothing is waiting",
        "win_clear_text": "Windows Update has no updates or drivers for this PC that are not installed.",
        "win_sec_updates": "UPDATES",
        "win_sec_drivers": "DRIVERS",
        "win_open_updates": "Open Windows Update",
        "win_open_drivers": "Open optional updates",
        "space_free": "{free} free of {total}",
        "space_intro": "SimpleTool reads the names and sizes of all files on {drive} and shows what takes the most "
                       "space and how to free it. It takes from a few seconds to several minutes. Nothing is "
                       "deleted.",
        "space_start": "Read drive {drive}",
        "space_reading": "Reading {drive}  ·  files: {files}  ·  {size}",
        "space_stop": "Stop",
        "space_footer": "SimpleTool deletes nothing here: every place has the tool or command that frees it properly",
        "space_sec_cache": "CAN BE CLEARED",
        "space_sec_yours": "YOURS TO DECIDE",
        "space_sec_windows": "WINDOWS NEEDS IT",
        "space_sec_folders": "THE LARGEST OTHER FOLDERS",
        "space_sec_files": "THE LARGEST FILES",
        "space_unread": "Folders that could not be read: {n}. Without administrator rights Windows does not show all "
                        "of them, so the sizes may be larger.",
        "space_open": "Open folder",
        "space_show": "Show",
        "space_copy": "Copy: {command}",
        "space_copied": "Command copied: paste it into Terminal",
        "space_tool_cleanup": "Disk Cleanup",
        "space_tool_storage": "Storage settings",
        "space_tool_bin": "Open Recycle Bin",
        "space_tool_memory": "Performance options",
        "space_tool_protection": "System Protection",
    },
    "themes": {"navy": "Navy", "midnight": "Midnight", "light": "Light"},
    "categories": {
        "startup": ("Startup", "Programs that start when you sign in to Windows. A program turned off keeps its entry, as in Task Manager, and can be turned on again at any time."),
        "overview": ("System overview", "What is on in Windows right now: services related to telemetry, performance and security."),
        "diagnostics": ("Troubleshooting", "Looks for what makes Windows slow or unstable: memory, drives, drivers, crashes and conflicting settings. It only reads and changes nothing."),
        "privacy": ("Privacy", "Telemetry, tracking and data sent to Microsoft."),
        "system": ("System", "Startup, input and built-in Windows features."),
        "explorer": ("File Explorer", "How Explorer opens, what it shows and how fast it responds."),
        "taskbar": ("Taskbar and Start", "What the taskbar shows and what Start recommends."),
        "context": ("Context menu", "Useful right-click items. On Windows 11 they are under “Show more options”."),
        "snapshots": ("System snapshots", "How things were before: SimpleTool saves the state before every change, "
                                          "and you can go back to any snapshot."),
        "programs": ("Programs",
                     "Installed programs and Microsoft Store apps with their own icons. SimpleTool runs a program's own uninstaller and then "
                     "finds what it left behind: folders, registry keys, shortcuts and startup entries."),
        "memory": ("Memory limiter", "Keeps Chrome, Discord and other programs from taking too much RAM."),
        "packages": ("Packages",
                     "Components that programs lack, newer versions of programs, and updates and drivers waiting in "
                     "Windows Update."),
        "space": ("Disk space",
                  "What takes the space on each drive and how to free it safely. SimpleTool only shows, it deletes "
                  "nothing."),
    },
    "tweaks": {
        "ads": (
            "Turn off advertising ID",
            "Apps can no longer use your advertising ID to show personalised ads.",
            "Windows gives every user an advertising ID, a unique number that Microsoft Store apps and some Windows "
            "features use to pick ads and track how you respond to them across apps. This tweak turns the ID off for "
            "your account, the same switch as Settings → Privacy → General. You will still see ads, but they are no "
            "longer tailored to you by this ID. Nothing else in Windows depends on it."),
        "sync": (
            "Turn off settings sync",
            "Windows stops syncing themes, passwords, language and other settings with your Microsoft account.",
            "When you sign in with a Microsoft account, Windows uploads your theme, language preferences, "
            "accessibility options and other settings to the cloud and applies them on your other PCs; Windows 10 "
            "also syncs saved passwords and browser settings. Windows 11 calls this “Remember my preferences”, in "
            "Settings → Accounts → Windows backup. This tweak turns off every sync group for your account and, as "
            "administrator, sets the Windows policy “Do not sync”, which switches the whole feature off and greys "
            "out the switch; Settings may then say “Some settings are managed by your organisation”. Windows Home "
            "ignores the policy, so there the per-account switches do the work, and they exist only for Microsoft "
            "accounts. Your settings stay on this PC; they just stop being copied to the cloud and from other "
            "devices."),
        "telemetry": (
            "Turn off Windows telemetry",
            "Disables the DiagTrack service and its logger, the WAP push service and Office telemetry tasks.",
            "The Connected User Experiences and Telemetry service (DiagTrack) collects diagnostic and usage data and "
            "sends it to Microsoft, and the Diagtrack-Listener logger records events for it from the moment Windows "
            "starts. The WAP Push service (dmwappushservice) delivers device management messages and feeds the same "
            "pipeline. This tweak stops the logger, sets both services to Disabled and stops them, and disables "
            "Office telemetry tasks if Office is installed. Windows Update, the Store and Defender keep working. The "
            "WAP Push service is also used to enrol a PC in company device management (Intune or another MDM), so "
            "do not use this tweak on a work PC managed by your organisation."),
        "nvidia": (
            "Turn off NVIDIA telemetry",
            "Disables the NVIDIA telemetry service and its scheduled tasks, if they are installed.",
            "Older NVIDIA drivers install the NvTelemetryContainer service and three scheduled tasks (NvTmRep, "
            "NvTmRepOnLogon, NvTmMon) that report driver usage to NVIDIA. This tweak disables and stops the service "
            "and turns the tasks off. Games, the NVIDIA Control Panel and driver updates are not affected. Newer "
            "drivers no longer ship this service; if none of these parts exist on your PC, the tweak shows Not found."),
        "data_tasks": (
            "Turn off data collection tasks",
            "Disables scheduled tasks that gather compatibility, CEIP, disk diagnostics and network data for Microsoft.",
            "Windows regularly runs maintenance tasks that collect data for Microsoft: the Compatibility Appraiser "
            "and ProgramDataUpdater inventory your apps before upgrades, the Customer Experience Improvement Program "
            "(CEIP) tasks send usage statistics, disk diagnostics report drive health, and other tasks gather network "
            "and performance information. This tweak disables those tasks in Task Scheduler. They run in the "
            "background, so you will not notice them missing; upgrade compatibility checks and the Startup impact "
            "column in Task Manager may become less informative. Tasks that do not exist on your version of Windows "
            "are skipped."),
        "inventory": (
            "Turn off app inventory",
            "Windows stops collecting the list of installed programs and sending it to Microsoft.",
            "The Inventory Collector builds a list of the programs, drivers and files installed on your PC and sends "
            "it to Microsoft as part of compatibility telemetry. This tweak turns on the “Turn off Inventory "
            "Collector” policy. Programs keep working; the Program Compatibility Assistant may offer fewer fixes for "
            "old software."),
        "diagnostics": (
            "Minimise diagnostic data",
            "Sets diagnostic data to the lowest level your edition allows and turns off application telemetry.",
            "Windows sends diagnostic data to Microsoft at the level chosen in Settings → Privacy → Diagnostics & "
            "feedback. This tweak sets the AllowTelemetry policy to 0, the lowest level, and turns off the "
            "Application Telemetry engine, which tracks how you use Windows features in programs. Level 0 (Security) "
            "is honoured only by the Enterprise, Education and Server editions; Home and Pro treat it as Required, "
            "the lowest level they support. Settings may then say “Some settings are managed by your organisation”, "
            "which is normal for policies."),
        "handwriting": (
            "Turn off handwriting data sharing",
            "Stops sending handwriting samples and error reports and turns off typing personalisation.",
            "To improve handwriting recognition, Windows can send samples of your pen input and recognition error "
            "reports to Microsoft and learn from what you type (inking and typing personalisation). This tweak "
            "blocks sharing of handwriting data and error reports with policies and turns typing personalisation off "
            "for your account. Pen and touch input keep working; word suggestions adapt less to your vocabulary."),
        "steps_recorder": (
            "Turn off Steps Recorder and lock screen camera",
            "Disables recording of user actions and blocks the camera on the lock screen.",
            "Steps Recorder (psr.exe) records every click and keystroke with screenshots, which helps tech support "
            "but captures everything you do on screen. This tweak turns it off with the “Turn off Steps Recorder” "
            "policy and blocks the camera on the lock screen, a Windows 10 feature that let anyone take photos "
            "before signing in. Microsoft declared Steps Recorder obsolete in 2023 and is removing it from Windows: "
            "on a PC where it is already gone, the tweak shows Not found. If you send Steps Recorder captures to "
            "tech support, leave this tweak off."),
        "location": (
            "Turn off location",
            "Turns off location for the whole system: maps, weather and Find my device will not see where you are.",
            "Windows location services let apps and Windows features find out where your PC is, using GPS, Wi-Fi "
            "and the IP address. This tweak turns location off for the whole system with policies, including "
            "location scripting and the Windows location provider. Maps, weather and Find my device no longer get "
            "your location, and the automatic time zone may stop updating when you travel. Revert turns it back on."),
        "feedback": (
            "Turn off feedback requests",
            "Windows stops asking for feedback and stops counting how often you send it.",
            "Windows periodically asks for feedback in notifications and through the Feedback Hub, and keeps count "
            "of how often you were asked. This tweak sets the feedback frequency to never and hides feedback "
            "notifications with a policy. You can still open the Feedback Hub yourself."),
        "speech": (
            "Turn off speech model updates",
            "Stops background downloads of speech recognition and synthesis model updates.",
            "Windows downloads updated speech recognition and text-to-speech models in the background, even if you "
            "never use voice features. This tweak blocks those updates with a policy. Voice typing, Narrator and "
            "other speech features keep working with the models that are already installed."),
        "experiments": (
            "Turn off Microsoft experiments",
            "Prevents Microsoft from remotely turning on experimental features on this PC.",
            "Microsoft can turn on features that are still being tested on some PCs to try them before release; the "
            "AllowExperimentation setting controls this. This tweak sets it to 0, so no experiments run on this PC. "
            "Regular updates and features released to everyone are not affected. One thing is: Known Issue Rollback, "
            "the mechanism Microsoft uses to switch off a change of an update that turned out to cause problems, "
            "works through the same channel and stops working too. If an update misbehaves and Microsoft announces "
            "a rollback for it, revert this tweak for a day."),
        "startup_delay": (
            "Remove startup delay",
            "Startup programs launch right after sign-in instead of waiting several seconds.",
            "After you sign in, Explorer waits several seconds before it starts programs from the Startup folder and "
            "the Run registry keys, so the desktop appears sooner. This tweak removes that wait. On a fast SSD "
            "everything starts earlier; on a slow hard drive, many programs starting at once can make the first "
            "minute after sign-in feel slower."),
        "autoplay": (
            "Turn off AutoPlay",
            "USB drives and discs no longer open or run anything on their own when connected.",
            "AutoPlay opens a window or starts an action as soon as you connect a USB drive, memory card, phone or "
            "disc. Malicious USB drives have used this to start programs automatically. This tweak turns AutoPlay off "
            "for all media and devices for your account; you open them yourself from File Explorer."),
        "layout_hotkey": (
            "Switch keyboard layout with Ctrl+Shift",
            "Changes the input language shortcut from Alt+Shift to Ctrl+Shift.",
            "By default Alt+Shift switches the input language and Ctrl+Shift switches the keyboard layout within a "
            "language. This tweak makes Ctrl+Shift switch the input language and removes the separate layout "
            "shortcut. Win+Space keeps working. The change takes effect after you sign out or restart."),
        "photo_viewer": (
            "Restore Windows Photo Viewer",
            "Adds the classic Photo Viewer to “Open with” for JPG, PNG, GIF, BMP and other images.",
            "Windows Photo Viewer is still part of Windows 10 and 11, but it is hidden and opens only TIFF files. "
            "This tweak registers it for JPG, PNG, GIF, BMP, ICO and other image types. Then right-click an image, "
            "choose Open with → Choose another app and pick Windows Photo Viewer; tick “Always use this app” to make "
            "it the default. The Photos app is not removed."),
        "lock_timeout": (
            "Unlock lock screen timeout setting",
            "Adds the lock screen display timeout to Power Options, so the screen no longer goes dark after one minute.",
            "On the lock screen Windows turns the display off after one minute, whatever your power settings say. "
            "The “Console lock display off timeout” option controls this, but it is hidden. This tweak shows it in "
            "Control Panel → Power Options → Change advanced power settings → Display, where you can set your own "
            "timeout. The tweak itself does not change the timeout."),
        "desktop_shortcuts": (
            "Restart and Refresh icons shortcuts",
            "Creates two desktop shortcuts: restart the PC and refresh the icon cache.",
            "Creates two shortcuts on your desktop. Restart restarts the PC immediately, without asking, so save your "
            "work first; programs with unsaved changes can still stop the restart. Refresh icons runs ie4uinit.exe "
            "-show, which rebuilds the icon cache and redraws the desktop; it helps when icons look wrong after "
            "installing or removing programs. Revert deletes both shortcuts."),
        "registry_backup": (
            "Automatic registry backup",
            "Windows keeps a copy of the registry in RegBack again, for repairs when it does not start.",
            "Up to Windows 10 version 1803, Windows kept a copy of the registry in "
            "C:\\Windows\\System32\\config\\RegBack, refreshed by the RegIdleBackup task during automatic maintenance, "
            "and a damaged registry could be repaired from that copy in the recovery environment. Since then the task "
            "runs but saves nothing, to save disk space. This tweak turns the copies back on with the value Microsoft "
            "documents for it; the first copy is made after a restart, and the task refreshes it from then on. It "
            "does not replace restore points, and SimpleTool still asks for one before applying."),
        "verbose_status": (
            "Detailed sign-in and shutdown messages",
            "Windows says what it is doing while you sign in, sign out and shut down.",
            "Instead of a plain Welcome or Shutting down, Windows shows each step: applying your settings, starting "
            "services, running sign-in scripts, waiting for programs to close. When sign-in or shutdown takes long, "
            "the step that stays on the screen tells you what is slow. This is the Windows policy “Display highly "
            "detailed status messages”, which administrators use for exactly that; it changes nothing else. The "
            "messages appear from the next sign-in."),
        "pointer_precision": (
            "Turn off pointer acceleration",
            "The pointer moves the same distance for the same mouse movement, however fast you move it.",
            "With “Enhance pointer precision” on, Windows speeds the pointer up when you move the mouse fast and "
            "slows it down when you move it slowly. It helps with a touchpad or a poor mouse, but it makes aiming in "
            "games and precise work inconsistent, because the same hand movement moves the pointer a different "
            "distance. This tweak turns it off, the same box as Control Panel → Mouse → Pointer Options, by setting "
            "the mouse thresholds and acceleration to zero. The pointer speed slider stays as it is. The change "
            "takes effect after you sign out and back in."),
        "accessibility_hotkeys": (
            "No Sticky Keys prompt on Shift",
            "Pressing Shift five times or holding it no longer opens accessibility prompts, for example in games.",
            "Windows asks whether to turn on Sticky Keys when Shift is pressed five times, Filter Keys when the "
            "right Shift is held for eight seconds, and Toggle Keys when Num Lock is held for five seconds. In games "
            "these prompts pop up in the middle of play and switch to the desktop. This tweak turns off those "
            "keyboard shortcuts, the same boxes as Settings → Accessibility → Keyboard. It writes Windows' default "
            "settings of the three features without the shortcuts, so if you use Sticky Keys, Filter Keys or Toggle "
            "Keys, do not apply it. The change takes effect after you sign out and back in."),
        "lock_screen_tips": (
            "No tips on the lock screen",
            "The lock screen shows your picture without Microsoft's facts, tips and suggestions.",
            "With a picture or a slideshow on the lock screen, Windows adds texts on top of it: fun facts, tips and "
            "suggestions for Microsoft products. This tweak turns off “Get fun facts, tips, tricks, and more on your "
            "lock screen” in Settings → Personalization → Lock screen. With Windows Spotlight as the lock screen "
            "background, Windows shows information about the picture anyway; the switch works for a picture or a "
            "slideshow."),
        "store_open_with": (
            "No Microsoft Store in “Open with”",
            "Opening a file of an unknown type does not offer to look for an app in the Microsoft Store.",
            "When no program is set for a file type, Windows asks how to open the file and offers to look for an app "
            "in the Microsoft Store. That line is easy to click by mistake and often leads to paid or unrelated apps. "
            "This tweak removes it from the dialog with the Windows policy made for that; the programs on this PC and "
            "“Look for another app on this PC” stay. The Store itself keeps working."),
        "spotlight_icon": (
            "No “Learn about this picture” icon",
            "Removes the Windows Spotlight icon from the desktop; the changing wallpapers stay.",
            "With Windows Spotlight as the desktop background, Windows 11 puts a “Learn about this picture” icon on "
            "the desktop, and Delete does not remove it. This tweak hides it the way Windows hides the Recycle Bin or "
            "This PC: with a value in the desktop icon settings. The pictures keep changing, nothing else is touched, "
            "and the icon comes back when you revert. If the desktop does not refresh at once, click on it and press "
            "F5."),
        "file_extensions": (
            "Show file extensions",
            "Always shows .exe, .pdf, .jpg and other extensions, so a disguised file is easier to spot.",
            "By default File Explorer hides the extensions of known file types, so “invoice.pdf.exe” looks like "
            "“invoice.pdf”. Attackers rely on this to disguise programs as documents. This tweak shows extensions for "
            "all files. Be careful when renaming: if you change the extension, the file may open in another program."),
        "open_this_pc": (
            "Open This PC with Win+E",
            "File Explorer opens on This PC with your drives instead of Home or Quick access.",
            "Win+E and the File Explorer icon open Home (Quick access on Windows 10) with recent files. This tweak "
            "makes them open This PC with your drives and folders. Recent files are still one click away in the "
            "navigation pane."),
        "empty_drives": (
            "Show empty drives",
            "Card readers and other drives without media stay visible in This PC.",
            "File Explorer hides drives without media, such as a card reader with no card or an empty DVD drive. "
            "This tweak always shows them, so every drive letter is visible and you do not have to wonder where the "
            "card reader went."),
        "long_paths": (
            "Allow long file paths",
            "Removes the 260-character path limit for programs that support long paths.",
            "By default a file path in Windows is limited to 260 characters, which breaks deep folders such as "
            "Node.js projects or archives with long names. This tweak turns on long path support for the whole "
            "system. Only programs that support it benefit (PowerShell, Python, Git, modern .NET apps); classic "
            "File Explorer dialogs and older programs keep the limit."),
        "restore_folders": (
            "Reopen folders after sign-in",
            "Folder windows that were open before you signed out or restarted open again.",
            "When you restart or sign out, open File Explorer windows are closed and lost. This tweak makes Windows "
            "reopen the folder windows that were open, in the same places, the next time you sign in."),
        "recent_history": (
            "Turn off recent files history",
            "Quick access, Start and Run stop showing recent and frequent files and programs.",
            "Windows remembers the files and folders you open and the programs you start, and shows them in Quick "
            "access, in Start (Recommended, jump lists) and in the Run dialog. This tweak stops tracking documents "
            "and programs and hides recent and frequent items in Quick access. History collected so far is no longer "
            "shown. Pinned items are not affected."),
        "menu_delay": (
            "Faster menus",
            "Submenus open instantly instead of after a 0.4-second delay.",
            "Windows waits 400 ms before it opens a submenu under the pointer, for example Open with or Send to in "
            "the context menu. This tweak cuts the delay to 20 ms, so menus open immediately. It takes effect after "
            "you sign out or restart."),
        "taskbar_left": (
            "Start button on the left",
            "Moves Start and the taskbar icons to the left edge, as in Windows 10.",
            "Windows 11 centres the Start button and the app icons on the taskbar. This tweak puts them at the left "
            "edge, where Start sat in every earlier version of Windows, so it stays in the same corner however many "
            "apps are open. It is the same choice as Settings → Personalization → Taskbar → Taskbar behaviours → "
            "Taskbar alignment. SimpleTool restarts File Explorer so the taskbar changes at once."),
        "task_view_button": (
            "Hide the Task View button",
            "Removes the Task View button from the taskbar; Win+Tab still opens Task View.",
            "The Task View button shows your open windows and virtual desktops. Most people switch windows with the "
            "taskbar or Alt+Tab, so the button takes space without use. This tweak hides it, the same switch as "
            "Settings → Personalization → Taskbar → Taskbar items. Task View itself and virtual desktops keep "
            "working: press Win+Tab."),
        "taskbar_search": (
            "Hide search on the taskbar",
            "Removes the search box or icon from the taskbar; press Win and type to search.",
            "The search box takes a large part of the taskbar, and on Windows 11 it also shows pictures and trending "
            "topics from the web. This tweak hides it, as Settings → Personalization → Taskbar → Search → Hide does. "
            "Search itself keeps working: press the Windows key and start typing, or press Win+S. Windows may now "
            "and then offer to bring the box back; the choice stays yours."),
        "widgets": (
            "Turn off Widgets",
            "Removes the Widgets board with news and weather from the taskbar and from Win+W.",
            "Widgets show news, weather, stocks and sports from MSN on a board at the left of the screen, and the "
            "taskbar button opens it as soon as the mouse passes over it. The board keeps its processes (Widgets and "
            "WebView2) running in the background and loads content from the internet. This tweak turns Widgets off "
            "with the Windows policy “Allow widgets”, as administrators do; on Windows 10 it turns off News and "
            "interests with its own policy. The button and Win+W stop working, and Settings may say that some "
            "settings are managed by your organisation. Windows protects the Widgets switch in Settings from changes "
            "by programs, which is why the policy is used. SimpleTool restarts File Explorer."),
        "taskbar_labels": (
            "Labels on taskbar buttons",
            "Every open window gets its own button with its title, combined only when the taskbar is full.",
            "By default the taskbar shows one icon per app without text, and you have to hover over it to see which "
            "window is which. This tweak shows the title of every window next to its icon and combines buttons only "
            "when the taskbar runs out of space, on the main display and on the others. It is the option “When "
            "taskbar is full” in Settings → Personalization → Taskbar → Taskbar behaviours (Windows 11 2022 Update "
            "and later; Windows 10 always had it). SimpleTool restarts File Explorer."),
        "end_task": (
            "End task from the taskbar",
            "Adds “End task” to the right-click menu of taskbar buttons: a frozen app closes without Task Manager.",
            "When an app stops responding, its window often will not close, and finding it in Task Manager takes "
            "time. Windows 11 2023 Update added an “End task” item to the menu of taskbar buttons that ends the "
            "app's process at once. It is off by default and lives in Settings → System → For developers (Advanced "
            "in newer versions). This tweak turns it on. Ending a task closes the app without saving, as Task "
            "Manager does, so use it only for apps that hang."),
        "clock_seconds": (
            "Seconds in the taskbar clock",
            "The clock in the corner of the taskbar shows seconds.",
            "The taskbar clock shows hours and minutes; to see seconds you had to open the calendar. Windows 11 2022 "
            "Update and later can show them in the clock itself: Settings → Personalization → Taskbar → Taskbar "
            "behaviours, or Time & language in newer versions. Microsoft notes that the clock then updates every "
            "second and uses a little more power, which shows on a laptop battery only over long periods. SimpleTool "
            "restarts File Explorer."),
        "start_recommendations": (
            "No tips and app suggestions in Start",
            "Start no longer recommends tips, shortcuts and new apps from Microsoft.",
            "The Recommended section of Start mixes your recent files with tips, shortcuts and apps that Microsoft "
            "suggests, including apps from the Microsoft Store. This tweak turns off “Show recommendations for tips, "
            "shortcuts, new apps, and more” in Settings → Personalization → Start. Your recent files and apps are "
            "not affected: they have their own switches. Start reads the setting the next time it opens."),
        "start_account_notifications": (
            "No account notifications in Start",
            "Start stops reminding you about your Microsoft account, backup and OneDrive.",
            "Windows 11 shows notifications next to your name in Start: to finish setting up your Microsoft account, "
            "to back up your files, to try OneDrive or Microsoft 365. This tweak turns off “Show account-related "
            "notifications” in Settings → Personalization → Start. Your account and its settings do not change, and "
            "important security messages still come from Windows Security."),
        "start_web_search": (
            "No web results in Windows search",
            "Search in Start and on the taskbar shows the apps, files and settings of this PC, without Bing.",
            "When you type in Start or in the taskbar search, Windows also sends what you type to Bing and mixes web "
            "results and suggestions into the list, which makes it slower and sends your searches to Microsoft. This "
            "tweak turns off the Bing switch of Windows 10 and, as administrator, sets the policy that Windows 11 "
            "follows for the search box (DisableSearchBoxSuggestions). Microsoft documents that policy for the "
            "search box of File Explorer: with it, Explorer also stops suggesting your earlier searches. Search on "
            "the PC keeps working. The change shows after you sign out and back in."),
        "classic_menu": (
            "Classic right-click menu",
            "Windows 11 shows the full menu at once, with no “Show more options”.",
            "Windows 11 opens a short menu first and keeps the rest, including the items SimpleTool adds, behind "
            "“Show more options” (Shift+F10). This tweak brings back the full Windows 10 style menu for your account: "
            "the registry entry of the new menu’s component is overridden with an empty one, so Explorer loads the "
            "classic menu. SimpleTool restarts Explorer after applying or reverting, so open folder windows close for "
            "a moment. Not needed on Windows 10, where the menu is already like that."),
        "copy_move_to": (
            "Copy to folder and Move to folder",
            "Right-click a file or folder to copy or move it to a folder you pick from a tree.",
            "Adds two classic Windows commands to the right-click menu of files and folders. “Copy to folder…” and "
            "“Move to folder…” open a small window with the folder tree, you pick the destination, and Windows copies "
            "or moves the selection there, without a second Explorer window. The commands are Windows’ own shell "
            "extensions, which only ever needed to be switched on in the registry, so they come in your language. On "
            "Windows 11 they are under “Show more options”, unless the classic menu tweak is on."),
        "take_ownership": (
            "Take ownership",
            "Shift + right-click a file or folder to give Administrators full access to it. Be careful with system files.",
            "System files and folders often belong to TrustedInstaller, so even administrators get “Access denied” "
            "when they try to change or delete them. This tweak adds Take ownership to the menu you get with Shift + "
            "right-click on files and folders. After a UAC prompt it makes the Administrators group the owner and "
            "gives it full control, including everything inside a folder. Changing permissions of Windows system "
            "files can break Windows or its updates, so use it on your own data and only when you know why access "
            "is denied."),
        "firewall": (
            "Block a program in the firewall",
            "Shift + right-click an .exe to add or remove Windows Firewall rules that block it.",
            "Adds two items to the Shift + right-click menu of .exe files. Block in the firewall creates Windows "
            "Defender Firewall rules that block the program's inbound and outbound connections; Unblock in the "
            "firewall deletes those rules. Both need administrator rights (a UAC prompt). The rules are named "
            "“SimpleTool - <path>”, so you can find them in wf.msc. Useful for programs that should work offline, "
            "for example to stop them updating."),
        "cmd_desktop": (
            "Command Prompt from the desktop menu",
            "Right-click the desktop to open Command Prompt in the Desktop folder.",
            "Adds Command Prompt to the menu you get when you right-click an empty spot on the desktop. It opens "
            "cmd.exe in the Desktop folder without administrator rights. On Windows 11 the item is under “Show more "
            "options”."),
        "file_hash": (
            "File checksums",
            "Copies a file's MD5, SHA1, SHA256, SHA384 or SHA512 checksum to the clipboard.",
            "Adds a Checksum submenu to every file. Pick an algorithm (MD5, SHA1, SHA256, SHA384 or SHA512) and the "
            "checksum is copied to the clipboard in lowercase. Compare it with the checksum on the download page to "
            "make sure the file is complete and has not been tampered with. It uses PowerShell's Get-FileHash, so "
            "large files take a few seconds."),
        "copy_image": (
            "Copy image",
            "Copies the picture itself, not the file, so you can paste it straight into a chat or document.",
            "Adds Copy image to BMP, GIF, ICO, JPEG, PNG and TIFF files. Ctrl+C on a file normally copies the file "
            "itself, which many chats and editors cannot paste as a picture. This item copies the image content, so "
            "you can paste it straight into a chat, a document or a graphics editor."),
        "new_files": (
            "Batch and .reg files in New",
            "Adds Windows Command Script (.cmd) and Registration Entries (.reg) to the New menu.",
            "Adds Windows Command Script (.cmd) and Registration Entries (.reg) to the New menu in File Explorer, so "
            "you can create an empty batch file or registry file right in the current folder. It changes the menu "
            "for every user of the PC, so it needs administrator rights."),
        "hidden_items": (
            "Hidden items toggle",
            "Right-click a folder or its background to show or hide hidden files in one click.",
            "Adds Windows' own Hidden items command to the right-click menu of folders and of the empty area inside "
            "a folder. It shows or hides hidden files and folders in one click, the same as View → Show → Hidden "
            "items. Protected operating system files stay hidden."),
        "notepad": (
            "Notepad for .nfo files and files without a program",
            "Adds Edit with Notepad for files without an associated program and opens .nfo files as text.",
            "Files without an associated program bring up the “How do you want to open this file?” dialog. This "
            "tweak adds Edit to their right-click menu, which opens them in Notepad. It also makes .nfo files (text "
            "notes that come with downloads) open in Notepad instead of System Information, which cannot read them."),
        "this_pc_tools": (
            "Tools in the This PC menu",
            "Right-click This PC for Control Panel, Device Manager, Services, Disk Management, Registry Editor, "
            "Programs and Features, and restarts into Safe Mode.",
            "Adds frequently needed tools to the right-click menu of This PC: Control Panel, Device Manager, "
            "Services, Disk Management, Registry Editor and Programs and Features. The Safe Mode submenu sets the "
            "next startup mode with bcdedit and restarts the PC: Safe Mode, with networking or with Command Prompt; "
            "Restart normally leaves Safe Mode. The PC restarts right after the UAC prompt, so save your work first. "
            "On Windows 11 the items are under “Show more options”."),
    },
    "menu": {
        "take_ownership": "Take ownership",
        "firewall_block": "Block in the firewall",
        "firewall_allow": "Unblock in the firewall",
        "cmd": "Command Prompt",
        "hash": "Checksum",
        "hash_copy": "Copy {}",
        "copy_image": "Copy image",
        "control_panel": "Control Panel",
        "device_manager": "Device Manager",
        "services": "Services",
        "disk_management": "Disk Management",
        "registry_editor": "Registry Editor",
        "programs": "Programs and Features",
        "safe_mode": "Safe Mode",
        "restart_normal": "Restart normally",
        "restart_safe": "Restart in Safe Mode",
        "restart_network": "Restart in Safe Mode with Networking",
        "shortcut_restart": "Restart",
        "shortcut_refresh": "Refresh icons",
    },
    "groups": {
        "telemetry": "Telemetry and data collection",
        "location": "Location and maps",
        "performance": "Performance and features",
        "gaming": "Xbox and games",
        "security": "Security and core services",
    },
    "services": {
        "DiagTrack": ("Connected User Experiences and Telemetry",
                      "Collects diagnostic and usage data and sends it to Microsoft. Windows works without it; "
                      "Windows Update and the Store do not depend on it. The Turn off Windows telemetry tweak disables it."),
        "dmwappushservice": ("Device Management WAP Push",
                             "Delivers device management (MDM) messages and is part of the telemetry pipeline. Safe to "
                             "disable on a home PC; needed if your organisation manages the PC with Intune or another MDM."),
        "diagnosticshub.standardcollector.service": (
            "Microsoft Diagnostics Hub Standard Collector",
            "Collects real-time event traces for the Visual Studio and Windows diagnostic tools. Not needed unless "
            "you profile apps in Visual Studio."),
        "WerSvc": ("Windows Error Reporting",
                   "Sends crash and hang reports to Microsoft and offers solutions. When it is off, crashes are not "
                   "reported, Windows cannot suggest fixes and local crash dumps may not be collected."),
        "PcaSvc": ("Program Compatibility Assistant",
                   "Watches programs for known compatibility problems and offers fixes for old software; it also "
                   "reports what you install. Safe to turn off on a modern PC, but those prompts disappear."),
        "NvTelemetryContainer": ("NVIDIA Telemetry Container",
                                 "Reports NVIDIA driver usage. Not needed for games or the driver. Newer drivers no "
                                 "longer install it."),
        "wisvc": ("Windows Insider Service",
                  "Needed only for the Windows Insider Program (preview builds). Starts manually and stays idle on most PCs."),
        "RetailDemo": ("Retail Demo Service",
                       "Runs the demo mode of display PCs in shops. Not used on normal PCs."),
        "lfsvc": ("Geolocation Service",
                  "Finds the PC's location for apps and Windows features. When it is off, maps, weather and the "
                  "automatic time zone cannot see where you are. The Turn off location tweak blocks location with "
                  "policies and leaves the service alone."),
        "MapsBroker": ("Downloaded Maps Manager",
                       "Manages offline maps for the Maps app. Needed only if you use offline maps."),
        "SysMain": ("SysMain (Superfetch)",
                    "Learns which programs you use and preloads them into memory so they start faster. Useful on hard "
                    "drives; on SSDs the gain is small. Turning it off reduces disk activity on slow PCs but makes "
                    "programs start slower."),
        "WSearch": ("Windows Search",
                    "Indexes files, e-mail and other content so search in Start, File Explorer and Outlook is fast. "
                    "Without it search still works, but much slower and finds less."),
        "Spooler": ("Print Spooler",
                    "Manages printing and printer drivers. Without it you cannot print or use Print to PDF. If you "
                    "never print, turning it off also closes a frequently attacked service."),
        "Fax": ("Fax", "Sends and receives faxes through a fax modem. Almost no PC needs it."),
        "XblAuthManager": ("Xbox Live Auth Manager",
                           "Signs in to Xbox services for games and the Xbox app. Needed for Game Pass, achievements "
                           "and multiplayer in Microsoft Store games."),
        "XblGameSave": ("Xbox Live Game Save",
                        "Syncs game saves with Xbox cloud storage. Needed if you play Xbox or Game Pass games on "
                        "several devices."),
        "XboxNetApiSvc": ("Xbox Live Networking Service",
                          "Provides Xbox Live multiplayer connectivity (network checks, NAT). Needed for online play "
                          "in Xbox and Game Pass games."),
        "XboxGipSvc": ("Xbox Accessory Management Service",
                       "Manages Xbox controllers and accessories connected by USB or the wireless adapter (firmware, "
                       "settings). Needed if you use an Xbox controller."),
        "WinDefend": ("Microsoft Defender Antivirus Service",
                      "Real-time protection against malware. It should be running unless another antivirus is "
                      "installed, which turns Defender off by itself. SimpleTool does not change it."),
        "mpssvc": ("Windows Defender Firewall",
                   "Filters network connections. Keep it running: without it firewall rules do not work, including "
                   "the ones created by Block in the firewall."),
        "wuauserv": ("Windows Update",
                     "Downloads and installs Windows updates. Usually starts manually when needed. Turning it off "
                     "leaves the PC without security updates."),
        "RemoteRegistry": ("Remote Registry",
                           "Lets other computers on the network read and change this PC's registry. Off by default on "
                           "Windows 10 and 11; keep it off unless an administrator needs it."),
        "Schedule": ("Task Scheduler",
                     "Runs scheduled tasks for Windows and programs; SimpleTool reads the task list through it. It "
                     "cannot be turned off the usual way, and many Windows features break when it is not running."),
        "EventLog": ("Windows Event Log",
                     "Records system and program events used for troubleshooting. Keep it running: other services "
                     "depend on it, and Windows cannot be diagnosed without it."),
    },
    "diag": {
        "ram_load": ("Memory use",
                     "How much of the RAM is in use right now. Above 80–90% Windows starts moving memory out to the page "
                     "file on the drive, and programs stutter, switch slowly and reload browser tabs. Close what you do "
                     "not need: the list shows the programs that take the most. Browsers, Discord and similar programs "
                     "can be kept within a limit on the Memory limiter page."),
        "ram_size": ("Installed memory",
                     "How much RAM Windows can use. Windows 10 and 11 with a browser and a few programs need about 8 GB "
                     "to run smoothly; with 4 GB or less the PC uses the page file all the time and slows down. Windows "
                     "reports a little less than is installed, because part of it is reserved for the graphics and the "
                     "firmware. If it can use much less than is installed, more memory does not help: check Maximum "
                     "memory in msconfig → Boot → Advanced options, the memory settings in the BIOS, and that every "
                     "module sits firmly. Otherwise the only real fix is more memory."),
        "pagefile": ("Page file",
                     "The page file is where Windows keeps memory that is not needed right now, and it sets how much "
                     "memory programs may take in total (the commit limit). When it is off or the limit is almost used "
                     "up, programs crash with out-of-memory errors and some games do not start, even when RAM looks "
                     "free. Keep the page file on and let Windows choose its size: Virtual memory → Automatically "
                     "manage paging file size for all drives. "
                     "When memory runs out, Windows writes a warning to its log with the programs that took the "
                     "most: the list shows them. "
                     "A page file limited to a small fixed size, or set on a drive that is gone or full, leads to "
                     "the same out-of-memory crashes."),
        "cpu_load": ("Processor load",
                     "How busy the processor was during the second SimpleTool measured it. A constant load above 80% "
                     "while nothing heavy is running means a program works in the background: the list shows which. "
                     "Check a program you do not know with your antivirus. Updates and indexing keep the processor "
                     "busy for a while after the PC starts, so check again in a few minutes. "
                     "SimpleTool also measures how much time drivers spend on hardware interrupts: a driver that "
                     "keeps one processor busy with them makes sound crackle and games stutter while the total load "
                     "looks low. LatencyMon names the driver; most often it is a network, sound, USB or storage "
                     "driver that needs an update."),
        "power_plan": ("Power plan",
                       "The Power saver plan and the Windows 11 power mode “Best power efficiency” hold the processor "
                       "at lower speeds. That saves the battery of a laptop, but on a plugged-in PC everything gets "
                       "slower, games most of all. Choose the Balanced or High performance plan, and on Windows 11 the "
                       "Balanced or Best performance power mode. "
                       "The same happens when the plan turns turbo boost off or caps the processor's frequency or "
                       "maximum state. "
                       "A plan that never lets the processor rest (idle turned off, as some tweaking tools set it) "
                       "keeps it at 100% in Task Manager, hot and loud. Sleep can disappear too: when a tool turns "
                       "Modern Standby off on a PC that has no other sleep state, or a policy forbids standby."),
        "refresh_rate": ("Display refresh rate",
                         "How many times a second each display draws a new picture. Many monitors support 120 or "
                         "144 Hz and more but run at 60 Hz after a driver update or with the wrong cable: motion is "
                         "less smooth and games feel slower. Choose the highest rate in Display settings → Advanced "
                         "display. If it is not offered, use a DisplayPort or high-speed HDMI cable and update the "
                         "graphics driver."),
        "startup_apps": ("Startup programs",
                         "Programs that start by themselves when you sign in to Windows. Each one makes the start "
                         "slower and keeps using memory and the processor in the background. More than ten is a lot: "
                         "turn off the ones you do not need right away in Startup apps. They still work when you open "
                         "them yourself. "
                         "From the last starts Windows measured, the check also names the programs that cost the "
                         "most, as Task Manager's “Startup impact” counts it: more than a second of processor time or "
                         "more than 3 MB read from the drive is high."),
        "game_dvr": ("Background game recording",
                     "Xbox Game Bar can record the last minutes of every game all the time, so that a clip can be saved "
                     "afterwards. The constant recording takes graphics and drive resources and lowers FPS, especially "
                     "on weaker PCs. If you do not save clips this way, turn off Record what happened in the capture "
                     "settings."),
        "uptime": ("Time since restart",
                   "How long Windows has run without a restart. Over days and weeks memory leaks in drivers and programs "
                   "add up and updates wait to be finished, so the PC gets slower. Restart it at least once a week. With "
                   "Fast startup on, Shut down only hibernates Windows and does not count: use Restart."),
        "disk_space": ("Free space",
                       "Windows needs free space on its own drive for updates, the page file, temporary files and "
                       "restore points. With less than about 20 GB free, updates fail and the PC slows down; below "
                       "5 GB programs can stop working. Free up space in Storage settings: Temporary files and Cleanup "
                       "recommendations show what can be removed safely."),
        "disk_health": ("Drive health",
                        "What the drives report about themselves (S.M.A.R.T. and their own checks). Warning or "
                        "failing means the drive is wearing out or breaking down: it can stop working at any moment and "
                        "take your files with it. Copy your important files somewhere else now, then replace the "
                        "drive. "
                        "Run as administrator, SimpleTool also reads how worn each SSD is: at 100% it has reached "
                        "the wear its maker rates it for. "
                        "NVMe drives and hard disks are read directly, as CrystalDiskInfo does: an NVMe drive's "
                        "critical warning, spare blocks, data errors and how much of its rated endurance is used; a "
                        "hard disk's reallocated, pending and unreadable sectors."),
        "system_drive": ("Windows drive",
                         "The type of drive Windows is on. A hard disk (HDD) is many times slower than an SSD at the "
                         "small reads Windows does all the time: a slow start, freezes when programs open and the disk "
                         "at 100% in Task Manager. Moving Windows to an SSD is the upgrade that helps such a PC most. "
                         "On an SSD TRIM must stay on: without it the drive gets slower as it fills up. Turn it back "
                         "on with “fsutil behavior set DisableDeleteNotify 0” as administrator. "
                         "Windows on eMMC flash, a memory card or a USB drive is slow at everything."),
        "disk_errors": ("Drive errors",
                        "Errors that the drives and the file system recorded in the Windows log over the last 30 days. "
                        "Bad blocks, paging and controller errors and file system damage are signs of a failing drive "
                        "or a bad cable: back up your files and test the drive with its maker's tool. Retries and "
                        "resets on their own often come from power saving or a loose cable and cause short freezes. "
                        "Errors from memory sticks and cards that were pulled out are normal and only noted."),
        "temp_files": ("Temporary files",
                       "The size of your temporary folder (%TEMP%). Programs leave installers, caches and logs there "
                       "and often do not clean them up. A few gigabytes are normal; more only takes space. Delete them "
                       "in Storage settings → Temporary files, or open the folder and delete what is there: files in "
                       "use are skipped."),
        "crashes": ("Blue screens and sudden shutdowns",
                    "A blue screen (a stop error) means Windows hit a fault it could not recover from, most often in a "
                    "driver or in the hardware. A sudden shutdown means the PC turned off or restarted without shutting "
                    "down: a power cut, holding the power button, overheating or a power supply problem. Reliability "
                    "Monitor shows every event and what came before it; the stop code helps to find the cause. "
                    "When Windows hangs while shutting down and the PC is then turned off, it also counts as turned "
                    "off without shutting down: the list says when that happened. A driver or program that does not "
                    "let Windows finish is the usual cause. "
                    "Next to each stop code the list says what it usually points to: a driver, the memory, the "
                    "graphics, the drive, the hardware or sleep."),
        "app_crashes": ("Program crashes",
                        "Programs that closed with an error or stopped responding over the last 14 days, according to "
                        "the Windows log. One program crashing again and again usually needs an update or a reinstall; "
                        "many different programs crashing point to a common cause: memory, a driver or an overlay. "
                        "Reliability Monitor shows the details of every crash. "
                        "The list also names the module a program crashed in: an overlay (Discord, Steam, RivaTuner, "
                        "OBS), the graphics driver, or Windows' own code."),
        "crash_files": ("Crash reports outside the Windows log",
                       "Browsers built on Chromium (Chrome, Edge, Brave, Opera, Vivaldi), programs built on Electron "
                       "(Discord, Visual Studio Code, Teams, Slack, Signal, WhatsApp), Steam, the Epic Games and Riot "
                       "launchers and some others catch their own crashes: they write a report to their folder and "
                       "close the process before Windows notices, so these crashes never reach Event Viewer or "
                       "Reliability Monitor. SimpleTool counts the reports of the last 14 days in those folders, and "
                       "the reports waiting in Windows Error Reporting. A program that crashes again and again needs an "
                       "update, a reset of its profile or the removal of an extension; for browsers the count also "
                       "includes crashes of a single tab or of the graphics process."),
        "live_kernel": ("Hangs recovered without a blue screen",
                       "When a driver stops responding, Windows can sometimes recover instead of showing a blue screen: "
                       "it saves a live kernel dump to C:\\Windows\\LiveKernelReports and carries on. The folder name "
                       "says what hung: WATCHDOG is the graphics driver or the graphics card (the screen freezes or "
                       "goes black for a few seconds), NDIS the network driver, USBHUB3 the USB controller, "
                       "PoW32kWatchdog and PDC a hang while going to sleep or waking up. Reliability Monitor shows them "
                       "as LiveKernelEvent only while Windows Error Reporting is on; the files stay either way. Reading "
                       "the folder needs administrator rights; without them SimpleTool can only tell which components "
                       "ever left a dump."),
        "conflicting_software": ("Programs with documented problems",
                                "Installed programs and drivers whose problems their makers, Microsoft or game "
                                "developers have documented: audio software that crashes games right after start "
                                "(Nahimic, Sonic Studio), the inpoutx64 driver of lighting and monitoring tools that "
                                "Windows now blocks because games crash with it, network “boosters” that load the "
                                "processor (Killer, cFosSpeed), an old RivaTuner next to Overwolf, virtual machines "
                                "slowed down by core isolation, and “optimizers” and “repair tools” that antivirus "
                                "makers list as unwanted or that regulators fined. Each line says what was reported and "
                                "what to do. SimpleTool removes nothing itself."),
        "gpu_resets": ("Graphics driver crashes",
                       "Windows restarts the graphics driver when it stops responding for a few seconds: the screen "
                       "goes black or freezes, and a game may close. The NVIDIA driver also records its own errors, "
                       "and Windows reports graphics engines that stopped responding. The usual causes are an old or "
                       "damaged driver, overclocking, an overheating graphics card or a weak power supply. Install "
                       "the latest driver from the maker of the graphics card (NVIDIA, AMD or Intel); if it goes on, "
                       "check the temperatures, remove the overclock and check the card's power cables."),
        "whea": ("Hardware errors",
                 "Errors that the processor, the memory or the PCI Express bus reported to Windows (WHEA). A fatal "
                 "error usually ends in a blue screen. Corrected errors do not stop the PC, but many of them point to "
                 "unstable overclocking or memory (XMP/EXPO) settings, a failing part or an outdated BIOS. The details "
                 "are in Event Viewer → Windows Logs → System, source WHEA-Logger. "
                 "Corrected processor and memory errors are a warning sign even when there are few."),
        "devices": ("Devices",
                    "Devices that Windows marks with a warning in Device Manager: no driver, a driver that does not "
                    "start, or a device that reported a problem. A resource conflict (code 12) means two devices want "
                    "the same resource. Install the driver from the device's maker, or uninstall the device in Device "
                    "Manager and restart the PC so that Windows sets it up again."),
        "battery": ("Battery wear",
                    "How much charge the battery holds compared with when it was new. Every battery wears out; below "
                    "60% the laptop runs noticeably shorter on battery, and below 40% it may turn off suddenly under "
                    "load. The only fix is a new battery. "
                    "Laptops that report it also show the number of charge cycles."),
        "antivirus": ("Antivirus",
                      "Which antiviruses Windows Security Center sees. Without real-time protection the PC is open to "
                      "malware. Two active antiviruses at once conflict: they scan the same files twice, slow the PC "
                      "down and can make each other crash. Keep one. When you install another antivirus, Microsoft "
                      "Defender turns itself off, and that is normal."),
        "windows_update": ("Windows Update",
                           "When Windows last installed updates. Updates close security holes and fix bugs, driver "
                           "problems included. If the service is disabled or a policy turns updates off (other "
                           "optimization tools often leave this behind), Windows stops getting fixes. Open Windows "
                           "Update and install what it offers. "
                           "An update that keeps failing is listed with its error code, which Microsoft's support "
                           "site explains. "
                           "Also noted: updates taken from another server (WSUS) on a PC no organization manages, "
                           "policies that block Windows Update, and updates paused far beyond the five weeks Settings "
                           "allows. Tools that “stop updates” leave these behind."),
        "pending_restart": ("Restart pending",
                            "Windows has installed updates that are finished only after a restart. Until then old and "
                            "new files live side by side, which can cause errors and slow the PC down, and new updates "
                            "may wait. Save your work and restart the PC."),
        "windows_support": ("Windows version",
                            "Microsoft supports each version of Windows for a limited time; after that it gets no "
                            "security updates. Windows Update offers the newest version for free. Windows 10 support "
                            "ended on 14 October 2025: since then only PCs enrolled in Extended Security Updates get "
                            "security fixes, home PCs until 12 October 2027."),
        "proxy": ("Proxy server",
                  "A proxy server is set for this account: browsers and many programs send their internet traffic "
                  "through it. A VPN or an antivirus may set one on purpose, but a proxy you do not know about can be "
                  "left by malware or by a program removed long ago, and it causes errors and slow internet. If you "
                  "did not set it, turn it off in Proxy settings."),
        "hosts": ("Hosts file",
                  "The hosts file tells Windows which address to use for a name before the internet is asked. Blocking "
                  "telemetry there is fine, but blocking addresses Windows itself needs breaks Windows Update, the "
                  "Microsoft Store, activation, sign-in or Xbox. A hosts file with tens of thousands of lines also "
                  "slows down every connection. Edit it as administrator: put # at the start of a line to turn it "
                  "off."),
        "graphics_driver": ("Graphics driver",
                            "Which driver the graphics card works with. Without its own driver Windows runs it on "
                            "the Microsoft Basic Display Adapter: no 3D acceleration, a low resolution and refresh "
                            "rate, slow video and scrolling, and games do not start. A graphics card driver that is "
                            "years old lacks the fixes and optimisations newer games need. Install the latest driver "
                            "from NVIDIA, AMD or Intel, or the one Windows Update offers under Optional updates. "
                            "A graphics card disabled in Device Manager leaves games on the processor's graphics: "
                            "enable it there. NVIDIA drivers older than 581.94 lose a lot of FPS in some games after "
                            "the October 2025 Windows update."),
        "display_output": ("Monitor connection",
                           "Which graphics the monitor is plugged into. A desktop with a graphics card also has "
                           "video outputs on the motherboard, and they belong to the graphics built into the "
                           "processor. A monitor plugged in there gets its picture from the processor: games run "
                           "much slower, or Windows renders them on the card and copies every frame across, which "
                           "costs FPS and adds delay. Plug the monitor cable into the outputs of the graphics card, "
                           "usually lower down on the back of the PC."),
        "boot_options": ("Boot and debugging options",
                         "Settings that limit Windows or switch on modes for developers. The number of processors "
                         "and the maximum memory in System Configuration (msconfig → Boot → Advanced options) do not "
                         "speed anything up, as some guides claim: they make Windows use fewer cores or less memory. "
                         "Test mode lets unsigned drivers load, and anti-cheats such as Riot Vanguard and BattlEye "
                         "refuse to run with it. Kernel debugging is meant for driver developers. Driver Verifier "
                         "slows the PC down and crashes it on purpose to catch a faulty driver. With graphics driver "
                         "recovery turned off, every driver hang becomes a frozen PC or a blue screen. Undo what you "
                         "did not set on purpose: clear the limits in msconfig, run “bcdedit /set testsigning off”, "
                         "“bcdedit /debug off” and “verifier /reset” as administrator, then restart. "
                         "Forcing the HPET timer (useplatformclock) is meant for debugging and can lower FPS: remove "
                         "it with “bcdedit /deletevalue useplatformclock”."),
        "memory_test": ("Memory test",
                        "The result of the last Windows Memory Diagnostic test, if it was run on this PC. Errors "
                        "mean a memory module is faulty or unstable: that causes random crashes, blue screens and "
                        "damaged files. Remove overclocking and XMP/EXPO settings in the BIOS and test again; if "
                        "errors remain, test the modules one by one and replace the faulty one."),
        "services": ("Failing services",
                     "Windows services that failed to start or stopped with an error again and again over the last "
                     "week, according to the Windows log. The feature such a service provides does not work. Often "
                     "it is left over from a program that was removed or updated badly, or another program blocks "
                     "it. Reinstall or update the program it belongs to; for a Windows service run “sfc /scannow” "
                     "and then “DISM /Online /Cleanup-Image /RestoreHealth” as administrator."),
        "memory_integrity": ("Memory integrity",
                             "Memory integrity (core isolation) protects Windows from malicious and vulnerable "
                             "drivers. Microsoft notes that it can lower performance in some games, more so on "
                             "processors without MBEC/GMET, and from October 2026 Windows updates turn it on by "
                             "themselves on PCs that support it. If a game has run worse since, you can turn it off "
                             "in Windows Security → Device security → Core isolation, but the PC loses that "
                             "protection. Otherwise keep it on."),
        "network": ("Local network",
                    "Windows records when another device on the local network uses the same IP address as this PC. "
                    "Then the connection drops or the internet works only now and then. Usually a device has a fixed "
                    "address that the router also hands out. Restart the router, and give fixed addresses only "
                    "outside the range the router assigns, or let the router assign every address. "
                    "A wired connection at 100 Mb/s instead of a gigabit almost always means a damaged cable or a "
                    "bad port."),
        "memory_config": ("Memory modules",
                          "How the memory modules are installed. With one module the processor reads memory over one "
                          "channel instead of two: games get noticeably fewer frames, and the graphics built into "
                          "the processor suffer most. A kit rated for a higher speed runs at the basic speed until "
                          "XMP or EXPO is turned on in the BIOS. Modules of different kinds run at the speed of the "
                          "slowest and can be unstable. Install memory in pairs from one kit, in the slots the "
                          "motherboard manual names (usually A2 and B2), and turn on XMP/EXPO."),
        "kernel_memory": ("Driver memory",
                          "Memory that Windows' drivers keep for themselves (the non-paged pool). It never moves to "
                          "the page file, so when a driver leaks it, the RAM fills up although no program in Task "
                          "Manager uses it. Usually it is less than a gigabyte. Network, VPN, antivirus, RGB and "
                          "monitoring drivers are the usual culprits: update or remove the one you installed last; a "
                          "restart frees the memory for a while."),
        "cpu_microcode": ("Intel 13th and 14th Gen processor",
                          "Intel's 13th and 14th Gen Core i5, i7 and i9 desktop processors can degrade with the "
                          "voltage their old microcode requests: games crash, files fail to unpack, blue screens "
                          "appear. Intel fixed it with microcode 0x12B in 2024 and released 0x12F in 2025; it "
                          "reaches the processor with a BIOS update from the motherboard maker. Update the BIOS and "
                          "use its Intel Default Settings profile. If the PC already crashes, the processor may have "
                          "degraded: Intel extended the warranty of these processors to five years."),
        "x3d_cores": ("Ryzen X3D cores",
                      "A Ryzen 9 X3D processor has two sets of cores, and only one has the extra 3D V-Cache that "
                      "makes games fast. Windows sends games to those cores through AMD's chipset driver (3D V-Cache "
                      "Performance Optimizer) and the Xbox Game Bar, which recognises games. Without them games may "
                      "land on the other cores and run slower. Install the latest AMD chipset driver, keep the Xbox "
                      "Game Bar installed and Game Mode on."),
        "gpu_link": ("Graphics card slot",
                     "How many PCI Express lanes the graphics card works with. A card built for 16 lanes that gets 4 "
                     "or fewer loses a large share of its speed in games. Usually it sits in a lower slot of the "
                     "motherboard, a riser cable is faulty, or the slot shares its lanes with an M.2 drive. Put the "
                     "card in the top long slot and check in the motherboard manual which M.2 slots take lanes from "
                     "it."),
        "gpu_preference": ("Graphics preference",
                           "In Settings → Display → Graphics each program can be told which graphics to use. A "
                           "program set to Power saving runs on the processor's graphics even when the PC has a "
                           "graphics card, and games run much slower. Set games to High performance or let Windows "
                           "decide."),
        "rgb_software": ("Lighting programs",
                         "Programs that control the lighting of the motherboard, memory and fans talk to the same "
                         "chips. Two of them running at once fight over those chips: the lighting flickers, the PC "
                         "stutters, and some programs crash or lose their settings. Keep one of them, or turn off "
                         "its lighting control, and remove the others from startup."),
        "throttling": ("Processor slowed down",
                       "Windows records when the firmware holds the processor below its normal speed: it is too hot, "
                       "the power supply limits it, or a power limit is set in the BIOS. On a desktop this should be "
                       "rare. Clean the dust out of the cooler and the case, check that the cooler sits firmly and "
                       "its fan spins, and check the power limits in the BIOS."),
        "core_services": ("Disabled services",
                          "Windows services that “debloat” and “optimization” tools turn off. Windows works on "
                          "without them, but what they are for breaks: updates, installing programs, sound, the "
                          "firewall, the clock or Xbox. Set their startup type back to Automatic or Manual in "
                          "Services, as Windows has it, and restart the PC. Services that only take away one feature "
                          "are noted. "
                          "Among them: Delivery Optimization, without which Windows Update and the Store fail with "
                          "error 0x80004002, the service that repairs Windows Update, and the Security Center service "
                          "Windows Security relies on."),
        "system_files": ("System files",
                         "Whether Windows has recorded damage in its own system files (the component store). Damaged "
                         "files cause errors, updates that do not install and features that do not work. Run “DISM "
                         "/Online /Cleanup-Image /RestoreHealth” and then “sfc /scannow” as administrator. If the "
                         "damage cannot be repaired, reinstall Windows over itself and keep your files: on Windows "
                         "11 Settings → System → Recovery → Fix problems using Windows Update."),
        "vc_runtime": ("Visual C++ runtime",
                       "Most programs and games need the Microsoft Visual C++ runtime. Programs built with newer "
                       "versions of Visual Studio crash at start, often without a message, when the runtime in "
                       "Windows is older than 14.40. Install the latest Visual C++ Redistributable for x64 and for "
                       "x86 from Microsoft (aka.ms/vc14/vc_redist.x64.exe and aka.ms/vc14/vc_redist.x86.exe)."),
        "media_pack": ("Media features",
                       "N editions of Windows come without Windows Media components. Without them many games and "
                       "launchers do not start, and videos do not play. Install the Media Feature Pack: Settings → "
                       "System → Optional features → Add an optional feature."),
        "security_settings": ("Security settings",
                              "Protections that some “optimization” guides turn off for a speed they do not give. "
                              "With User Account Control fully off every program runs as administrator, Windows "
                              "Security warns about it, and some apps refuse to start. With the Spectre and Meltdown "
                              "mitigations off, a malicious program can read the memory of other programs. Turn UAC "
                              "back on: set EnableLUA to 1 under "
                              "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System and restart. For "
                              "Spectre and Meltdown delete FeatureSettingsOverride and FeatureSettingsOverrideMask "
                              "under HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management. "
                              "With SmartScreen off, unknown downloaded programs run without a warning, and with the "
                              "“downloaded from the internet” mark off, Windows and Office stop treating downloaded "
                              "files with care. Policies that turn Microsoft Defender off, hide Windows Security in "
                              "Settings or silence its notifications are noted too; on a PC no organization manages, "
                              "Tamper Protection keeps Defender on despite them. "
                              "With the blocklist of vulnerable drivers off, Windows loads drivers known to let "
                              "malware into the kernel; some RGB and fan tools ask to turn it off."),
        "secure_boot": ("Secure Boot and TPM",
                        "Windows 11 and the anti-cheats of some games need UEFI boot, Secure Boot and TPM 2.0: Riot "
                        "Vanguard (Valorant, League of Legends) and the anti-cheats of the latest Battlefield and "
                        "Call of Duty refuse to start without them. All three are turned on in the BIOS: boot mode "
                        "UEFI (if the disk is MBR, convert it with mbr2gpt first), Secure Boot, and fTPM or PTT for "
                        "the TPM. "
                        "Secure Boot's Microsoft certificates of 2011 expired in 2026; Windows replaces them with "
                        "those of 2023 by itself, and a PC that has not finished it gets no new protections of the "
                        "boot process. A failed replacement is listed with its error code."),
        "video_memory": ("Video memory",
                         "Windows reported that the desktop ran out of video memory and had to keep moving graphics "
                         "out of it and back, which makes windows, videos and games stutter. It happens when games, a "
                         "browser with many tabs, video editors and other programs that use the graphics card are "
                         "open together. Close what you do not need while playing, lower the texture quality in games "
                         "and update the graphics driver; a card with more video memory helps for good."),
        "boot_time": ("Startup time",
                      "How long Windows takes to start, as Windows measures it itself, and the drivers, services and "
                      "devices it named as slowing several starts down. A driver that delays every start by seconds "
                      "usually belongs to an anti-cheat, an old utility or a device: update it, or remove the program "
                      "it came with if you no longer use it. What slows the shutdown is listed too. Windows keeps "
                      "these measurements for administrators only, through the Diagnostic Policy Service."),
        "xbox_network": ("Network for games",
                         "Settings that tweaking tools change and that networking in games relies on. Xbox party chat "
                         "and many multiplayer games connect through Teredo, which runs in the IP Helper service; "
                         "without it the Xbox app reports “Teredo is unable to qualify”. Merging services into shared "
                         "processes breaks the Game Bar and Xbox controllers. Turning IPv6 off with the value "
                         "0xFFFFFFFF delays every start by five seconds, and Microsoft does not recommend turning "
                         "IPv6 off at all. Undo these in the tool that changed them, or set them back as Windows has "
                         "them."),
        "drive_link": ("Drive connection",
                       "How the NVMe drives are connected: the PCI Express generation and the number of lanes, "
                       "compared with what each drive supports. A drive on half its lanes or in a slot of an older "
                       "generation works, but reads and writes large files slower: a PCIe 4.0 drive in a PCIe 3.0 "
                       "slot reaches about half its speed. Motherboards often have one slower M.2 slot, or share "
                       "lanes between slots and SATA ports: the board's manual says which. Move the drive to the "
                       "fastest M.2 slot if that matters to you."),
        "volume_health": ("File system",
                          "Whether Windows found errors in the file system of a drive (NTFS or ReFS), or marked it to "
                          "be checked at the next start. File system errors cause files that do not open, folders "
                          "that disappear and programs that crash. Windows scans drives in the background by itself; "
                          "when it asks for a repair, open the drive's Properties → Tools → Check, or run “chkdsk C: "
                          "/f” as administrator and restart. Copy important files first if the drive also reports "
                          "errors of its own."),
        "app_platform": ("Parts of Windows",
                         "Parts of Windows that “debloat” tools remove although Windows needs them: the Microsoft "
                         "Store (installing and updating Store apps, some games), the Windows Security app, the "
                         "package Start, the taskbar and Settings are built from on Windows 11, App Installer (winget "
                         "and .msix installers), the Xbox sign-in of PC Game Pass games, and the WebView2 runtime "
                         "that Widgets, the new Teams and Outlook and many other programs run on. Bring back what is "
                         "missing: the Store with “wsreset -i” as administrator, WebView2 from Microsoft's website, "
                         "the others from the Store or with a repair install of Windows that keeps your files."),
        "wmi_health": ("WMI",
                       "WMI is how programs, the tools of drivers and Windows itself read information about the PC. "
                       "When its repository or a provider is damaged, Task Manager, device tools, antiviruses, game "
                       "launchers and this check show errors or empty data. Windows' own check of the repository runs "
                       "when SimpleTool runs as administrator. To repair it, run “winmgmt /salvagerepository” as "
                       "administrator and restart; if WMI keeps failing, a repair install of Windows that keeps your "
                       "files fixes it."),
        "blocked_tools": ("Blocked programs",
                          "Programs blocked from starting through Image File Execution Options, tools locked by "
                          "policies, and security software blocked in the firewall or by untrusted certificates. "
                          "Tweaking tools block Windows programs this way, often with systray.exe, which starts and "
                          "quits at once; blocking Windows Security or Defender takes protection away and makes their "
                          "services fail. Malware does the same to antiviruses and Task Manager, and a program of the "
                          "sign-in screen that starts something else lets anyone open a command prompt there without "
                          "a password. Delete the “Debugger” value under HKLM\\SOFTWARE\\Microsoft\\Windows "
                          "NT\\CurrentVersion\\Image File Execution Options\\<program>, or undo the change in the "
                          "tool that made it, and scan the PC with an antivirus if you did not make it yourself."),
        "recovery_env": ("Recovery environment",
                         "The Windows Recovery Environment starts when Windows cannot: it repairs the start, rolls "
                         "back to a restore point or an earlier update, and resets the PC. When it is turned off, a "
                         "PC that does not start can only be repaired from a USB stick, and the restore point "
                         "SimpleTool makes before changes cannot be used then. Turn it back on with “reagentc "
                         "/enable” in a command prompt run as administrator; if that fails, the recovery partition is "
                         "missing or too small."),
        "time_sync": ("Clock",
                      "Whether Windows keeps its clock right through the internet time service. A clock minutes off "
                      "breaks secure websites, sign-in to accounts, Windows Update and online games, and logs and "
                      "files show wrong times. Windows synchronises at least once a week; when it reports that it "
                      "could not, press Sync now in Settings → Time & language → Date & time, and check that the "
                      "Windows Time service is not disabled."),
        "defender": ("Microsoft Defender",
                     "Threats Microsoft Defender found and could not remove, the folders, file types and programs it "
                     "was told not to scan, and Tamper Protection, which stops other programs from turning Defender "
                     "off. Microsoft warns against excluding whole drives, user and temporary folders, every file of "
                     "a common type, or the programs that run scripts: malware hides exactly there, and malware with "
                     "administrator rights adds such exclusions itself. Review them in Windows Security → Virus & "
                     "threat protection → Manage settings → Exclusions, remove what you do not recognise, and run a "
                     "full scan if threats remain."),
        "network_exposure": ("Network exposure",
                             "What other devices on the network can reach on this PC. With the firewall off for "
                             "public networks, anyone in a café or hotel network can connect to the PC's services. "
                             "SMB1, the old file sharing protocol WannaCry spread through, is no longer installed "
                             "with Windows: remove it in Windows features unless a very old device needs it. Remote "
                             "Desktop without Network Level Authentication shows the sign-in screen to anyone and "
                             "lets them try passwords. Windows Security shows the firewall of each network."),
        "browser_policies": ("Browser policies",
                             "Browser settings forced through policies: extensions installed so that they cannot be "
                             "removed, the start page, the new tab page, the search engine and the proxy. The browser "
                             "then says “Managed by your organization”. Workplaces do this on purpose; on a home PC "
                             "it is how adware and browser hijackers keep their extension and search page after every "
                             "attempt to change them back. Remove what you do not recognise from HKLM and "
                             "HKCU\\SOFTWARE\\Policies\\<browser> and from Firefox's policies.json (Malwarebytes "
                             "AdwCleaner does this), uninstall the program that put them there and scan the PC with "
                             "an antivirus."),
        "root_certificates": ("Trusted certificates",
                              "Root certificates added to this PC beyond those of Microsoft's root program. A root "
                              "certificate lets its owner issue certificates for any website, so a program that "
                              "installs one can read the PC's encrypted connections. Antiviruses that scan HTTPS, ad "
                              "blockers such as AdGuard, Fiddler and developers' own certificates add one on purpose; "
                              "adware has done the same to inject ads (Superfish). If you do not recognise one, "
                              "remove it in certmgr.msc → Trusted Root Certification Authorities, or uninstall the "
                              "program it came with."),
        "accounts": ("Accounts",
                     "Accounts that weaken protection: the Guest account, which signs in without a password; the "
                     "built-in Administrator, which runs everything with full rights and without UAC prompts; "
                     "accounts in use that are hidden from the sign-in screen; and a password for automatic sign-in "
                     "kept in plain text in the registry, where any program can read it. Turn off the accounts you do "
                     "not use in Settings → Accounts or with “net user <name> /active:no”, and set up automatic "
                     "sign-in with Sysinternals Autologon, which keeps the password encrypted."),
        "remote_tools": ("Remote control programs",
                         "Programs that let someone control this PC over the internet. They are useful when people "
                         "you know help you, but scammers who call “from Microsoft”, a bank or support ask to install "
                         "exactly these, then empty accounts or install malware. Nobody genuine calls first and asks "
                         "for remote access. Uninstall the ones you do not use; an open session is always visible and "
                         "can be closed at any moment."),
        "bitlocker": ("Drive encryption",
                      "BitLocker or device encryption of the Windows drive. Encryption protects files if the PC is "
                      "lost or stolen, but after a firmware update, a new motherboard or a reset of the TPM Windows "
                      "asks for the 48-digit recovery key, and without it nobody can read the files. Windows 11 turns "
                      "device encryption on by itself after a Microsoft account signs in. Find the key at "
                      "aka.ms/myrecoverykey (its ID is shown here) or save it from Settings → Privacy & security → "
                      "Device encryption; an encrypted drive without protection is not protected until a key is set."),
        "system_pauses": ("Pauses of the whole system",
                          "For half a minute SimpleTool keeps a thread at the highest priority that sleeps 10 ms at a "
                          "time and notes how late it wakes up. Nothing outranks it, so when it is held up for 100 ms "
                          "or more the whole system stood still, mouse pointer included: that is the stutter and the "
                          "crackling sound no program is to blame for. The cause is below every program: a driver "
                          "(network, sound, storage, USB), the firmware or failing hardware. LatencyMon names the "
                          "driver; update it and the BIOS, and look at the drive and hardware errors in the other "
                          "findings. The same test adds up the processor time drivers spend on hardware interrupts "
                          "and deferred procedure calls: above about 5% over the watch a driver is misbehaving. "
                          "Hold-ups under 50 ms are normal."),
        "hung_programs": ("Programs that stopped responding",
                          "During the watch SimpleTool looks every second for a window Windows marks as not "
                          "responding (no message handled for five seconds) and, the moment it sees one, reads what "
                          "its window thread is waiting for, as Resource Monitor's “Analyze wait chain” does. The "
                          "reading tells the kind of freeze: busy (a long job or an endless loop: give it time, then "
                          "try another file or a new profile), waiting for another program (look at that one first: a "
                          "printer spooler, an antivirus, a cloud sync client), waiting for a network share or the "
                          "network, blocked inside itself on a lock, a device or a driver, or a deadlock that only "
                          "closing ends. Under 15 seconds it is often a program at work, over that it is stuck. To "
                          "catch a program that freezes, run the check again while it is frozen."),
        "disk_latency": ("Drives during the watch",
                         "Every second of the watch SimpleTool reads each drive's load and the time it takes to "
                         "answer one request. A healthy SSD answers in under 10 ms and a hard disk in under 30 ms; a "
                         "second above 200 ms is a pause everything that needs the drive waits through, and that is "
                         "what a freeze of several seconds usually is. Answering late while moving almost no data "
                         "points at the drive itself: its health, cable, temperature or free space, and the drive "
                         "errors in the other findings. A drive at full load for a large part of the watch means a "
                         "program keeps it busy (updates, an antivirus scan, indexing, a sync client): the finding "
                         "names the program that read and wrote most at those moments, and Resource Monitor shows the "
                         "files. On a hard disk a full load is the usual cause of the freezes."),
        "memory_live": ("Memory during the watch",
                        "The lowest free memory and the highest share of the commit limit during the watch, with the "
                        "seconds in which Windows moved memory out to the page file. When memory runs out programs "
                        "wait while Windows swaps to the drive, then freeze or close with out-of-memory errors; games "
                        "stutter and browser tabs reload. Fewer programs at once, a limit on the hungry ones on the "
                        "Memory limiter page, or more memory; a program that grows all the time in a quiet scene "
                        "leaks memory and needs an update or a restart."),
        "cpu_live": ("Processor during the watch",
                     "What the processor did over the watch: its load (the figure Task Manager shows), the busiest "
                     "single core, and its speed as a share of its rated speed every second. At its limit for a large "
                     "part of the watch, the program that used it most is named: if that is the game, the processor "
                     "is the bottleneck; if something else, stop it and test again. One core at 100% while the whole "
                     "processor looks idle is a program that works in one thread: it is as fast as one core allows. A "
                     "speed well below 100% under load means the processor is held back by heat, a power limit, the "
                     "battery or a power plan; a drop from turbo as it warms up that comes with the stutter is heat. "
                     "Windows lowering its cooling limit below 100% means it is overheating right now: dust, a dead "
                     "fan, dried thermal paste, a laptop on a soft surface."),
        "gpu_live": ("Graphics during the watch",
                     "The load of each graphics adapter and how much of its own video memory was in use, every second "
                     "of the watch. Video memory that is full makes textures spill into ordinary memory and frames "
                     "stutter: lower the texture quality or the resolution, and close browsers and overlays while "
                     "playing. A graphics card at its limit for most of the watch is normal in a game and simply sets "
                     "the frame rate: lower settings or a lower resolution give more FPS. Run the check during the "
                     "game to see what it does to the card; on an idle desktop the figures stay near zero."),
        "cpu_throttle": ("Processor under full load",
                         "A minute of full load on every core, with the processor's speed read every second as a "
                         "share of its rated speed. A processor with good cooling and power holds its speed; some "
                         "drop from turbo to a sustained speed is normal, most of all in laptops and small PCs. A "
                         "drop of a quarter or more within the minute is what stutter after a few minutes of play "
                         "looks like: the cooler is clogged with dust, a fan has stopped, the thermal paste has "
                         "dried, or a laptop lies on a soft surface. Well below the rated speed from the start it is "
                         "held back by a power limit, a weak charger or a power plan: check the power settings and "
                         "the limits in the BIOS. On battery laptops hold the processor back on purpose, so the test "
                         "counts only as a note. Temperatures are shown only where Windows reports them: many "
                         "desktops report a fixed dummy value, and the speed is what counts; HWiNFO shows the real "
                         "sensors. The load is hashing in memory: nothing is written and nothing is left behind. Fans "
                         "spinning up is expected."),
        "disk_speed": ("Drive speed",
                       "How fast the Windows drive reads, past the file cache: MB/s of large reads in a row and the "
                       "time one small read at a random place takes. Run as administrator SimpleTool reads the drive "
                       "itself; otherwise it reads large files of Windows on it. Nothing is written. A hard disk "
                       "reads at 60–200 MB/s and takes about 10 ms for a small read, a SATA SSD does up to about 550 "
                       "MB/s and well under 1 ms, an NVMe SSD from about 1,000 MB/s. Under 60 MB/s is a worn hard "
                       "disk, a USB 2.0 link or a failing drive. An SSD that reads like a hard disk is failing, "
                       "overheating or nearly full, or hangs on a bad cable or port; an NVMe drive far below its "
                       "class sits in a slower slot, overheats or is nearly full. The Windows drive finding says "
                       "whether Windows is on a hard disk at all."),
        "connection": ("Connection",
                       "For about twenty seconds SimpleTool pings the router and two internet addresses (1.1.1.1 and "
                       "8.8.8.8) side by side and reports lost pings, the average and worst delay and the jitter of "
                       "each, then times one name lookup. Bad figures already to the router mean the problem is "
                       "inside the home: the Wi-Fi signal or interference (test once with a cable), the cable, the "
                       "switch or the router itself. A router that answers well while the internet does not means the "
                       "line or the provider, or someone at home uploading or downloading heavily: test again with "
                       "other devices off, then call the provider. Good figures everywhere mean the freezes in an "
                       "online game do not come from the network, at least during this test. Some routers are set not "
                       "to answer pings: judge by the internet rows then. If neither internet address answers, SimpleTool tries to connect "
                       "to them once. The pings carry nothing about the PC."),
        "dead_shares": ("Mapped network drives",
                        "Network drives mapped to a letter (Z:, for example) whose server does not answer on the file "
                        "sharing port. File Explorer, Open and Save windows and Office wait on such a drive before "
                        "they show anything: a freeze of half a minute every time a folder opens, with nothing wrong "
                        "with the PC. Disconnect the drive (right-click it in This PC) or bring the server back: the "
                        "NAS or the other PC may be off, asleep or on another address. A drive that answers is listed "
                        "for information."),
        "resizable_bar": ("Resizable BAR",
                          "With Resizable BAR (AMD calls it Smart Access Memory) the processor sees all of the "
                          "graphics card's memory at once instead of 256 MB pieces. Many games get a few percent "
                          "faster, and Intel Arc cards are much slower without it. It is turned on in the BIOS: "
                          "“Above 4G Decoding” and “Re-Size BAR Support”; Windows has to start in UEFI mode with CSM "
                          "off. An old BIOS or an old firmware of the card may not have it: update them from the "
                          "maker's site."),
        "gpu_scheduling": ("GPU scheduling",
                           "Hardware-accelerated GPU scheduling lets the graphics card arrange its own work instead "
                           "of leaving it to the processor. DLSS Frame Generation on GeForce RTX 40 and 50 does not "
                           "work without it. For other games the difference is small. It is turned on in the "
                           "graphics settings and works after a restart. If a program or a capture tool misbehaves "
                           "with it, it can be left off."),
        "link_speed": ("Network card speed",
                       "A network card and the router agree on the speed themselves. If the speed is set by hand in "
                       "the driver, the card stays at it even when the router and the cable can do more, and with a "
                       "mismatch the connection may be unstable. To return to the automatic choice: Device Manager → "
                       "Network adapters → the card → Advanced → “Speed & Duplex” → “Auto Negotiation”. Leave it if "
                       "you set it yourself because the connection dropped at a higher speed."),
        "missing_components": ("Components of programs",
                               "Programs and games need libraries that do not come with Windows: Visual C++, .NET, "
                               "DirectX, OpenAL, PhysX. Without them a program does not start or closes with an "
                               "error about a missing .dll file. SimpleTool reads from the program files which ones "
                               "they ask for and checks that they are there. The Packages page installs them from "
                               "their makers. Never download single .dll files from websites: they are often "
                               "infected or of a wrong version."),
        "environment": ("Environment variables",
                        "Command lines and many programs find each other through these variables. PATH lists the "
                        "folders where commands are looked for; TEMP is the folder for temporary files; JAVA_HOME "
                        "tells development tools which Java to use. Entries left by removed programs do no harm but "
                        "slow the search a little. If the Windows folders are missing from PATH or the temporary "
                        "folder does not exist, programs fail with errors that do not name the cause. Change only "
                        "the lines you understand, and copy the old value first."),
        "vulnerable_programs": ("Vulnerable programs",
                                "SimpleTool compares the versions of a few widespread programs with a built-in list "
                                "of serious known vulnerabilities. The ones marked as used in attacks are in the "
                                "catalogue of the US agency CISA: criminals already use them, for example with an "
                                "archive that installs a virus when it is unpacked. Update these programs first, on "
                                "the Packages page or on the maker's site. The list is not complete, and it is as "
                                "new as this version of SimpleTool."),
        "ended_programs": ("Programs without support",
                           "The makers no longer fix vulnerabilities in these versions. Nothing breaks at once, but "
                           "a server or a runtime that opens files and connections from the internet becomes more "
                           "dangerous every month. Move to a supported version when you can; back up databases "
                           "first. Keep an old .NET if a program needs it: newer versions do not replace it."),
    },
    "diag_lines": {
        "unknown_read": "Could not read this on this PC.",
        "ram_ok": "{percent}% of {total} in use",
        "ram_high": "{percent}% of {total} in use: programs are short of memory",
        "ram_size_ok": "{total} available to Windows",
        "ram_size_low": "Only {total} available to Windows",
        "pagefile_ok": "On; {percent}% of the memory limit is in use",
        "pagefile_off": "The page file is turned off",
        "commit_high": "{percent}% of the memory limit is in use: programs may crash",
        "cpu_ok": "{percent}% load",
        "cpu_high": "{percent}% load while SimpleTool was checking",
        "power_ok": "“{name}” is in use",
        "power_saver": "“{name}” slows the PC down while it is plugged in",
        "power_efficiency": "The power mode “Best power efficiency” is on while the PC is plugged in",
        "battery_saver": "Battery saver is on",
        "hz_ok": "Displays run at their highest refresh rate",
        "hz_low": "Display {number} runs at {hz} Hz but supports {max_hz} Hz",
        "startup_ok": "Programs that start with Windows: {n}",
        "startup_dead": "Programs that start with Windows: {n}; entries that start nothing because their file is gone: {dead}",
        "startup_many": "Programs that start with Windows: {n}",
        "dvr_ok": "Xbox Game Bar does not record games in the background",
        "dvr_on": "Xbox Game Bar records games in the background all the time",
        "uptime": "Running without a restart since {date}",
        "space_ok": "Enough free space on every drive",
        "space_low": "{drive} has {free} free of {total}",
        "health_ok": "Every drive reports that it is healthy",
        "health_bad": "{name} reports “{health}”",
        "system_ssd": "Windows is on an SSD: {name}",
        "system_hdd": "Windows is on a hard disk: {name}",
        "disk_errors_ok": "No drive errors in the last {days} days",
        "disk_errors": "Drive errors in the last {days} days: {n}",
        "temp_size": "Temporary files take {size}",
        "temp_size_partial": "Temporary files take at least {size}",
        "crashes_ok": "None in the last {days} days",
        "bsod": "Blue screens in the last {days} days: {n}",
        "resets": "Sudden shutdowns in the last {days} days: {n}",
        "app_crashes_ok": "No program crashed in the last {days} days",
        "app_crashes": "Crashes and hangs in the last {days} days: {n}, most of all {name}",
        "tdr_ok": "The graphics driver did not crash in the last {days} days",
        "tdr": "Graphics driver crashes and errors in the last {days} days: {n}",
        "whea_ok": "No hardware errors in the last {days} days",
        "whea_fatal": "Fatal hardware errors in the last {days} days: {n}",
        "whea_corrected": "Hardware errors corrected in the last {days} days: {n}",
        "devices_ok": "Every device works",
        "devices": "Devices with problems: {n}",
        "devices_conflict": "Devices with problems: {n}, a resource conflict among them",
        "battery": "The battery holds {percent}% of its original charge",
        "av_ok": "{name} is on",
        "av_none": "No antivirus is on",
        "av_many": "Several antiviruses are on at once: {names}",
        "av_old": "{name} has out-of-date virus definitions",
        "wu_ok": "Updates last installed on {date}",
        "wu_old": "Updates last installed on {date}",
        "wu_disabled": "The Windows Update service is disabled",
        "wu_policy": "Automatic updates are turned off by a policy",
        "restart_ok": "No restart is pending",
        "restart_pending": "Windows needs a restart to finish installing updates",
        "support_ok": "{windows} gets security updates until {date}",
        "support_ending": "{windows} gets security updates only until {date}",
        "support_ended": "{windows} stopped getting security updates on {date}",
        "support_win10": "Windows 10 has been out of support since {date}: only Extended Security Updates keep it "
                         "patched",
        "proxy_ok": "No proxy server is set",
        "proxy_on": "Internet traffic goes through a proxy: {server}",
        "hosts_ok": "Nothing Windows needs is blocked",
        "hosts_blocks": "Addresses Windows needs are blocked: {n}",
        "hosts_many": "Entries: {n}, which is very many",
        "item_program_size": "{name} — {size}",
        "item_program_percent": "{name} — {percent}%",
        "item_display": "Display {number}: {width}×{height}, {hz} Hz, up to {max_hz} Hz",
        "item_name": "{name}",
        "item_more": "and {n} more",
        "item_fast_startup": "Fast startup is on: Shut down does not restart Windows, only Restart does",
        "item_drive": "{drive} {free} free of {total} ({percent}%)",
        "item_disk": "{name} ({media}, {bus}): {health}",
        "health_healthy": "healthy",
        "health_warning": "warning",
        "health_unhealthy": "failing",
        "item_event_kind": "{kind}: {n}, last on {date}",
        "kind_bad_block": "Bad blocks",
        "kind_controller": "Controller errors",
        "kind_paging": "Paging errors",
        "kind_retry": "Repeated reads and writes",
        "kind_reset": "Drive resets",
        "kind_ntfs": "File system damage",
        "kind_write": "Lost writes",
        "item_bsod": "{date}: stop code {code}",
        "item_reset": "{date}: turned off without shutting down",
        "crash_files": "Crash reports outside the Windows log in the last {days} days: {n}, most of all {name}",
        "item_crash_files_some_hidden": "Windows recorded only some of these crashes: the other programs closed themselves "
                                        "before Windows Error Reporting noticed",
        "crash_files_ok": "No program kept crash reports of its own in the last {days} days",
        "item_crash_files": "{name}: {n} crash reports, last on {date}, in {folder}",
        "item_crash_files_hidden": "These crashes are not in Event Viewer or Reliability Monitor: the program closed itself before Windows "
            "could record them",
        "item_crash_files_tabs": "For browsers the count includes crashes of a single tab, an extension or the graphics process",
        "live_kernel": "Hangs recovered without a blue screen in the last {days} days: {n}",
        "live_kernel_ok": "No live kernel dumps in the last {days} days",
        "live_kernel_old": "Live kernel dumps exist, the last one on {date}; none in the last {days} days",
        "live_kernel_registry": "Windows has recorded live kernel dumps ({components}); run SimpleTool as administrator to see when",
        "item_live_kind": "{kind}: {n}, last on {date}",
        "kind_live_watchdog": "The graphics driver or the graphics card stopped responding (WATCHDOG)",
        "kind_live_ndis": "The network driver stopped responding (NDIS)",
        "kind_live_usb": "The USB controller stopped responding ({component})",
        "kind_live_power": "A hang while going to sleep or waking up ({component})",
        "kind_live_other": "{component}",
        "item_live_watchdog_hint": "Install the graphics driver cleanly; if it goes on, check the temperatures and the power supply and "
            "remove any overclock",
        "item_live_ndis_hint": "Update the network adapter driver from the maker of the PC or the motherboard",
        "item_live_usb_hint": "Update the chipset and USB drivers; try another port or hub for the device that was in use",
        "item_live_power_hint": "Update the chipset and graphics drivers; powercfg /sleepstudy names the device that does not wake up "
            "properly",
        "conflicts": "Programs and drivers with documented problems: {n}",
        "conflicts_ok": "No programs with documented problems were found",
        "item_sw_inpout": "The inpoutx64 driver, installed by lighting and monitoring tools, is active: since the August 2026 "
            "Windows update games such as ARC Raiders and THE FINALS crash with it and Microsoft blocks it; update or "
            "remove the tool that installed it",
        "item_sw_nahimic": "{name} is active: this audio software injects into games and makes some of them crash right after start; "
            "turn its service off or update it",
        "item_sw_nahimic_installed": "{name} is installed but not running: if a game crashes right after start, this is a suspect",
        "item_sw_killer": "{name}: Intel documents high processor load with older versions; install the latest version or remove "
            "it, the network works without it",
        "item_sw_cfos": "{name}: a traffic shaper that motherboard makers ship as a “LAN manager”; it has blocked Windows "
            "upgrades and can slow the connection, remove it if you do not use it",
        "item_sw_overwolf_rtss": "Overwolf next to RivaTuner Statistics Server {version}: Overwolf documents low FPS, mouse lag and "
            "freezes with versions before 7.3.7; update RivaTuner or MSI Afterburner",
        "item_sw_overwolf_capture": "Overwolf together with {name}: Overwolf advises against running it with another capture program, both "
            "take processor and graphics time",
        "item_sw_vmware_vbs": "{name} runs slower while core isolation or Hyper-V is on: it has to go through the Windows Hypervisor "
            "Platform",
        "item_sw_pup": "{name}: antivirus makers classify it as a potentially unwanted program that changes system settings and "
            "bundles other software; remove it",
        "item_sw_scam": "{name}: in 2024 the US FTC fined its makers for fake Windows error warnings that sold repairs; remove it",
        "item_sw_optimizer": "{name}: a “cleaner” or driver updater; such programs disable services, replace drivers and change "
            "settings Windows manages itself; use Windows Update and the makers’ drivers instead",
        "item_sw_ccleaner": "CCleaner: fine as a manual tool, but Smart Cleaning keeps a process running and its installer has been "
            "flagged for bundled software; keep automatic cleaning off",
        "item_sw_armoury_arc": "Armoury Crate with an Intel Arc graphics card: Intel documents crashes of Armoury Crate and conflicts "
            "with Intel Arc Control; keep one of them",
        "item_sw_corsair_link": "Corsair Link and iCUE are both installed: Corsair asks to uninstall Link first, the two fight over the "
            "devices",
        "item_sw_lgs_ghub": "Logitech Gaming Software {version} next to G HUB: Logitech supports both together only from version "
            "8.98; update or remove the old one",
        "item_dumps_saved": "{name}: {n} crash dumps saved in {folder} ({size}); a developer can read them in a debugger",
        "item_minidump": "{date}: a blue screen dump in C:\\Windows\\Minidump (the log has no record of it)",
        "item_last_crash": "Windows recorded its last blue screen on {date} (the log has no record of it)",
        "item_dumps_disabled": "Saving of crash dumps is turned off in Startup and Recovery, so a blue screen leaves nothing to analyse",
        "item_memory_dmp": "MEMORY.DMP from {date} takes {size}",
        "temp_many": "Temporary files take {size} in {files} files",
        "temp_many_partial": "Temporary files take at least {size} in at least {files} files",
        "item_temp_top": "{name}: {size}, {files} files",
        "item_temp_file": "{name}: {size}",
        "item_temp_family": "{n} files like {pattern}: {size}",
        "item_cbs_large": "{name} in Windows\\Logs\\CBS is {size}: a known fault of the servicing log that fills the disk with cab_* "
            "files in Windows\\Temp; stop the Windows Modules Installer service, move the file away and restart",
        "item_cbs_cabs": "{n} cab_* files in Windows\\Temp: the servicing stack keeps failing to compress its log",
        "item_shader_cache": "If games stutter or crash after a driver update, clear the shader cache in {folder}: the driver rebuilds "
            "it, and the first session after that stutters once",
        "item_app_crash": "{name}: crashes {crashes}, hangs {hangs}",
        "item_device": "{name}: {problem}",
        "code_1": "not configured correctly (code 1)",
        "code_3": "the driver is damaged or memory is short (code 3)",
        "code_10": "cannot start (code 10)",
        "code_12": "conflicts with another device over resources (code 12)",
        "code_14": "needs a restart (code 14)",
        "code_18": "its drivers need reinstalling (code 18)",
        "code_19": "its registry settings are damaged (code 19)",
        "code_21": "is being removed (code 21)",
        "code_24": "missing or not working (code 24)",
        "code_28": "no driver installed (code 28)",
        "code_31": "the driver could not be loaded (code 31)",
        "code_32": "the driver is disabled (code 32)",
        "code_37": "the driver failed to start (code 37)",
        "code_39": "the driver is damaged or missing (code 39)",
        "code_41": "the driver loaded but did not find the device (code 41)",
        "code_43": "stopped after it reported problems (code 43)",
        "code_48": "the driver is blocked as incompatible (code 48)",
        "code_52": "the driver is not digitally signed (code 52)",
        "code_other": "error code {code}",
        "item_av": "{name}: {state}",
        "av_on": "on",
        "av_off": "off",
        "av_outdated": "on, definitions out of date",
        "driver_ok": "{name}, driver from {date}",
        "driver_ok_nodate": "{name}",
        "driver_old": "The {name} driver is from {date}",
        "basic_driver": "{name}: the graphics card has no driver",
        "item_adapter": "{name}: driver {version} from {date}",
        "item_adapter_nodate": "{name}: driver {version}",
        "output_ok": "Displays are connected to {name}",
        "output_igpu": "Display {number} is connected to {adapter}, not to {card}",
        "power_capped": "The power plan limits the processor to {percent}% of its speed",
        "ram_reserved": "Windows can use only {total} of the {installed} installed",
        "boot_ok": "No limits and no debugging options",
        "boot_changed": "Changed options: {n}",
        "item_numproc_bios": "Windows uses {n} of {total} logical processors (boot options or a BIOS setting)",
        "item_numproc": "Windows uses {n} of {total} logical processors (boot options)",
        "item_maxmem": "Memory is limited by a boot option: {option}",
        "item_testsigning": "Test mode is on: unsigned drivers can load, and anti-cheats such as Riot Vanguard and "
                            "BattlEye refuse to run",
        "item_integrity": "Driver signature checks are turned off",
        "item_verifier": "Driver Verifier is on",
        "item_tdr_off": "Graphics driver recovery (TDR) is turned off",
        "ssd_trim_off": "TRIM is off for the SSD {name}",
        "low_memory": "Windows ran low on memory {n} times in {days} days",
        "services_ok": "No service keeps failing",
        "services_failing": "Services that keep failing: {n}",
        "item_service": "{name}: failures {n}",
        "memtest_ok": "The memory test of {date} found no errors",
        "memtest_errors": "The memory test of {date} found errors",
        "hvci_on": "Memory integrity is on",
        "item_no_mbec": "This processor lacks MBEC/GMET, so memory integrity costs it more",
        "wu_failed": "Updates that failed to install: {n}",
        "item_update_failed": "{name}: error {code}",
        "network_ok": "No IP address conflicts in the last {days} days",
        "ip_conflict": "Another device on the network uses {address} (last on {date})",
        "item_reset_button": "{date}: turned off by holding the power button",
        "kind_tdr": "Driver restarts (TDR)",
        "kind_nvidia": "NVIDIA driver errors",
        "kind_gpu_hang": "Graphics engine hangs",
        "ssd_worn": "{name} has used {wear}% of its rated life",
        "read_errors": "{name} failed to read data {n} times",
        "item_disk_wear": "{name} ({media}, {bus}): {health}, wear {wear}%",
        "item_debug": "Kernel debugging is on",
        "unknown_admin": "Needs administrator rights.",
        "boost_off": "Turbo boost is turned off in the power plan “{name}”",
        "freq_capped": "The power plan holds the processor at {mhz} MHz",
        "card_disabled": "{name} is disabled in Device Manager",
        "nvidia_slow": "NVIDIA driver {version} loses FPS with this Windows update",
        "link_ok": "{name} uses {width} of {max} PCIe lanes",
        "link_narrow": "{name} uses only {width} of {max} PCIe lanes",
        "gpu_power_saving": "Programs set to the power-saving graphics: {n}",
        "rgb_many": "Several lighting programs run at once: {names}",
        "throttled": "The firmware slowed the processor down for {hours} h in {days} days",
        "microcode_old": "Microcode {revision} is older than the {fixed} fix for degradation",
        "microcode_newer": "Microcode {revision} has the fix; {latest} is newer still",
        "microcode_ok": "Microcode {revision} has the latest fixes",
        "x3d_ok": "AMD's 3D V-Cache driver and the Game Bar are in place",
        "x3d_missing": "Games may run on the cores without the extra cache",
        "item_x3d_driver": "AMD's 3D V-Cache Performance Optimizer is not running",
        "item_game_bar_missing": "The Xbox Game Bar is not installed",
        "item_game_mode_off": "Game Mode is off",
        "single_module": "One memory module: the processor uses one memory channel instead of two",
        "xmp_off": "Memory runs at {speed} MT/s but is rated for {rated} MT/s",
        "mixed_modules": "Memory modules of different kinds are mixed",
        "modules_ok": "Modules: {n}, {total} at {speed} MT/s",
        "modules_ok_nospeed": "Modules: {n}, {total}",
        "item_module": "{slot}: {size} {part}, {speed} MT/s",
        "item_module_nospeed": "{slot}: {size} {part}",
        "pool_ok": "Windows' drivers hold {size}",
        "pool_leak": "Windows' drivers hold {size}: a driver may be leaking memory",
        "item_pool_tag": "When memory last ran low, the largest user was the pool tag “{tag}”",
        "pagefile_small": "The page file is limited to {size}",
        "pagefile_drive": "The page file is set on drive {drive}, which is not there",
        "pagefile_no_room": "The page file cannot grow: drive {drive} is almost full",
        "pagefile_missing": "The page file is not in use: restart the PC; if this stays, Windows could not create it",
        "item_numproc_option": "The boot option {option} limits the processors",
        "item_hpet": "The HPET timer is forced as the system clock (useplatformclock)",
        "item_removable": "All of them come from removable drives or from a drive that is not connected now, which is "
                          "usually harmless",
        "item_reset_sleep": "{date}: turned off while going to sleep",
        "item_reset_shutdown": "{date}: turned off while shutting down or hibernating",
        "item_app_crash_module": "{name}: crashes {crashes}, hangs {hangs}, mostly in {module}",
        "item_hint_overlay": "{module} belongs to the {product} overlay: turn it off for this program",
        "item_hint_gpu": "{module} is part of the graphics driver: reinstall the driver cleanly",
        "item_hint_disk": "Error {code}: Windows could not read the program from the drive",
        "item_hint_illegal": "A program ran an instruction the processor does not know: it needs a newer processor, or "
                             "memory or processor settings are unstable (overclocking, XMP/EXPO, undervolting)",
        "item_hint_unstable": "Many different programs crash inside Windows' own code: memory or processor settings "
                              "may be unstable (overclocking, XMP/EXPO, undervolting)",
        "item_wer_off": "Windows Error Reporting is off, so hangs of the graphics card are not recorded",
        "gpu_exceptions": "Graphics driver exceptions in the last {days} days: {n}",
        "kind_nvidia_exception": "NVIDIA graphics exceptions",
        "kind_whea_fatal": "Fatal errors",
        "kind_whea_unstable": "Corrected processor and memory errors",
        "kind_whea_pcie": "Corrected PCI Express errors",
        "kind_whea_other": "Other corrected errors",
        "whea_unstable": "Corrected processor or memory errors in the last {days} days: {n}",
        "core_ok": "No important service is disabled",
        "core_off": "Disabled services: {n}",
        "item_service_off": "{name}: {effect}",
        "effect_updates": "Windows updates stop",
        "effect_install": "programs and Store apps cannot be installed",
        "effect_sound": "no sound",
        "effect_firewall": "the firewall does not work",
        "effect_logs": "logs and system information stop working",
        "effect_tasks": "scheduled tasks do not run",
        "effect_network": "the network connection breaks",
        "effect_clock": "the clock is not synchronised",
        "effect_xbox": "Xbox, Game Pass and Xbox controllers do not work",
        "effect_search": "search in Start and File Explorer is slow",
        "effect_reports": "crashes are not recorded",
        "effect_compression": "memory compression is off",
        "image_ok": "No damage recorded in the Windows system files",
        "image_repairable": "Windows recorded damage in its system files that can be repaired",
        "image_broken": "Windows recorded damage in its system files that cannot be repaired",
        "runtime_ok": "Up to date",
        "runtime_old": "Older than {min}: new programs may crash at start",
        "runtime_missing": "Not installed for every kind of program",
        "item_runtime": "{kind}: {version}",
        "item_runtime_missing": "{kind}: not installed",
        "media_ok": "The media features are installed",
        "media_missing": "This N edition lacks the Media Feature Pack",
        "security_ok": "UAC and the processor vulnerability protection are on",
        "security_off": "Protections turned off: {n}",
        "item_uac_off": "User Account Control (UAC) is turned off completely",
        "item_mitigations_off": "Protection against Spectre and Meltdown is turned off",
        "secure_ok": "UEFI, Secure Boot and TPM 2.0 are on",
        "secure_off": "Turned off or missing: {n}",
        "item_legacy_boot": "Windows starts in legacy BIOS mode, not UEFI",
        "item_secure_boot_off": "Secure Boot is off",
        "item_tpm_missing": "No TPM 2.0",
        "ethernet_slow": "{name} is connected at {speed} Mb/s",
        "system_slow_bus": "Windows is on a {bus} drive: {name}",
        "unknown_dps": "Windows records this through the Diagnostic Policy Service, which is disabled.",
        "effect_security": "Windows Security cannot see the antivirus and the firewall",
        "effect_diagnostics": "Windows stops measuring the start and diagnosing problems",
        "interrupts_high": "Hardware interrupts take {percent}% of a processor: a driver keeps it busy",
        "item_interrupts": "Interrupts and deferred procedure calls: up to {percent}% of one processor",
        "idle_off": "“{name}” never lets the processor rest",
        "sleep_off": "This PC cannot sleep",
        "item_sleep_aoac_override": "Modern Standby is turned off (PlatformAoAcOverride = 0) and the PC has no other "
                                    "sleep state",
        "item_sleep_standby_policy": "A policy forbids the standby states (S1–S3)",
        "startup_heavy": "Programs that start with Windows: {n}; {names} slow the start the most",
        "item_startup_dead": "{name}: its file is gone; remove the entry on the Startup page",
        "item_startup_heavy": "{name}: {seconds} s of processor time and {size} read at each start",
        "item_disk_nvme": "{name} ({media}, {bus}): {health}, {wear}% of its rated endurance used, {hours} h on, "
                          "{written} written, {unsafe} unsafe shutdowns",
        "item_disk_hdd": "{name} ({media}, {bus}): {health}, {hours} h on",
        "nvme_critical": "{name} reports a critical warning: it is failing",
        "nvme_spare": "{name} has only {spare}% of its spare blocks left",
        "nvme_media_errors": "{name} could not read or write data {n} times",
        "nvme_hot": "{name} is overheating: {temperature} °C",
        "hdd_sectors": "{name} has bad sectors: {reallocated} reallocated, {pending} pending, {uncorrectable} "
                       "unreadable",
        "kind_repair": "The volume needs a repair",
        "item_bsod_cause": "{date}: stop code {code}, usually {cause}",
        "stop_driver": "a driver",
        "stop_memory": "the memory or a driver",
        "stop_graphics": "the graphics driver or card",
        "stop_hardware": "the hardware: overclocking, heat or the power supply",
        "stop_disk": "the drive, its cable or its driver",
        "stop_system": "damaged system files or the drive",
        "stop_sleep": "a driver while the PC went to sleep or woke up",
        "stop_usb": "a USB device or its driver",
        "security_changed": "Security settings changed: {n}",
        "item_smartscreen_off": "SmartScreen is turned off: downloaded programs run without a check",
        "item_zone_off": "Downloaded files are not marked as coming from the internet",
        "item_defender_policy": "Microsoft Defender's protection is turned off by a policy ({names})",
        "item_defender_policy_ignored": "A policy tries to turn Microsoft Defender off ({names}); Tamper Protection "
                                        "keeps it on",
        "item_defender_policy_pending": "A policy turns Microsoft Defender off ({names}) and Tamper Protection is "
                                        "off: it may stop after a restart",
        "item_hidden_windowsdefender": "Windows Security is hidden in Settings",
        "item_hidden_windowsupdate": "Windows Update is hidden in Settings",
        "item_defender_quiet": "Windows Security notifications are turned off",
        "item_managed": "An organization manages this PC: these may be its policies",
        "wu_server": "Updates are taken from {server} instead of from Microsoft",
        "wu_blocked": "Policies block Windows Update: {names}",
        "wu_paused": "Updates are paused until {date}",
        "vram_short": "The desktop ran out of video memory {n} times in the last {days} days, last on {date} ({name})",
        "boot_time_ok": "Windows starts in about {seconds} s; nothing slows it down again and again",
        "shutdown_slowed": "Windows starts in about {seconds} s; the shutdown is delayed by {names}",
        "boot_slowed": "Windows starts in about {seconds} s; slowed down by {names}",
        "item_slow_driver": "Driver {name}: +{seconds} s, in {n} starts",
        "item_slow_service": "Service {name}: +{seconds} s, in {n} starts",
        "item_slow_device": "Device {name}: +{seconds} s, in {n} starts",
        "item_slow_shutdown_app": "Program {name} delays the shutdown: +{seconds} s, {n} times",
        "item_slow_shutdown_device": "Device {name} delays the shutdown: +{seconds} s, {n} times",
        "item_slow_shutdown_service": "Service {name} delays the shutdown: +{seconds} s, {n} times",
        "xbox_ok": "IPv6 and Teredo are as Windows sets them",
        "xbox_changed": "Network settings changed: {n}",
        "item_ipv6_delay": "IPv6 is turned off with 0xFFFFFFFF: every start waits 5 seconds longer",
        "item_teredo_off": "Teredo is turned off: Xbox party chat and some multiplayer games do not connect",
        "item_ip_helper_off": "The IP Helper service (iphlpsvc) is disabled: Teredo cannot run",
        "item_svchost_merged": "Services are merged into shared processes: the Game Bar and Xbox controllers may not "
                               "work",
        "item_ipv6_off": "IPv6 is turned off: some programs and Windows features need it",
        "drive_link_ok": "NVMe drives are connected at their full speed",
        "drive_link_slow": "{name} runs at PCIe {speed}.0 x{width}; it supports PCIe {max_speed}.0 x{max_width}",
        "item_link_narrow": "{name}: x{width} of x{max_width} lanes (PCIe {speed}.0)",
        "item_link_slower": "{name}: PCIe {speed}.0 instead of {max_speed}.0 (x{width})",
        "item_link_full": "{name}: PCIe {speed}.0 x{width}",
        "item_link_lanes": "{name}: x{width} of x{max_width} lanes",
        "drive_link_lanes_ok": "NVMe drives have all their lanes; only administrators can judge the PCIe generation",
        "drive_link_narrow": "{name} runs on x{width} of its x{max_width} PCIe lanes",
        "volumes_ok": "Drives without file system errors: {n}",
        "volumes_damaged": "File system errors: {n}",
        "item_volume_scan": "{drive} should be scanned for errors",
        "item_volume_fix": "{drive} has errors Windows can fix while it runs",
        "item_volume_repair": "{drive} needs a full repair (chkdsk /f)",
        "item_volume_dirty": "{drive} will be checked at the next start",
        "platform_ok_no_store": "Windows Security and WebView2 are in place",
        "platform_ok": "The Store, Windows Security and WebView2 are in place",
        "platform_missing": "Parts of Windows removed: {n}",
        "item_no_store": "The Microsoft Store is removed",
        "item_no_security_app": "The Windows Security app is removed",
        "item_no_shell": "The Windows Feature Experience Pack (Start, taskbar, Settings) is removed",
        "item_no_app_installer": "App Installer (winget) is removed",
        "item_no_xbox_identity": "Xbox Identity Provider is removed: Game Pass games cannot sign in",
        "item_no_webview2": "The WebView2 runtime is missing",
        "item_removed_for_all": "removed for every account: Windows will not bring it back by itself",
        "wmi_ok": "WMI answers",
        "wmi_error": "WMI does not answer (error {code})",
        "wmi_damaged": "The WMI repository is damaged (error {code})",
        "blocked_ok": "No program is blocked from starting",
        "blocked_protection": "Blocked or locked: {n}, protection among them",
        "blocked_locked": "Windows tools blocked or locked: {n}",
        "blocked_windows": "Windows programs blocked from starting: {n}",
        "item_blocked_sign_in": "{name} on the sign-in screen starts {debugger} instead",
        "item_blocked_hijack": "{name} starts {debugger} from a user folder instead",
        "item_blocked_protection": "{name} is blocked: {debugger} starts instead",
        "item_blocked_windows": "{name} is blocked: {debugger} starts instead",
        "item_blocked_service": "so the service “{name}” cannot start",
        "item_lock_taskmgr": "Task Manager is locked by a policy",
        "item_lock_regedit": "Registry Editor is locked by a policy",
        "item_lock_cmd": "The command prompt is locked by a policy",
        "item_lock_run": "The Run dialog (Win+R) is removed by a policy",
        "item_lock_control_panel": "Control Panel and Settings are locked by a policy",
        "item_lock_folder_options": "Folder Options are locked by a policy",
        "item_lock_disallow_run": "A policy forbids programs by name",
        "item_lock_restrict_run": "A policy lets only listed programs run",
        "item_lock_names": "Forbidden: {names}",
        "item_firewall_block": "The firewall blocks {name}: it cannot update or report",
        "item_untrusted_vendor": "Certificates of {name} are marked as untrusted: its programs cannot start",
        "item_battery_cycles": "Charge cycles: {n}",
        "recovery_ok": "The recovery environment is on",
        "recovery_off": "The recovery environment is turned off",
        "time_ok": "The clock last synchronised on {date}",
        "time_quiet": "No synchronisation problems in the last {days} days",
        "time_stuck": "Windows could not set the clock from the internet ({date})",
        "defender_ok": "No threats left and no risky exclusions",
        "defender_threats": "Microsoft Defender found threats it did not remove",
        "defender_weakened": "Microsoft Defender is weakened: {n}",
        "defender_notes": "Worth knowing about Microsoft Defender: {n}",
        "item_threat": "Threat not removed: {name}",
        "item_threat_hosts": "Defender keeps reporting the edited hosts file ({name})",
        "item_exclusion_broad": "Excluded from scanning: {name}",
        "item_exclusions": "Exclusions in all: {n}",
        "item_exclusions_unknown": "Only administrators can read the exclusions",
        "item_tamper_off": "Tamper Protection is off: other programs can turn Defender off",
        "firewall_ok": "The firewall is on; whether the old file sharing (SMB 1.0) is on could not be read",
        "exposure_ok": "The firewall is on; nothing old or open is exposed",
        "exposure_open": "Open to the network: {n}",
        "item_firewall_off_private": "The firewall is off for private networks",
        "item_firewall_off_public": "The firewall is off for public networks",
        "item_firewall_off_domain": "The firewall is off for the domain network",
        "item_smb1": "SMB1, the old file sharing protocol, is installed",
        "item_rdp_on": "Remote Desktop accepts connections",
        "item_rdp_nla_off": "Remote Desktop accepts connections without Network Level Authentication",
        "item_rdp_wrapper": "The Remote Desktop service runs another library than Windows' own (RDP Wrapper)",
        "browser_ok": "No browser settings are forced by policies",
        "browser_forced": "Browser settings forced by policies: {n}",
        "item_policy_extensions": "{browser}: extensions installed by force: {value}",
        "item_policy_homepage": "{browser}: start page {value}",
        "item_policy_newtab": "{browser}: new tab page {value}",
        "item_policy_search": "{browser}: search engine {value}",
        "item_policy_startup": "{browser}: pages opened at start: {value}",
        "item_policy_proxy": "{browser}: proxy {value}",
        "roots_ok": "Only root certificates of Microsoft's program",
        "roots_added": "Root certificates added: {n}",
        "item_root": "{name}",
        "item_root_user": "{name} (for this account)",
        "accounts_ok": "No risky accounts and no stored sign-in password",
        "accounts_risky": "Account settings that weaken protection: {n}",
        "item_guest_on": "The Guest account ({name}) is on",
        "item_builtin_admin_on": "The built-in Administrator ({name}) is on",
        "item_account_hidden": "{name} is in use but hidden from the sign-in screen",
        "item_autologon_password": "The password for automatic sign-in is kept in plain text",
        "remote_installed": "Remote control programs installed: {names}",
        "bitlocker_off": "The Windows drive is not encrypted",
        "bitlocker_suspended": "The Windows drive is encrypted but not protected yet",
        "bitlocker_no_key": "The Windows drive is encrypted without a recovery password",
        "bitlocker_key": "The Windows drive is encrypted; recovery key ID {id}…",
        "secure_ca": "Secure Boot certificates of 2023 are not in place yet",
        "item_ca2023_pending": "Windows has not finished replacing the certificates of 2011",
        "item_ca2023_failed": "Replacing the certificates failed (error {code})",
        "item_blocklist_off": "The blocklist of vulnerable drivers is turned off",
        "pauses_stall": "The whole system stood still {n} times, the longest for {seconds} s",
        "pauses_hitch": "Short pauses of the whole system: {n}, the longest {ms} ms",
        "interrupts_watch": "Interrupts took {avg}% of the processor over the watch, {peak}% at the peak",
        "pauses_ok": "No pause of the whole system in {seconds} s (the longest hold-up {ms} ms)",
        "item_pause": "{time}: {ms} ms; busiest program {name}",
        "item_interrupts_watch": "Interrupts and deferred procedure calls: {avg}% of the processor on average, "
                                 "{peak}% at the peak",
        "cpu_watch_cooling": "Windows slowed the processor down to cool it for {seconds} of {total} s (down to "
                             "{limit}% of its speed)",
        "cpu_watch_slow": "Under load the processor ran at {percent}% of its rated speed (lowest {low}%)",
        "cpu_watch_full": "The processor was at its limit for {seconds} of {total} s",
        "cpu_watch_one_core": "One core was at 100% for {seconds} of {total} s while the processor as a whole was at "
                              "{percent}%",
        "cpu_watch_ok": "The processor had room to spare: {percent}% on average over {total} s, {peak}% at the peak",
        "item_mostly": "Mostly {name}",
        "item_speed_range": "Speed {low}–{high}% of rated",
        "item_turbo_drop": "Under load the speed fell from {high}% to {low}% of rated: some drop from turbo is "
                           "normal, a drop that comes with the stutter is heat",
        "memory_watch_out": "Memory ran out: {free} free at the lowest, {commit}% of the limit committed",
        "memory_watch_tight": "Memory got tight: {free} free at the lowest, {commit}% of the limit committed",
        "memory_watch_ok": "Memory never ran short: {free} free at the lowest, {commit}% of the limit committed",
        "item_paging": "Windows moved memory out to the page file during {seconds} s",
        "disk_watch_late": "{name} answered late: up to {ms} ms, {seconds} s above {limit} ms",
        "disk_watch_full": "{name} was at full load for {seconds} of {total} s",
        "disk_watch_ok": "No drive answered late or stayed at full load (slowest answer {ms} ms)",
        "item_disk_who": "Program reading and writing most at those moments: {name}",
        "item_disk_idle_slow": "In {seconds} of those seconds it moved under {mbs} MB/s: slow with almost no work "
                               "means the drive itself",
        "item_first_at": "First at {time}",
        "vram_full": "Video memory of {name} was full: {used} of {total}",
        "gpu_watch_limit": "{name} was at its limit for {seconds} of {total} s",
        "gpu_watch_ok": "{name}: {percent}% at the peak, video memory up to {used} of {total}",
        "item_gpu": "{name}: {percent}% at the peak, video memory up to {used} of {total}",
        "hung_programs": "Programs that stopped responding: {n}; {name} for about {seconds} s",
        "hung_ok": "No program stopped responding in {seconds} s",
        "item_hung": "{name} stopped responding at {time} for about {seconds} s: “{title}”",
        "item_chain_deadlock": "Deadlock: its threads wait for each other and will never continue. Only closing it "
                               "helps; report it to its maker",
        "item_chain_other_program": "It waits for another program: {name} (PID {pid}). Look at that one first: if it "
                                    "is stuck, this one stays stuck with it",
        "item_chain_share": "It waits for a network share: a mapped drive or a file on another computer that does not "
                            "answer",
        "item_chain_network": "It waits for an answer from the network",
        "item_chain_busy": "Its window thread is not waiting: it is busy itself, calculating or inside a system or "
                           "driver call",
        "item_chain_own_thread": "It waits for another thread of the same program, and that thread is still working",
        "item_chain_blocked": "It is blocked on {objects} inside the same program and nothing moves: an internal "
                              "lock, a device or a driver that does not answer",
        "item_chain_unknown": "It is blocked, and Windows does not say on what",
        "item_chain_unreadable": "What it waits for could not be read (run SimpleTool as administrator)",
        "item_hung_system": "The system at that moment: processor {cpu}%, {free} of memory free",
        "item_hung_disk": "Busiest drive at that moment: {name} at {busy}%, {ms} ms per request",
        "throttle_cooling": "Windows slowed the processor down to cool it for {seconds} s of the test: it overheats",
        "throttle_light": "The test could not load the processor fully ({percent}% on average): something else was "
                          "using it",
        "throttle_held_back": "Under full load the processor ran at {end}% of its rated speed ({start}% at the start, "
                              "lowest {low}%)",
        "throttle_fades": "The processor fades as it warms up: {start}% of rated at the start, {end}% after a minute, "
                          "a drop of {drop}%",
        "throttle_settles": "Some drop from turbo to a sustained speed: {start}% of rated at the start, {end}% after "
                            "a minute",
        "throttle_ok": "The processor holds its speed under load: {start}% of rated at the start, {end}% at the end",
        "item_stress_load": "Load during the test: {percent}% on average, {threads} threads",
        "item_stress_temperature": "Thermal zone: {start} °C at the start, {end} °C at the end",
        "item_stress_no_temperature": "This PC reports no temperature to Windows, or a fixed dummy value: the speed "
                                      "is what counts. HWiNFO shows the real sensors",
        "item_on_battery": "On battery: laptops hold the processor back on purpose. Plug the charger in for a fair "
                           "result",
        "speed_very_slow": "{name} reads at {seq} MB/s: very slow",
        "ssd_slow": "{name} is an SSD but reads like a hard disk: {seq} MB/s, {ms} ms per small read",
        "nvme_below_class": "{name} reads at {seq} MB/s: below what an NVMe drive does",
        "speed_ok_large": "{name}: {seq} MB/s ({cls})",
        "speed_ok": "{name}: {seq} MB/s, {ms} ms per small read ({cls})",
        "class_nvme": "NVMe SSD speed",
        "class_sata": "SATA SSD speed",
        "class_hdd": "hard disk speed",
        "class_slow": "very slow",
        "item_speed_read": "Read {mb} MB in a row from the drive itself, past the cache",
        "item_speed_read_files": "Read {mb} MB of Windows' own files in a row, past the cache",
        "item_speed_random": "Small reads at random places: {ms} ms on average, {p95} ms for the slowest 5%",
        "connection_offline": "Not connected to a network: nothing to test",
        "router_unstable": "The link to the router is unstable: {loss}% of pings lost, worst {worst} ms, jitter "
                           "{jitter} ms",
        "internet_silent": "The internet addresses do not answer pings: this network probably blocks them. "
                           "Connections do get through",
        "internet_unstable": "The connection to the internet is unstable: {loss}% lost, jitter {jitter} ms, worst "
                             "{worst} ms",
        "item_tunnel": "The connection goes through a VPN, so these times include its server. Turn it off and test "
                       "again to see the line itself",
        "line_unstable": "The internet line is unstable while the router answers well: {loss}% lost, jitter {jitter} "
                         "ms, worst {worst} ms",
        "internet_down": "The internet does not answer: neither pings nor connections get through",
        "dns_failed": "Name lookup (DNS) failed: web pages and game logins hang at “connecting”",
        "wifi_weak": "The Wi-Fi signal is weak: {percent}%",
        "router_silent": "The router does not answer pings (some are set that way); the internet answers in {avg} ms",
        "connection_ok": "The connection is stable: {avg} ms to the internet, worst {worst} ms, {loss}% lost",
        "item_ping": "{name}: {loss}% lost, {avg} ms on average, worst {worst} ms, jitter {jitter} ms",
        "ping_router": "Router {address}",
        "item_wifi_signal": "Wi-Fi signal: {percent}%",
        "item_dns_slow": "Name lookup took {ms} ms: a slow first connection to every site. Try the DNS servers "
                         "1.1.1.1 and 8.8.8.8",
        "item_dns_ok": "Name lookup: {ms} ms",
        "item_home_wifi": "The problem is inside the home: the Wi-Fi signal or interference. Test once with a cable",
        "item_home_cable": "The problem is inside the home: the cable, the switch or the router itself",
        "item_line": "The line or the provider, or someone at home is uploading or downloading heavily. Test again "
                     "with other devices off, then call the provider",
        "shares_dead": "Mapped network drives that do not answer: {n} of {total}",
        "shares_ok": "Every mapped network drive answers ({n})",
        "item_share_dead": "{drive} → {remote}: the server does not answer",
        "item_share_ok": "{drive} → {remote}",
        "bar_on": "On: the processor sees all of the memory of {name}",
        "bar_off": "Off: the processor sees the memory of {name} in 256 MB pieces",
        "item_memory_window": "{name}: {size} visible to the processor",
        "scheduling_on": "On for {name}",
        "scheduling_off": "Off for {name}",
        "scheduling_needed": "Off for {name}: DLSS Frame Generation does not work without it",
        "link_forced": "{name}: the speed is set by hand to {set}",
        "item_link_speed": "{name}: set to {set}, the card can do {fastest}",
        "components_ok": "Nothing is missing; program files read: {files}",
        "components_partial": "Nothing is missing in the {files} program files read in time; the Packages page reads all of them",
        "components_missing": "Components that programs need and this PC lacks: {n}",
        "item_component": "{name} is needed by {program}",
        "item_component_more": "{name} is needed by {program} and {n} more",
        "environment_ok": "In order; folders in PATH: {n}",
        "environment_broken": "Variables that Windows and programs need are broken",
        "environment_wrong": "Some variables point to the wrong place",
        "environment_stale": "Entries that can be tidied up: {n}",
        "item_path_system": "PATH does not have the System32 folder: Windows commands are not found",
        "item_pathext": "PATHEXT does not have .EXE: programs do not start by their name",
        "item_temp_missing": "{name} points to a folder that does not exist: {path}",
        "item_path_long": "PATH is {n} characters long, and the command line takes no more than {limit}",
        "item_java_missing": "JAVA_HOME points to a folder without Java: {path}",
        "item_java_differs": "The java command starts version {path}, but JAVA_HOME points to {home}",
        "item_path_missing": "PATH: the folder does not exist: {path}",
        "item_path_file": "PATH: this is a file, not a folder: {path}",
        "item_path_again": "Repeated folders in PATH: {n}",
        "vulnerable_ok": "None of the versions in the list was found",
        "vulnerable_attacked": "Attackers already use holes in the installed versions: {name} and others, {n} in all",
        "vulnerable_attacked_one": "Attackers already use a hole in the installed version of {name}",
        "vulnerable_found": "Installed versions with known vulnerabilities: {n}",
        "item_vulnerable_attacked": "{name} {version}: used in attacks, fixed in {fixed} ({cve})",
        "item_vulnerable": "{name} {version}: fixed in {fixed} ({cve})",
        "ended_found": "Versions that no longer get fixes: {n}",
        "item_ended": "{name}: support ended {date}",
        "item_ended_used": "{name}: support ended {date}; used by {program}",
    },
    "space": {
        "windows": ("Windows",
                    "The files of Windows itself, without the places named separately. Do not delete anything here "
                    "by hand."),
        "recycle_bin": ("Recycle Bin",
                        "Deleted files keep taking space until the Recycle Bin is emptied. The size covers the bins "
                        "of all accounts on this drive."),
        "windows_old": ("Previous Windows",
                        "Files of the previous Windows and of its installation. Windows removes them itself about "
                        "ten days after an upgrade. Once they are gone, you cannot go back to the previous version."),
        "update_files": ("Windows Update files",
                         "Downloaded updates. Windows removes them itself some time after they are installed."),
        "delivery": ("Delivery Optimization",
                     "Updates kept to be shared with other PCs. Windows downloads them again if it needs them."),
        "temp": ("Temporary files",
                 "Programs leave files here and often do not remove them. Close your programs, then clear the "
                 "temporary files in Storage settings; files in use stay."),
        "dumps": ("Crash dumps",
                  "Copies of memory written when Windows, a driver or a program failed. They are needed only to find "
                  "the cause: if nobody is looking for it, the .dmp files can be deleted."),
        "hibernation": ("Hibernation file",
                        "Memory is saved here for hibernation and Fast Startup. The command, run in Terminal as "
                        "administrator, removes the file and turns both off. “powercfg /hibernate /type reduced” "
                        "keeps Fast Startup and makes the file smaller."),
        "page_file": ("Page file",
                      "Memory that does not fit into RAM. Leave its size to Windows: without it programs crash when "
                      "memory runs out."),
        "restore_points": ("Restore points",
                           "Copies that System Restore uses. In System Protection → Configure you can set how much "
                           "space they may take or delete them all."),
        "installer": ("Installers of installed programs",
                      "Windows needs these files to update, repair and remove programs. Deleting them by hand breaks "
                      "that."),
        "drivers": ("Driver store",
                    "All driver versions Windows keeps. Do not delete the files by hand: Disk Cleanup, run as "
                    "administrator, removes the old ones (“Device driver packages”)."),
        "shaders": ("Shader cache",
                    "Prepared graphics code of games. If it is cleared, games build it again and may stutter at "
                    "first. Disk Cleanup removes the DirectX part."),
        "graphics_installers": ("Graphics driver installers",
                                "Unpacked installers of graphics drivers. The installed driver does not need them, "
                                "and the folders can be deleted."),
        "browsers": ("Browser cache",
                     "Parts of websites kept so that pages open faster. Clear it in the browser itself: "
                     "Ctrl+Shift+Delete → “Cached images and files”. What sites keep for work offline goes only "
                     "together with site data, and that also signs you out."),
        "messengers": ("Messenger and music cache",
                       "Pictures, videos and tracks already seen or heard. Clear it in the program: in Telegram it "
                       "is Settings → Advanced → Manage local storage, in Spotify Settings → Storage. Tracks "
                       "downloaded for offline listening may have to be downloaded again."),
        "phone_backups": ("iPhone and iPad backups",
                          "Full copies of a phone made by iTunes or Apple Devices. Delete the ones you do not need "
                          "in that program: a backup deleted from the folder by hand may damage the others."),
        "recordings": ("Game recordings",
                       "Videos recorded by NVIDIA, AMD or Xbox Game Bar. Look through them and delete the ones you "
                       "do not need."),
        "downloads": ("Downloads",
                      "Everything the browser has saved. Installers of programs that are already installed are "
                      "usually not needed."),
        "docker": ("Docker images and containers",
                   "The command removes stopped containers, unused networks and images nothing uses. The disk file "
                   "may not shrink at once; “Clean / Purge data” in Docker Desktop → Troubleshoot removes "
                   "everything."),
        "wsl": ("Linux in Windows (WSL)",
                "The drives of the installed Linux distributions. The file grows but does not shrink by itself. "
                "Removing a distribution deletes all of its files."),
        "ai_models": ("AI models",
                      "Models downloaded by Ollama, LM Studio, Hugging Face and similar programs. Delete the ones "
                      "you do not use in the program itself; “ollama list” and “ollama rm” do it for Ollama."),
        "android": ("Android tools and emulators",
                    "Virtual phones and system images. Remove the ones you do not need in Android Studio: Device "
                    "Manager and SDK Manager."),
        "npm": ("npm cache", "Packages already downloaded. npm downloads them again when needed."),
        "yarn": ("Yarn cache", "Packages already downloaded. Yarn downloads them again when needed."),
        "pnpm": ("pnpm store",
                 "The command removes packages no project uses. Do not delete the folder by hand: projects link to "
                 "its files."),
        "pip": ("pip cache", "Python packages already downloaded. pip downloads them again when needed."),
        "uv": ("uv cache",
               "The command removes entries that are no longer used. The rest speeds up new Python environments."),
        "conda": ("conda cache", "The command removes archives and packages no environment uses."),
        "nuget": ("NuGet packages", ".NET packages of all projects. They are downloaded again at the next build."),
        "gradle": ("Gradle cache",
                   "Libraries and Gradle versions of Java and Android projects. They are downloaded again at the "
                   "next build. Close the development tools before deleting them."),
        "maven": ("Maven repository",
                  "Libraries of Java projects. They are downloaded again, except the ones you built and installed "
                  "into it yourself."),
        "cargo": ("Cargo cache", "Libraries of Rust projects. They are downloaded again at the next build."),
        "go": ("Go cache",
               "Modules and build results of Go projects. They are downloaded and built again when needed."),
        "test_browsers": ("Browsers for tests",
                          "Browsers that Playwright and Puppeteer download for automated tests. Every version stays "
                          "after an update; the ones needed are downloaded again."),
        "jetbrains": ("JetBrains data",
                      "Indexes, caches and plugins of IntelliJ IDEA, PyCharm and others. Folders of old versions "
                      "remain after updates: Help → Delete Leftover IDE Directories in the program removes them."),
        "node_modules": ("node_modules in projects",
                         "Libraries of JavaScript projects; such folders on this drive: {n}. In projects you no "
                         "longer work on they can be deleted: “npm install” brings them back."),
        "venv": ("Python environments",
                 "Virtual environments of Python projects; on this drive: {n}. An environment can be created again "
                 "if the project has a list of its packages."),
    },
    "reasons": {
        "access_denied": ("Not enough rights to read some settings.",
                          "Restart SimpleTool as administrator."),
        "scm_unavailable": ("Could not connect to the Windows service manager.",
                            "Restart the PC. If it happens again, check that your antivirus or a group policy does "
                            "not block access to services."),
        "tasks_unavailable": ("Could not read the list of scheduled tasks.",
                              "Open services.msc and check that Task Scheduler is running, and make sure PowerShell "
                              "is not blocked by a policy or antivirus. Then press Scan again."),
        "error": ("An unexpected error occurred while reading.",
                  "Press Scan again. If it repeats, restart the PC and run SimpleTool as administrator."),
    },
}
