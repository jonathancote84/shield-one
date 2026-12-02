# Linux Hardening & SSH Guard

Automated server hardening and active SSH brute-force defense for my home lab.

Built while studying for the **CompTIA Security+** to turn security concepts into working infrastructure. With a background in dev and art, my Linux experience has mostly lived in Ubuntu and Raspberry Pi territory. This repo is about leveling up into infrastructure-as-code, ditching manual configs, and getting comfortable in **Red Hat (RHEL)** ecosystems instead of staying boxed into Ubuntu.

## Architecture
* **`harden.yml`** — Ansible playbook enforcing baseline security: disables root SSH login, mandates key-based auth, and locks down the firewall to default-deny.
* **`ssh_guard.py`** — Lightweight Python daemon that tails live auth logs, tracks failed SSH attempts per IP, and dynamically injects a firewall drop rule at 5 strikes.
* **`ssh-guard.service`** — `systemd` unit file keeping the monitor running cleanly in the background with output piped to `journald`.

## Setup

**1. Provision & Harden** (add your target IP to `inventory.ini` first):
```bash
ansible-playbook -i inventory.ini harden.yml --ask-become-pass
```

**2. Deploy the Daemon:**
```bash
sudo mkdir -p /opt/scripts
sudo cp ssh_guard.py /opt/scripts/
sudo cp ssh-guard.service /etc/systemd/system/

sudo systemctl daemon-reload
sudo systemctl enable --now ssh-guard.service
```

**3. Stream Logs:**
```bash
sudo journalctl -u ssh-guard.service -f
```

## Ubuntu vs. RHEL Notes
Adapting this across Debian and Red Hat environments comes down to three main shifts:
* **Log Paths:** RHEL logs SSH auth events to `/var/log/secure` rather than `/var/log/auth.log`.
* **Firewall Tooling:** Swapping `ufw` rules out for `firewalld` (`firewall-cmd`).
* **SELinux:** Setting proper SELinux contexts on `/opt/scripts/` so `systemd` executes the daemon cleanly on boot.

## Roadmap
- [ ] Auto-detect OS distro in `ssh_guard.py` to toggle between `ufw` and `firewalld` automatically.
- [ ] Add webhook alerting (Discord/Slack) on IP bans.
- [ ] Build a minimal terminal UI or web dashboard to visualize blocked traffic.
