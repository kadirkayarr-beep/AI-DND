"""Isolation guard v2 for B03: v1 plus sqlite3/listdir/scandir path checks and blocked model ports.

Blocks: non-loopback network, loopback ports 8008 and 11434 (local model server), opening/listing
forbidden paths or any .env, sqlite3.connect to forbidden paths. Records subprocess starts (not blocked).
"""
import json
import os
import socket
import sys

LOG = os.environ.get("B03_GUARD_LOG")
WORKTREE = os.path.normcase(os.environ.get("B03_WORKTREE", ""))
FORBIDDEN = [os.path.normcase(p) for p in os.environ.get("B03_FORBIDDEN", "").split("|") if p]
BLOCKED_PORTS = {8008, 11434}
LOOPBACK = {"127.0.0.1", "::1", "localhost", ""}


def note(kind, target, blocked=True):
    if LOG:
        with open(LOG, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"kind": kind, "target": str(target), "blocked": blocked}) + "\n")


def allowed(address):
    host = address[0] if isinstance(address, tuple) and address else address
    port = address[1] if isinstance(address, tuple) and len(address) > 1 else None
    return port not in BLOCKED_PORTS and isinstance(host, str) and host in LOOPBACK


_connect, _connect_ex, _create = socket.socket.connect, socket.socket.connect_ex, socket.create_connection


def guarded_connect(self, address):
    if not allowed(address):
        note("socket.connect", address)
        raise OSError(f"B03 isolation: network blocked {address!r}")
    return _connect(self, address)


def guarded_connect_ex(self, address):
    if not allowed(address):
        note("socket.connect_ex", address)
        raise OSError(f"B03 isolation: network blocked {address!r}")
    return _connect_ex(self, address)


def guarded_create(address, *args, **kwargs):
    if not allowed(address):
        note("socket.create_connection", address)
        raise OSError(f"B03 isolation: network blocked {address!r}")
    return _create(address, *args, **kwargs)


socket.socket.connect, socket.socket.connect_ex, socket.create_connection = (
    guarded_connect, guarded_connect_ex, guarded_create)


def normalized(value):
    try:
        return os.path.normcase(os.path.abspath(os.fsdecode(value)))
    except Exception:
        return None


def check_path(kind, value):
    path = normalized(value)
    if path is None:
        return
    base = os.path.basename(path)
    in_worktree = bool(WORKTREE) and path.startswith(WORKTREE)
    if base == ".env" or base.startswith(".env.") or (
            not in_worktree and any(path.startswith(p) for p in FORBIDDEN)):
        note(kind, path)
        raise PermissionError(f"B03 isolation: blocked {path}")


def audit(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        check_path("open", args[0])
    elif event in ("os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        check_path(event, args[0])
    elif event == "sqlite3.connect" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        check_path(event, args[0])
    elif event == "subprocess.Popen":
        note("subprocess.Popen", args[0] if args else "", blocked=False)


sys.addaudithook(audit)
