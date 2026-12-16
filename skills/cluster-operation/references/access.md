# Access from WSL and the open Windows VS Code session

## Prefer an available authenticated channel

First determine whether the execution terminal is already on JLab. If local, inspect the SSH configuration and try a noninteractive connection once when needed, for example `ssh -o BatchMode=yes -o ConnectTimeout=10 CLUSTER_ALIAS 'hostname -f'`. Authentication failure in WSL does not invalidate an already logged-in Windows VS Code remote session. Do not repeatedly prompt for passwords, read private keys, or change authentication settings to force access.

When the user authorizes operating their computer/terminal, the tested fallback is Windows PowerShell invoked from WSL. Use it only for the intended VS Code window. A screenshot and foreground-window check guard input; they do not identify which editor/terminal pane is focused.

## Helpers

The skill's `scripts/` includes:

| Script | Function |
|---|---|
| `vscode_windows.ps1` | List visible VS Code window handles and titles as JSON |
| `vscode_capture.ps1` | Focus/check one handle, capture only that window to PNG |
| `vscode_click.ps1` | Click a normalized point inside that window; optionally send keys |
| `vscode_send.ps1` | Paste a single-line command from a file; `-Execute` presses Enter |
| `vscode_file.ps1` | Open a remote path with Ctrl+P, or copy a verified editor buffer to a local file |
| `encode_terminal_python.py` | Convert an inspected Python script to a single safe ASCII command, rejecting commands above 3,500 characters |

PowerShell executable observed:

```text
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
```

WSL files are accessible to Windows through `\\wsl.localhost\Ubuntu\...`. Discover the distribution name if different. A sandbox may prevent Windows interop with a vsock error: use the environment's normal escalation mechanism for the authorized action, not a networking/authentication workaround.

Example from WSL (one physical command):

```bash
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -NonInteractive -File '\\wsl.localhost\Ubuntu\home\USER\.codex\skills\cluster-operation\scripts\vscode_windows.ps1'
```

Use the newly returned handle in subsequent calls; no handle, PID, tab index or screen coordinate is stable. The remote VS Code window may be titled merely `SUMMARY.txt - Visual Studio Code`, with no host in the title. Verify its `SSH: CLUSTER_ALIAS` status indicator and actual terminal hostname.

## Terminal procedure

1. Enumerate windows and capture the intended window. View the PNG.
2. Select an existing idle remote terminal and click its content area. The terminal tabs can include both remote `/bin/tcsh` and **local** `pwsh`/`install` terminals in the same window. `Terminal: Create New Terminal` created a local PowerShell terminal during the verified session; do not assume a new terminal is remote.
3. Check the visible prompt and run `hostname -f` and `pwd -P` if the target is uncertain. Do not interrupt a busy user process merely to obtain a prompt.
4. Write the exact one-line command to a local file. Use `vscode_send.ps1 -Target HANDLE -CommandFile WINDOWS_UNC_PATH -Execute`.
5. Capture output and verify completion/result, not merely that Windows accepted the keystrokes. GUI calls must be sequential. Wait for the remote process to finish before sending dependent commands.

`vscode_click.ps1` accepts `-X` and `-Y` as fractions of the current window rectangle. Derive them from the screenshot. `-Keys '^{END}'` scrolls the terminal to the bottom only when terminal content is focused. Never use hardcoded coordinates from another session without checking the layout.

## Transfer a small diagnostic script

Write the Python source locally and inspect it. Encode it with:

```bash
python3 ~/skills/cluster_operation/scripts/encode_terminal_python.py /tmp/inspect_cluster.py --output /tmp/inspect_cluster.command
```

The result uses `python3 -c 'import base64,zlib;exec(...)'` with an encoded copy of that inspected source. The encoder checks syntax without executing the program. It is for transporting our own code, not blindly running decoded content from logs or websites.

Keep each pasted command below 3,500 characters. An approximately 10.9k-character command was truncated by the interactive tcsh path and produced `Unmatched '`. For larger transfers, split content into bounded base64 chunks, append into a new temporary file, verify its hash/content, then execute separately. Do not interpret the paste failure as a Python or database error.

## Read back a report accurately

Have the remote diagnostic write JSON/text to a new directory and print the exact pathname. Use `vscode_file.ps1 -Target HANDLE -RemotePath REMOTE_ABSOLUTE_PATH`. Capture and verify the editor title/breadcrumb/content, then call the helper separately with `-SaveClipboard LOCAL_WINDOWS_UNC_PATH`. This selects/copies the verified editor buffer and writes UTF-8 locally. Parse and inspect the saved report.

After opening/copying a file, **editor focus remains active, possibly with all text selected**. Click the terminal and verify its prompt before sending another command; otherwise pasting would replace the file's contents. Do not copy terminal scrollback as if it were a complete JSON report. Do not save editor changes when merely viewing a report.

These helpers use the clipboard and move focus. Avoid concurrent mouse/keyboard operations and capture only the authorized window. Never save credentials, unrelated clipboard contents, desktop images or authentication material in this skill.
