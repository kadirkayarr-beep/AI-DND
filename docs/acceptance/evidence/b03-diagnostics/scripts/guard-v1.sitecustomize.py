"""Isolation guard for B03 test runs: blocks non-loopback network, port 8008 and personal paths.

Loaded through PYTHONPATH only for the isolated run; logs every blocked attempt.
"""
import json
import os
import socket
import sys

LOG = os.environ.get("B03_GUARD_LOG")
WORKTREE = os.path.normcase(os.environ.get("B03_WORKTREE", ""))
FORBIDDEN = [os.path.normcase(p) for p in os.environ.get("B03_FORBIDDEN", "").split("|") if p]
LOOPBACK = {"127.0.0.1", "::1", "localhost", ""}


def note(kind, target):
    if LOG:
        with open(LOG, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"kind": kind, "target": str(target), "blocked": True}) + "\n")


def host_port(address):
    if isinstance(address, tuple) and address:
        return address[0], address[1] if len(address) > 1 else None
    return address, None


_connect = socket.socket.connect
_connect_ex = socket.socket.connect_ex
_create = socket.create_connection


def allowed(address):
    host, port = host_port(address)
    if port == 8008:
        return False
    return isinstance(host, str) and host in LOOPBACK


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


socket.socket.connect = guarded_connect
socket.socket.connect_ex = guarded_connect_ex
socket.create_connection = guarded_create


def audit(event, args):
    if event != "open" or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    try:
        path = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
    except Exception:
        return
    base = os.path.basename(path)
    if WORKTREE and path.startswith(WORKTREE):
        if base == ".env" or base.startswith(".env."):
            note("open.env", path)
            raise PermissionError(f"B03 isolation: blocked {path}")
        return
    if base == ".env" or base.startswith(".env.") or any(path.startswith(p) for p in FORBIDDEN):
        note("open.forbidden", path)
        raise PermissionError(f"B03 isolation: blocked {path}")


sys.addaudithook(audit)
