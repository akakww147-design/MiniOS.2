# MiniOS 2 — Destin

**Destin** is the codename for MiniOS 2, a command-prompt OS simulator that runs in Windows CMD using Python 3. It is an application, not a replacement for Windows. Its `shutdown` command exits MiniOS and never shuts down your computer.

> **New version:** MiniOS 3 — **Siesta** is now the latest release. Visit the [MiniOS.3 repository](https://github.com/akakww147-design/MiniOS.3) for the new version and its Windows installation instructions.

## Launch MiniOS 2 in Windows CMD

1. Install Python 3 from [python.org](https://www.python.org/downloads/windows/) if needed. During installation, enable **Add Python to PATH**.
2. Download this repository using **Code → Download ZIP**, then extract it. Or clone it with Git.
3. Open the extracted `MiniOS.2` folder in File Explorer. Click the address bar, type `cmd`, and press Enter to open CMD in that folder.
4. Run:

```bat
py minios.py
```

If `py` is not recognized, try `python minios.py`. MiniOS prints the full command key at startup; type `help` to display it again. Type `shutdown` or `exit` to close MiniOS.

## Commands

| Command | What it does |
| --- | --- |
| `help [command]` | Show every command or help for one command. |
| `ls [path]` | List a MiniOS directory. |
| `cd [path]` | Change directory; with no path, return to `/home/user`. |
| `pwd` | Show the current MiniOS directory. |
| `cat <file>` | Display a MiniOS text file. |
| `open <path>` | Display a MiniOS file or open a computer file in its default app. |
| `write <file> <text>` | Create or replace a MiniOS text file. |
| `touch <file>` | Create an empty MiniOS file. |
| `mkdir <folder>` | Create a MiniOS folder. |
| `rm <file>` | Delete a MiniOS file after confirmation; folders are protected. |
| `echo <text>` | Print text. |
| `time` | Show the date and time. |
| `clear` | Clear the screen. |
| `shutdown` / `exit` | Close MiniOS only; your computer remains on. |

MiniOS has a virtual filesystem stored in `minios_fs.json`. Quote paths containing spaces. For example, `open "C:\\Users\\Sam\\notes.txt"` opens a host-computer file in its default app.
