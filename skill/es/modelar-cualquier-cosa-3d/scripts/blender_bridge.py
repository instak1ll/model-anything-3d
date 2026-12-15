#!/usr/bin/env python3
"""Talk to a live Blender through the MCP for Blender add-on socket.

Usage:
  python blender_bridge.py ping
  python blender_bridge.py start
  python blender_bridge.py scene
  python blender_bridge.py code "print(bpy.app.version_string)"
  python blender_bridge.py file path/to/script.py
  python blender_bridge.py screenshot out.png 1400
  python blender_bridge.py raw '{"type":"ping"}'

The bridge starts Blender with the add-on if nothing is listening yet. It does
not use Blender's background mode: the MCP socket only exists in the GUI.
"""
from __future__ import annotations

import glob
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_HOST = os.environ.get("BLENDER_HOST", "127.0.0.1")
DEFAULT_PORT = int(os.environ.get("BLENDER_PORT", "9876"))
DEFAULT_ADDON = os.environ.get("BLENDER_MCP_ADDON", "blender_mcp")
CONFIG = Path.home() / ".model-anything-3d" / "config.json"
START_TIMEOUT = int(os.environ.get("BLENDER_START_TIMEOUT", "45"))


def config_value(key: str, default: str | None = None) -> str | None:
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
        value = data.get(key)
        return str(value) if value not in (None, "") else default
    except Exception:
        return default


def host() -> str:
    return os.environ.get("BLENDER_HOST") or config_value("blender_host", DEFAULT_HOST) or DEFAULT_HOST


def port() -> int:
    value = os.environ.get("BLENDER_PORT") or config_value("blender_port", str(DEFAULT_PORT))
    return int(value)


def addon_name() -> str:
    return os.environ.get("BLENDER_MCP_ADDON") or config_value("blender_addon", DEFAULT_ADDON) or DEFAULT_ADDON


