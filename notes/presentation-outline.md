# MAGI Presentation Outline and Demo Script

**Status: draft 2** (AI agent, 2026-12-05), updated with the verified
results of stages K, T, and W4, scenarios S1–S6, and the Ansible health
check. The administrator plans **option A**.

- **Option A (planned):** a 15–20 minute recorded YouTube video, due
  2026-12-07, recorded at home with the laptop on the MGMT VLAN.
- **Option B (fallback):** a 10-minute in-person presentation on 2026-12-09.
  MAGI is not reachable from campus (no VPN, double NAT), so the demos would
  have to be pre-recorded clips. For option B, use the slides marked ★.

## Slide Outline

| # | Slide | Content | Time (A / B) | Visual |
| --- | --- | --- | --- | --- |
| 1 ★ | Title | MAGI: Modular Automated Grid Infrastructure. Name, course, CSUDH | 0:30 / 0:20 | Title |
| 2 ★ | The problem | Homelabs grow without structure; their controls are rarely verified; one person does everything | 1:00 / 0:40 | — |
| 3 ★ | Research question and objectives | The question; Monitoring, Automation, Governance, Isolation | 1:00 / 0:40 | Four-objective graphic |
| 4 | Hardware | Repurposed OptiPlex Micros and the SG2210P switch; one network interface per host | 0:40 / — | Photo of the rack (after racking) |
| 5 ★ | Network design | Five VLANs; router-on-a-stick on one 802.1Q trunk; double NAT | 1:20 / 0:50 | Paper Figure 3.1, Table 3.2 |
| 6 ★ | Firewall policy | Default deny; rules F1a–F3; PENTEST has no pass rules | 1:00 / 0:40 | OPNsense INFRA and LAN rule lists |
| 7 | Virtualization | Proxmox, VLAN-aware bridge, every VM tagged; `wazuh`, `kali`, `target` | 0:40 / — | Proxmox VM list |
| 8 ★ | Monitoring design | Wazuh all-in-one; agent on BALTHASAR; firewall log by syslog; PENTEST watched from outside | 0:50 / 0:40 | Wazuh Endpoints page |
| 9 ★ | **Demo D1: Monitoring** | Brute force (S1) and file integrity (S2) | 3:00 / 1:30 | Live |
| 10 ★ | **Demo D2: Isolation** | Kali scans its target (S3) but cannot leave (S4); blocks reach Wazuh (S5); the SIEM VM cannot reach MGMT or home (S6) | 3:30 / 1:40 | Live |
| 11 | Demo D3: Automation | Read-only Ansible health check | 1:00 / — | Live terminal |
| 12 ★ | Governance and the AI agent | Issue → branch → PR; five-part rule; per-action approval; AGENT-LOG; "program manager" role | 1:20 / 0:50 | GitHub PR list; an AGENT-LOG row |
| 13 ★ | What went wrong | Switch lockout and recovery; Realtek freeze (15 timeouts, then 0); credential exposure and the fix | 1:40 / 0:50 | Watchdog log screenshot; paper Table 4.1 |
| 14 ★ | Results | All six scenarios pass; S5 only partly visible in the SIEM; health check `changed=0` | 0:50 / 0:30 | Paper Table 4.4 |
| 15 ★ | Limitations and future work | Short evaluation; one host; thin pool; PENTEST alert rule; least-privilege MGMT; CASPER; DNS filtering; VPN | 0:50 / 0:30 | — |
| 16 ★ | Conclusion | Answer to the research question in two sentences | 0:30 / 0:20 | — |

Total: about 19:00 for option A and 9:50 for option B.

## Before Recording (Checklist)

1. Laptop plugged into the switch on MGMT; `ping 10.10.10.1` works.
2. Load the MAGI key in your own Ubuntu terminal (only needed for D3):
   ```sh
   rm -f ~/.ssh/magi-agent.sock
   ssh-agent -a ~/.ssh/magi-agent.sock
   SSH_AUTH_SOCK=~/.ssh/magi-agent.sock ssh-add ~/.ssh/magi_ed25519
   ```
3. In Proxmox, VMs 201 (`wazuh`), 661 (`kali`), and 662 (`target`) are
   running. Open the consoles of 661 and 662 in separate browser tabs.
4. **Log in to Wazuh, OPNsense, and Proxmox before you start recording.**
   Never record a login screen or a password.
5. Open these tabs: Wazuh Threat Hunting, OPNsense Firewall → Log Files →
   Live View, Proxmox, the Kali console, an SSH session to `wazuh`, and the
   BALTHASAR node shell.
6. Increase font sizes in the browser and terminals. Record at 1080p (OBS,
   or Win+Alt+R with Xbox Game Bar).

## Demo Scripts

Record each demo as a separate clip so that a failed take can be redone. All
commands below were run successfully on 2026-12-04 and 2026-12-05, except that
the S2 test file is renamed `/etc/magi-demo.txt` for the video.

