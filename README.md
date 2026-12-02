![shield-one](./banner.svg?v=2)


`OS: Ubuntu | RHEL` • `Stack: Python 3.8+ | Ansible | systemd` • `Focus: CompTIA Security+`

Automated server hardening and active SSH brute-force defense for my home lab.

Built while studying for the **CompTIA Security+** to turn security concepts into working infrastructure. With a background in dev and art, my Linux experience has mostly lived in Ubuntu and Raspberry Pi territory. **shield-one** is about leveling up into infrastructure-as-code, ditching manual configs, and getting comfortable in **Red Hat (RHEL)** ecosystems instead of staying boxed into Ubuntu.

---

### Architecture

| Component | Tech | Role |
| :--- | :--- | :--- |
| **`harden.yml`** | Ansible | Disables root SSH login, enforces key-based auth, and locks the firewall to default-deny. |
| **`shield_one.py`** | Python | Tails live auth logs, tracks failed SSH attempts per IP, and injects a firewall drop rule at 5 strikes. |
| **`shield-one.service`** | systemd | Keeps the monitor running cleanly in the background with output piped to `journald`. |

---

### Setup

**1. Provision & Harden** *(add your target IP to `inventory.ini` first)*
```bash
ansible-playbook -i inventory.ini harden.yml --ask-become-pass
```

**2. Deploy the Daemon**
```bash
sudo mkdir -p /opt/scripts
sudo cp shield_one.py /opt/scripts/
sudo cp shield-one.service /etc/systemd/system/

sudo systemctl daemon-reload
sudo systemctl enable --now shield-one.service
```

**3. Stream Logs**
```bash
sudo journalctl -u shield-one.service -f
```

---

### Ubuntu vs. RHEL

| Subsystem | Ubuntu / Debian | RHEL / Rocky |
| :--- | :--- | :--- |
| **Auth Logs** | `/var/log/auth.log` | `/var/log/secure` |
| **Firewall** | `ufw` | `firewalld` (`firewall-cmd`) |
| **Mandatory Access** | AppArmor | SELinux *(requires context labeling in `/opt/`)* |

---

### Roadmap
- [ ] Auto-detect OS distro in `shield_one.py` to toggle between `ufw` and `firewalld` automatically.
- [ ] Add webhook alerting (Discord/Slack) on IP bans.
- [ ] Build a minimal terminal UI or web dashboard to visualize blocked traffic.

