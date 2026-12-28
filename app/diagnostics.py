"""Measured diagnostics for macOS. No active subnet scanning."""
import ipaddress
import queue
import platform
import shutil
import os
import re
import socket
import subprocess
import threading
import time

def command(args, timeout=10):
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout, check=False, env={**os.environ, "LC_ALL":"C"})
        return p.stdout, p.returncode
    except (OSError, subprocess.TimeoutExpired):
        return "", None

def local_route():
    if platform.system() == "Linux":
        out, rc = command(["ip", "-j", "-4", "route", "show", "default"])
        try:
            import json
            routes = json.loads(out)
            route = routes[0]
            interface = route.get("dev")
            addr, _ = command(["ip", "-j", "-4", "addr", "show", "dev", interface])
            addresses = json.loads(addr)[0]["addr_info"]
            return {"interface":interface, "gateway":route.get("gateway"), "ip":next((a["local"] for a in addresses if a["family"]=="inet"),None)}
        except (ValueError, IndexError, KeyError, TypeError):
            return {"interface":None,"gateway":None,"ip":None}
    out, code = command(["/sbin/route", "-n", "get", "default"])
    fields = dict(line.strip().split(":", 1) for line in out.splitlines() if ":" in line)
    interface = fields.get("interface", "").strip() or None
    gateway = fields.get("gateway", "").strip() or None
    try:
        gateway = str(ipaddress.IPv4Address(gateway))
    except (ValueError, TypeError):
        gateway = None
    ip = None
    if interface and re.fullmatch(r"[A-Za-z0-9]+", interface):
        value, rc = command(["/usr/sbin/ipconfig", "getifaddr", interface], 3)
        if rc == 0:
            ip = value.strip() or None
    return {"interface": interface, "ip": ip, "gateway": gateway}

def parse_ping(out):
    unknown = {"status":"unavailable","loss_pct":None,"avg_ms":None,"variation_ms":None}
    loss = re.search(r"(\d+) packets transmitted, (\d+) (?:packets )?received, ([\d.]+)% packet loss", out)
    stats = re.search(r"(?:round-trip|rtt) min/avg/max/[^=]+ = ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)", out)
    if not loss:
        return unknown
    sent, received, percent = int(loss[1]), int(loss[2]), float(loss[3])
    if not sent or received > sent or not 0 <= percent <= 100:
        return unknown
    return {"status":"ok" if received else "no_reply","sent":sent,"received":received,
            "loss_pct":percent,"avg_ms":float(stats[2]) if received and stats else None,
            "variation_ms":float(stats[4]) if received and stats else None}

def ping(host):
    if not host:
        return parse_ping("")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return parse_ping("")
    binary = shutil.which("ping") or "/sbin/ping"
    timeout = "1000" if platform.system()=="Darwin" else "1"
    out, _ = command([binary, "-n", "-c", "4", "-W", timeout, host], 12)
    return parse_ping(out)

resolver_slot = threading.BoundedSemaphore(1)

def dns(host="example.com"):
    if not resolver_slot.acquire(blocking=False):
        return {"status":"timeout","host":host,"ms":None,"addresses":[],"error":"Previous resolver request still pending"}
    result = queue.Queue(maxsize=1)
    def lookup():
        try:
            result.put((True, sorted({x[4][0] for x in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)})))
        except OSError as exc:
            result.put((False, str(exc)))
        finally:
            resolver_slot.release()
    start = time.monotonic()
    threading.Thread(target=lookup, daemon=True).start()
    try:
        ok, value = result.get(timeout=5)
        return {"status": "ok" if ok else "failed", "host": host, "ms": round((time.monotonic()-start)*1000, 1), "addresses": value if ok else [], "error": None if ok else value}
    except queue.Empty:
        return {"status": "timeout", "host": host, "ms": None, "addresses": [], "error": "Resolver timed out"}

def tcp(host, port, timeout=3):
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return {"status": "ok", "host": host, "port": port, "ms": round((time.monotonic()-start)*1000, 1), "error": None}
    except OSError as exc:
        return {"status": "failed", "host": host, "port": port, "ms": None, "error": str(exc)}

def recommendations(route, gateway, internet, dns_result, tcp_result):
    tips = []
    if not route["gateway"] or not route["ip"]:
        tips.append("No IPv4 default route or address detected. Check Wi-Fi or Ethernet and DHCP.")
    elif gateway["status"] == "no_reply":
        tips.append("Gateway did not answer ICMP. Check the local link; the router may block ping.")
    if dns_result["status"] != "ok" and tcp_result["status"] == "ok":
        tips.append("DNS failed while the TCP probe succeeded. Check DNS configuration or resolver availability.")
    if tcp_result["status"] != "ok":
        tips.append("The TCP probe failed. Check the connection, firewall or upstream service; one endpoint cannot prove an internet outage.")
    if internet["loss_pct"] is not None and internet["loss_pct"] > 0:
        tips.append("ICMP replies were lost. Repeat the test; filtering or congestion may affect ping.")
    if internet["avg_ms"] is not None and internet["avg_ms"] > 150:
        tips.append("Latency is elevated to this endpoint. Repeat on Ethernet and compare times.")
    if internet.get("status") == "unavailable":
        tips.append("ICMP measurement unavailable. Check whether ping is installed and permitted.")
    if dns_result["status"] != "ok" and tcp_result["status"] != "ok":
        tips.append("DNS and TCP probes failed. Compare with another device or connection before assigning a cause.")
    if not tips:
        tips.append("No obvious issue in these probes. Repeat during a problem and compare history.")
    return tips

def run():
    route = local_route()
    gw = ping(route["gateway"])
    icmp = ping("1.1.1.1")
    resolved = dns()
    connection = tcp("1.1.1.1", 443)
    return {"route": route, "gateway_ping": gw, "internet_ping": icmp, "dns": resolved, "tcp": connection, "recommendations": recommendations(route, gw, icmp, resolved, connection)}

def neighbors():
    out, rc = command(["ip", "neigh"] if platform.system()=="Linux" else ["/usr/sbin/arp", "-an"], 5)
    return {"status": "ok" if rc == 0 else "unavailable", "entries": out.splitlines() if rc == 0 else []}