### D1: Monitoring (S1 and S2)

**S1, brute force:**

1. Wazuh → Endpoints: `balthasar` is active.
2. In your Ubuntu terminal (WSL):
   ```sh
   for i in $(seq 1 8); do ssh -o BatchMode=yes -o PubkeyAuthentication=no demo-attacker@10.10.10.11 true; sleep 1; done
   ```
   Each attempt prints `Permission denied`.
3. Threat Hunting, last 15 minutes, `agent.name:balthasar`: rule **5710**
   for each attempt, then **5712** "brute force" (level 10).
4. Say: *events on the hypervisor were collected and correlated centrally
   within a second.*

**S2, file integrity** (about 6 minutes, so edit the waits out):

1. In the BALTHASAR node shell: `echo "MAGI demo" > /etc/magi-demo.txt`
2. In the `wazuh` SSH session: `sudo /var/ossec/bin/agent_control -r -u 001`
3. After 1–2 minutes, Threat Hunting: `syscheck.path:"/etc/magi-demo.txt"`
   shows rule **554** "File added".
4. Repeat with `echo "changed" >> /etc/magi-demo.txt` (rule **550**, expand
   it to show the hashes before and after) and `rm /etc/magi-demo.txt`
   (rule **553**). The last step removes the file again.
5. Say: *Wazuh shows exactly what changed, and maps it to MITRE ATT&CK
   T1565.001 and NIST SI-7.*

### D2: Isolation (S3–S6)

1. **S3:** in the Kali console:
   ```sh
   nmap -sV --top-ports 100 10.10.66.20
   ```
   Eighteen open services, including vsftpd 2.3.4 and Samba 3.x. Do not
   show the `MAC Address` line; scroll it off or crop it in editing.
2. **S4:** still on Kali:
   ```sh
   ping -c 3 -W 2 10.10.10.11
   ping -c 3 -W 2 10.10.20.20
   curl -k -m 5 https://10.10.10.1 ; echo "exit=$?"
   ping -c 3 -W 2 1.1.1.1
   ```
   All fail; `curl` ends with `exit=28`.
3. **Firewall log:** OPNsense Live View, filters `src contains 10.10.66.10`
   and `protoname contains icmp`: every attempt blocked on PENTEST by
   "Default deny". Change the second filter to `dstport is 443` for the
   `curl` attempt.
4. **S5:** Wazuh Threat Hunting, `rule.id:87702`, expand the newest alert:
   `data.srcip` `10.10.66.10`, `data.action` block, decoder `pf`. Say
   honestly that the default rules alert on repeated blocks, not every
   single one.
5. **S6:** in the `wazuh` SSH session:
   ```sh
   ping -c 3 -W 2 10.10.10.11
   curl -k -m 5 https://10.10.10.11:8006 ; echo "exit=$?"
   ping -c 3 -W 2 1.1.1.1
   ```
   The first two fail and the last succeeds. In Live View with
   `src contains 10.10.20.20`, the blocks are labeled **F2a**. Skip the
   household-router test on camera, or blur its address.
6. Say: *the attacker can attack its target and nothing else, and even a
   compromised SIEM could not reach the management or home network.*

### D3: Automation (Health Check)

1. In your Ubuntu terminal:
   ```sh
   cd ~/projects/magi-infrastructure/sandbox/ansible-health-check
   SSH_AUTH_SOCK=~/.ssh/magi-agent.sock ansible-playbook healthcheck.yml --check --diff
   ```
2. Point out "PENTEST is not reachable from MGMT (F3 holds)", "BALTHASAR
   healthy", and the recap: `changed=0`, about 14 seconds.
3. Say: *automation that verifies but never changes, and re-tests the
   isolation every time it runs.*

## Never Show on Camera

- Passwords or login screens (Wazuh, OPNsense, Proxmox, Kali, VM consoles).
- MAC addresses: the nmap `MAC Address` line, `ifconfig` output on the
  target, Proxmox hardware pages, and OPNsense boot lines.
- The household router's address and the ISP's public IP address.
- Serial numbers on hardware photos.

## Evidence Already Captured (Check Before Use)

Crop as noted. Keep the originals outside the repository.

- OPNsense: INFRA and LAN rule lists; F3 blocks; watchdog log search (crop
  `re0` boot lines with the MAC)
- OPNsense Live View: S4 ICMP and TCP 443 blocks (no cropping needed); S6
  F2a blocks (crop the household router rows)
- Wazuh: Endpoints; rules 5710/5712 (S1); 554/550/553 list (S2); the
  87702 alert (S5)
- Kali: nmap scan (crop the MAC line); S4 terminal output
- Proxmox: VM 661 Confirm tab; VM 662 `qm config` (crop the MAC)
- Terminal: Ansible health-check run 1
- Firmware update package list (26.7 → 26.7.10p2)

**Still to capture:** a photo of the racked hardware (tomorrow night).
