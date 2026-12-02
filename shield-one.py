#!/usr/bin/env python3
import os
import re
import time
import subprocess
from collections import defaultdict

THRESHOLD = 5
failed_attempts = defaultdict(int)
blocked_ips = set()

BANNER = [
    r"  ____   _   _  ___  _____  _      ____          ___   _   _  _____ ",
    r" / ___| | | | ||_ _|| ____|| |    |  _ \        / _ \ | \ | || ____|",
    r" \___ \ | |_| | | | |  _|  | |    | | | | _____| | | ||  \| ||  _|  ",
    r"  ___) ||  _  | | | | |___ | |___ | |_| ||_____| |_| || |\  || |___ ",
    r" |____/ |_| |_||___||_____||_____||____/        \___/ |_| \_||_____|",
]

PURPLE = "\033[38;2;168;85;247m"
BLUE = "\033[38;2;59;130;246m"
TEAL = "\033[38;2;20;184;166m"
RESET = "\033[0m"


def print_banner():
    for line in BANNER:
        third = len(line) // 3
        print(
            f"{PURPLE}{line[:third]}"
            f"{BLUE}{line[third:third*2]}"
            f"{TEAL}{line[third*2:]}{RESET}",
            flush=True,
        )


def detect_os_config():
    """Detect Debian/Ubuntu vs RHEL/Rocky log paths and firewall tools."""
    os_id = ""
    if os.path.exists("/etc/os-release"):
        with open("/etc/os-release", "r") as f:
            content = f.read().lower()
            if "rhel" in content or "rocky" in content or "almalinux" in content or "fedora" in content:
                os_id = "rhel"
            elif "ubuntu" in content or "debian" in content:
                os_id = "debian"

    if os_id == "rhel":
        return "/var/log/secure", "firewalld"
    return "/var/log/auth.log", "ufw"


def block_ip(ip, fw_type):
    if ip in blocked_ips:
        return

    print(f"[ALERT] Blocking {ip} after {THRESHOLD} failed SSH attempts via {fw_type}.", flush=True)
    try:
        if fw_type == "firewalld":
            rule = f'rule family="ipv4" source address="{ip}" reject'
            subprocess.run(["firewall-cmd", "--add-rich-rule", rule], check=True)
        else:
            subprocess.run(["ufw", "insert", "1", "deny", "from", ip], check=True)
        blocked_ips.add(ip)
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to block {ip}: {e}", flush=True)


def tail_log(filename):
    while not os.path.exists(filename):
        print(f"[WARN] Waiting for {filename} to appear...", flush=True)
        time.sleep(2)

    with open(filename, "r") as f:
        f.seek(0, os.SEEK_END)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            yield line


if __name__ == "__main__":
    print_banner()
    log_file, fw_type = detect_os_config()
    print(f"[INFO] Detected firewall: {fw_type} | Monitoring: {log_file}", flush=True)

    ip_pattern = re.compile(r"Failed password for .* from (\d+\.\d+\.\d+\.\d+)")

    for line in tail_log(log_file):
        match = ip_pattern.search(line)
        if match:
            ip = match.group(1)
            failed_attempts[ip] += 1
            print(f"[WARN] Failed SSH login from {ip} ({failed_attempts[ip]}/{THRESHOLD})", flush=True)
            if failed_attempts[ip] >= THRESHOLD:
                block_ip(ip, fw_type)