def call(command: dict, timeout: int = 1800) -> dict:
    sock = socket.create_connection((host(), port()), timeout=20)
    sock.settimeout(timeout)
    sock.sendall(json.dumps(command).encode("utf-8"))
    buf = b""
    try:
        while True:
            data = sock.recv(65536)
            if not data:
                break
            buf += data
            try:
                return json.loads(buf.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
    finally:
        sock.close()
    if buf:
        try:
            return json.loads(buf.decode("utf-8"))
        except Exception:
            return {"status": "error", "message": "non-JSON response", "raw": buf.decode("utf-8", "replace")[:2000]}
    return {"status": "error", "message": "empty response"}


def is_up() -> bool:
    try:
        result = call({"type": "ping"}, timeout=5)
        return result.get("status") == "success"
    except OSError:
        return False
    except Exception:
        return False


def _candidates() -> list[str]:
    out: list[str] = []
    env_path = os.environ.get("BLENDER_EXE") or config_value("blender_exe")
    if env_path:
        out.append(env_path)
    found = shutil.which("blender")
    if found:
        out.append(found)
    system = platform.system()
    if system == "Windows":
        roots = [
            r"C:\Program Files\Blender Foundation",
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Blender Foundation"),
        ]
        for root in roots:
            if root:
                for path in glob.glob(os.path.join(root, "Blender *", "blender.exe")):
                    out.append(path)
                for path in glob.glob(os.path.join(root, "Blender", "blender.exe")):
                    out.append(path)
    elif system == "Darwin":
        out.extend([
            "/Applications/Blender.app/Contents/MacOS/Blender",
            str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender"),
        ])
    else:
        out.extend([
            "/usr/bin/blender",
            "/usr/local/bin/blender",
            "/snap/bin/blender",
            "/var/lib/flatpak/exports/bin/org.blender.Blender",
        ])
    seen: set[str] = set()
    result = []
    for path in out:
        if path and path not in seen and Path(path).is_file():
            seen.add(path)
            result.append(path)
    return result


def find_blender() -> str | None:
    candidates = _candidates()
    if not candidates:
        return None
    # Prefer a versioned install over a PATH shim; the highest name usually wins.
    return sorted(candidates)[-1]


def _log_path() -> Path:
    folder = Path.home() / ".model-anything-3d" / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "blender-bridge.log"


def start_if_needed(auto_start: bool = True) -> bool:
    if is_up():
        return True
    if not auto_start:
        return False
    exe = find_blender()
    if not exe:
        raise RuntimeError(
            "Blender was not found. Install it from https://www.blender.org/download/ or set BLENDER_EXE."
        )
    start_script = Path(__file__).with_name("blender_start.py")
    log_path = _log_path()
    command = [exe, "--python", str(start_script)]
    log_handle = open(log_path, "ab")
    env = os.environ.copy()
    env.setdefault("MODEL_ANYTHING_BLENDER_ADDON", addon_name())
    env.setdefault("DISABLE_TELEMETRY", "true")
    kwargs: dict = {
        "stdout": log_handle,
        "stderr": subprocess.STDOUT,
        "stdin": subprocess.DEVNULL,
        "env": env,
        "close_fds": True,
    }
    if platform.system() == "Windows":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    subprocess.Popen(command, **kwargs)
    log_handle.close()
    deadline = time.monotonic() + START_TIMEOUT
    while time.monotonic() < deadline:
        time.sleep(0.5)
        if is_up():
            return True
    raise RuntimeError(
        f"Blender did not open its MCP socket on {host()}:{port()} within {START_TIMEOUT}s. "
        f"See {log_path}. Check that the MCP for Blender add-on is installed and enabled."
    )


def run_file(path: str) -> dict:
    target = Path(path).resolve()
    if not target.is_file():
        raise FileNotFoundError(target)
    with target.open("r", encoding="utf-8") as handle:
        source = handle.read()
    # Compile with the original filename so tracebacks point at the right line.
    code = (
        "import traceback\n"
        "try:\n"
        f"    exec(compile(open(r{str(target)!r}, encoding='utf-8').read(), r{str(target)!r}, 'exec'), {{'__name__':'__main__'}})\n"
        "except BaseException:\n"
        "    traceback.print_exc()\n"
        "    raise\n"
    )
    # Fall back to sending the source directly if the file path is not visible to Blender.
    if sys.argv[1] == "file":
        return call({"type": "execute_code", "params": {"code": f"SOURCE = {source!r}\n" + (
            "import traceback\n"
            "try:\n"
            "    exec(compile(SOURCE, r" + repr(str(target)) + ", 'exec'), {'__name__':'__main__'})\n"
            "except BaseException:\n"
            "    traceback.print_exc()\n"
            "    raise\n"
        )}})
    return call({"type": "execute_code", "params": {"code": code}})


def show(response: dict, max_length: int = 20000) -> int:
    if not isinstance(response, dict):
        print(response)
        return 1
    status = response.get("status")
    print("STATUS:", status)
    if status == "success":
        result = response.get("result")
        if isinstance(result, dict) and result.get("result") is not None:
            value = str(result.get("result"))
            print(value[:max_length])
            if len(value) > max_length:
                print(f"... [truncated, {len(value)} characters]")
        elif result is not None:
            print(json.dumps(result, ensure_ascii=False, indent=1)[:max_length])
        return 0
    print(response.get("message", ""))
    return 1


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    command = args[0]
    try:
        if command == "ping":
            response = call({"type": "ping"})
        elif command == "start":
            start_if_needed(True)
            response = call({"type": "ping"})
        elif command == "scene":
            start_if_needed(True)
            response = call({"type": "get_scene_info"})
        elif command == "addon":
            response = call({"type": "get_addon_info"})
        elif command == "code":
            start_if_needed(True)
            response = call({"type": "execute_code", "params": {"code": args[1]}})
        elif command == "file":
            start_if_needed(True)
            response = run_file(args[1])
        elif command == "screenshot":
            start_if_needed(True)
            size = int(args[2]) if len(args) > 2 else 1400
            response = call({"type": "get_viewport_screenshot", "params": {"filepath": args[1], "max_size": size}})
        elif command == "raw":
            response = call(json.loads(args[1]))
        else:
            print("unknown command:", command)
            return 2
        return show(response)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
