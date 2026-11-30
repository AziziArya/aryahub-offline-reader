"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Runtime guarantee that the Python process never talks to a remote host.
Any socket connection / DNS lookup to a non-loopback address raises
``OfflineViolation``. This is a safety net on top of "no network code".
Set ARYAHUB_ALLOW_NETWORK=1 only for developer tooling (tools/fetch_models.py).
"""
from __future__ import annotations

import ipaddress
import os
import socket

_installed = False


class OfflineViolation(OSError):
    """Raised when code tries to reach a non-local network host."""


def _is_local(host) -> bool:
    if isinstance(host, bytes):
        host = host.decode("ascii", "ignore")
    if host in (None, "", "localhost"):
        return True
    try:
        return ipaddress.ip_address(str(host).split("%")[0]).is_loopback
    except ValueError:
        return False


def _check_addr(address) -> None:
    if isinstance(address, tuple) and address:
        host = address[0]
    else:
        return  # AF_UNIX / pipes
    if not _is_local(host):
        raise OfflineViolation(f"Offline mode: network access to {host!r} is blocked")


def install() -> bool:
    """Install the guard (idempotent). Returns True if active."""
    global _installed
    for var in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_DATASETS_OFFLINE"):
        os.environ[var] = "1"
    if os.environ.get("ARYAHUB_ALLOW_NETWORK") == "1" or _installed:
        return _installed

    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex
    real_getaddrinfo = socket.getaddrinfo

    def connect(self, address):
        if self.family in (socket.AF_INET, socket.AF_INET6):
            _check_addr(address)
        return real_connect(self, address)

    def connect_ex(self, address):
        if self.family in (socket.AF_INET, socket.AF_INET6):
            _check_addr(address)
        return real_connect_ex(self, address)

    def getaddrinfo(host, *a, **kw):
        if not _is_local(host):
            raise OfflineViolation(f"Offline mode: DNS lookup for {host!r} is blocked")
        return real_getaddrinfo(host, *a, **kw)

    socket.socket.connect = connect          # type: ignore[assignment]
    socket.socket.connect_ex = connect_ex    # type: ignore[assignment]
    socket.getaddrinfo = getaddrinfo         # type: ignore[assignment]
    _installed = True
    return True
