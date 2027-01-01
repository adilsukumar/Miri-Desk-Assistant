"""Speculatively establish TLS only. No request, message, transcript or key is sent."""
import http.client
import threading
import time

import adil
import blockrun
import cloud

_guard = threading.Lock()
_recent = {}


def targets(options, key):
    if options.get("cloud") is not True:
        return []
    hosts = []
    if key and not adil.quota.status(key):
        hosts.append("openrouter.ai")
    if options.get("fallback") is not True:
        return hosts

    # No client-provided URLs. Preconnect only to likely first choices.
    if cloud.NVIDIA_KEY or options.get("nim") is True:
        hosts.append("integrate.api.nvidia.com")
    if options.get("extraRoutes") is True:
        with adil.lock:
            if adil.cooldown.get("freeai:auto", 0) <= time.monotonic():
                hosts.append(cloud.EXTRA["freeai:auto"][0])
            if adil.cooldown.get(cloud.KILO_SUPER, 0) <= time.monotonic():
                hosts.append("ai-gateway.kilo.ai")
    if options.get("block") is True and adil.available_public(blockrun.MODELS):
        hosts.append(blockrun.HOST)
    if options.get("public") is True and adil.available_public():
        hosts.append(cloud.OVH_HOST)
    # Allow one more handshake for an independent fallback when the
    # configured primary can consume the first slot. A connection sends
    # no request body and does not commit the utterance to that route.
    return hosts[:3] if hosts and hosts[0] == "openrouter.ai" and options.get("extraRoutes") is True else hosts[:2]


def _open(host):
    conn = http.client.HTTPSConnection(host, timeout=3)
    try:
        conn.connect()
        with cloud._idle_lock:
            # A real answer may have completed while connecting.
            if host not in cloud._idle:
                cloud._idle[host] = (time.monotonic(), conn)
                return
    except (OSError, http.client.HTTPException):
        pass
    conn.close()


def start(options, key):
    for host in targets(options, key):
        now = time.monotonic()
        with _guard:
            if now - _recent.get(host, -100) < 8:
                continue
            _recent[host] = now
        with cloud._idle_lock:
            saved = cloud._idle.get(host)
            if saved and now - saved[0] < 15:
                continue
            stale = cloud._idle.pop(host, None)
        if stale:
            stale[1].close()
        threading.Thread(target=_open, args=(host,), daemon=True).start()
