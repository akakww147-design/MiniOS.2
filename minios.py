#!/usr/bin/env python3
"""MiniOS 2 — Destin: a command-prompt OS simulator."""

import json
import os
import platform
import shlex
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FS_PATH = ROOT / "minios_fs.json"
COMMANDS = {
    "help [command]": "Show this command key or help for one command.",
    "ls [path]": "List files and folders in a MiniOS directory.",
    "cd [path]": "Change MiniOS directory; with no path, return to /home/user.",
    "pwd": "Show the current MiniOS directory.",
    "cat <file>": "Display a MiniOS text file.",
    "open <path>": "Display a MiniOS file or open a computer file in its default app.",
    "write <file> <text>": "Create or replace a MiniOS text file.",
    "touch <file>": "Create an empty MiniOS file.",
    "mkdir <folder>": "Create a MiniOS folder.",
    "rm <file>": "Delete a MiniOS file after confirmation (folders are protected).",
    "echo <text>": "Print text in the console.",
    "time": "Show the current date and time.",
    "clear": "Clear the console screen.",
    "shutdown / exit": "Close MiniOS only; this does not shut down your computer.",
}


def directory():
    return {"type": "dir", "children": {}}


def load_fs():
    try:
        data = json.loads(FS_PATH.read_text(encoding="utf-8"))
        if data.get("type") != "dir" or not isinstance(data.get("children"), dict):
            raise ValueError("filesystem root is invalid")
        return data
    except FileNotFoundError:
        return directory()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Warning: couldn't load virtual files ({exc}); starting empty.")
        return directory()


def save_fs(fs):
    temporary = FS_PATH.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(fs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(FS_PATH)


def parts_for(path, cwd):
    parts = [] if path.startswith("/") else list(cwd)
    for item in path.replace("\\", "/").split("/"):
        if item in ("", "."):
            continue
        if item == "..":
            if parts:
                parts.pop()
        else:
            parts.append(item)
    return parts


def find(fs, parts):
    node = fs
    for part in parts:
        if node.get("type") != "dir":
            return None
        node = node.get("children", {}).get(part)
        if node is None:
            return None
    return node


def show_help(command=None):
    if command:
        matches = [(name, text) for name, text in COMMANDS.items()
                   if name.split()[0] == command]
        if not matches:
            print(f"No help for '{command}'. Type help to see all commands.")
        for name, text in matches:
            print(f"  {name:<20} {text}")
        return
    print("\nMiniOS 2 — Destin command key: every command and what it does")
    print("=" * 74)
    for name, text in COMMANDS.items():
        print(f"  {name:<20} {text}")
    print("\nQuote paths containing spaces. Virtual files are stored in minios_fs.json.\n")


def open_computer_file(path):
    target = Path(path).expanduser()
    if not target.exists():
        print(f"File not found: {path}")
        return
    try:
        if platform.system() == "Windows":
            os.startfile(str(target))
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        print(f"Opened with the default app: {target}")
    except OSError as exc:
        print(f"Could not open file: {exc}")


def run():
    fs = load_fs()
    cwd = ["home", "user"] if find(fs, ["home", "user"]) else []
    print("=" * 60)
    print(" Welcome to MiniOS 2 — Destin")
    print(" A mini OS simulator for your terminal. Type help for the command key.")
    print(" shutdown closes MiniOS only; your computer stays on.")
    print("=" * 60)
    show_help()
    while True:
        try:
            raw = input(f"MiniOS:/{'/'.join(cwd)}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nMiniOS closed. Your computer is still running.")
            break
        if not raw:
            continue
        try:
            args = shlex.split(raw)
        except ValueError as exc:
            print(f"Input error: {exc}")
            continue
        command, values = args[0].lower(), args[1:]
        if command in ("shutdown", "exit", "quit"):
            print("MiniOS shut down. Your computer is still running.")
            break
        if command == "help":
            show_help(values[0].lower() if values else None)
        elif command == "pwd":
            print("/" + "/".join(cwd))
        elif command == "clear":
            os.system("cls" if os.name == "nt" else "clear")
        elif command == "time":
            print(datetime.now().strftime("%A, %B %d, %Y  %I:%M:%S %p"))
        elif command == "echo":
            print(" ".join(values))
        elif command == "ls":
            node = find(fs, parts_for(values[0], cwd)) if values else find(fs, cwd)
            if not node or node.get("type") != "dir":
                print("Folder not found.")
            elif not node.get("children"):
                print("(empty)")
            else:
                for name, child in sorted(node["children"].items()):
                    print(name + ("/" if child.get("type") == "dir" else ""))
        elif command == "cd":
            target = parts_for(values[0], cwd) if values else ["home", "user"]
            node = find(fs, target)
            if node and node.get("type") == "dir":
                cwd = target
            else:
                print("Folder not found.")
        elif command in ("cat", "open"):
            if not values:
                print(f"Usage: {command} <file>")
                continue
            target = " ".join(values)
            node = find(fs, parts_for(values[0], cwd))
            if node and node.get("type") == "file":
                content = node.get("content", "")
                print(content, end="" if content.endswith("\n") or not content else "\n")
            elif command == "open":
                open_computer_file(target)
            else:
                print("MiniOS file not found. Use open to try a computer file.")
        elif command in ("write", "touch"):
            if len(values) < (2 if command == "write" else 1):
                print("Usage: write <file> <text>" if command == "write" else "Usage: touch <file>")
                continue
            path = parts_for(values[0], cwd)
            parent = find(fs, path[:-1])
            name = path[-1] if path else ""
            if not parent or parent.get("type") != "dir" or not name:
                print("Parent folder not found.")
            elif parent["children"].get(name, {}).get("type") == "dir":
                print("A folder with that name already exists.")
            else:
                text = " ".join(values[1:]) if command == "write" else ""
                parent["children"][name] = {"type": "file", "content": text}
                save_fs(fs)
                print(f"Saved /{'/'.join(path)}")
        elif command == "mkdir":
            if not values:
                print("Usage: mkdir <folder>")
                continue
            path = parts_for(values[0], cwd)
            parent = find(fs, path[:-1])
            name = path[-1] if path else ""
            if not parent or parent.get("type") != "dir" or not name:
                print("Parent folder not found.")
            elif name in parent["children"]:
                print("That file or folder already exists.")
            else:
                parent["children"][name] = directory()
                save_fs(fs)
                print(f"Created /{'/'.join(path)}")
        elif command == "rm":
            if not values:
                print("Usage: rm <file>")
                continue
            path = parts_for(values[0], cwd)
            parent = find(fs, path[:-1])
            name = path[-1] if path else ""
            if not parent or name not in parent.get("children", {}):
                print("MiniOS file not found.")
            elif parent["children"][name].get("type") == "dir":
                print("Folders are protected; rm only deletes files.")
            elif input(f"Delete /{'/'.join(path)}? [y/N] ").strip().lower() == "y":
                del parent["children"][name]
                save_fs(fs)
                print("File deleted.")
            else:
                print("Cancelled.")
        else:
            print(f"Unknown command: {command}. Type help for the command key.")


if __name__ == "__main__":
    run()
