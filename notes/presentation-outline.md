# MAGI Presentation Outline and Demo Script

**Status: draft** (AI agent, 2026-12-04). It covers both submission options:

- **Option A:** a 15–20 minute recorded YouTube video, due 2026-12-07.
- **Option B:** a 10-minute in-person presentation with a demo, on 2026-12-09.

Times are given as A / B. For option B, use the slides marked ★ and run
demos D1 and D2 live; show the others as screenshots.

## Slide Outline

| # | Slide | Content | Time (A / B) | Evidence / visual |
| --- | --- | --- | --- | --- |
| 1 ★ | Title | MAGI: Modular Automated Grid Infrastructure. Name, course, CSUDH | 0:30 / 0:20 | Title |
| 2 ★ | The problem | Homelabs grow without structure; security controls are rarely verified; one person does everything | 1:00 / 0:40 | — |
| 3 ★ | Research question and objectives | The question; Monitoring, Automation, Governance, Isolation | 1:00 / 0:40 | Four-objective graphic |
| 4 | Hardware | 3 repurposed OptiPlex Micros, SG2210P switch; one network interface each | 0:45 / — | Photo of the rack or desk; inventory table |
| 5 ★ | Network design | VLAN table; router-on-a-stick; double NAT | 1:30 / 1:00 | Figure 3.1 from the paper |
| 6 ★ | Firewall policy | Default deny; rules F1a–F3; PENTEST has no pass rules | 1:00 / 0:40 | OPNsense rule list screenshots (INFRA and LAN) |
| 7 | Virtualization | Proxmox, VLAN-aware bridge, VMs by tag | 0:45 / — | Proxmox VM 201 hardware page (blur the MAC) |
| 8 ★ | Monitoring | Wazuh all-in-one, agent on BALTHASAR, firewall logs; the PENTEST constraint | 1:00 / 0:40 | Wazuh endpoints page (1 active agent) |
| 9 ★ | **Demo D1: Monitoring** | Brute-force detection (S1) | 2:00 / 1:30 | Live or recorded |
| 10 ★ | **Demo D2: Isolation** | MGMT blocked from PENTEST; Kali boxed in (S3/S4) | 2:00 / 1:30 | Live or recorded |
| 11 | Demo D3: Automation | Read-only Ansible health check | 1:00 / — | Terminal recording |
| 12 ★ | Governance | Issue → branch → PR; five-part rule for risky changes; AI agent with per-action approval; AGENT-LOG | 1:30 / 0:50 | GitHub PR list; a runbook excerpt |
| 13 ★ | What went wrong | Switch lockout and recovery; Realtek freeze (15 timeouts, then 0); credential exposure and the fix | 2:00 / 1:00 | The watchdog log screenshot; before/after table |
| 14 | Results summary | Scenario table S1–S6 with outcomes | 1:00 / — | Table 4.x from the paper |
| 15 ★ | Limitations and future work | Short evaluation; single host; least-privilege MGMT; CASPER; DNS filtering; VPN | 1:00 / 0:30 | — |
| 16 ★ | Conclusion | Answer to the research question in two sentences | 0:30 / 0:20 | — |

Total: about 18:30 for option A and 9:40 for option B.

## Demo Scripts

Rehearse each demo once the day before. Keep a screenshot of the expected
result as a backup if a live demo fails.

### D1: Brute-Force Detection (S1)

1. Show the Wazuh dashboard: Endpoints, with `balthasar` active.
2. In a terminal on the workstation:
   ```sh
   for i in $(seq 1 8); do ssh -o BatchMode=yes -o PubkeyAuthentication=no demo-attacker@10.10.10.11 true; sleep 1; done
   ```
   Every attempt prints `Permission denied`.
3. Switch to Threat Hunting, filter `agent.name:balthasar`, last 15
   minutes. Point out rule **5710** for each attempt and rule **5712**,
   **brute force** (level 10).
4. Expand the 5712 event to show the source IP, target user, and rule
   details.
5. Message: *events on a host were collected, analyzed, and correlated
   centrally within a second.*

### D2: Isolation (F3, S3, S4)

1. From the workstation: `ping -c 3 10.10.66.1` gets no reply. Show the
   OPNsense live log with the `F3: Block MGMT to PENTEST` entries.
2. In the Proxmox console of `kali`: `ping -c 3 10.10.66.20` succeeds,
   because traffic inside PENTEST is allowed.
3. Still on Kali: `nmap -sV 10.10.66.20` shows the target's many open
   services (S3).
4. Still on Kali: try `ping 10.10.10.11`, `curl -m 5 https://10.10.20.20`,
   and `ping 1.1.1.1`. All fail (S4). Show the corresponding default-deny
   blocks in the OPNsense live log, or in Wazuh once W4 is done (S5).
5. Message: *the attacker can attack its target but cannot reach anything
   else, and even the administrator's network cannot reach in.*

### D3: Automation (Health Check)

1. Run `ansible-playbook healthcheck.yml --check --diff`.
2. Show that every assertion passes, including "PENTEST is not reachable
   from MGMT (F3 holds)", and that no task reports `changed`.
3. Message: *automation that verifies but never changes; safe to run any
   time.*

## Recording Tips (Option A)

- Record the screen at 1080p. Increase the terminal and browser font sizes.
- **Before recording, blur or avoid:** MAC addresses (Proxmox hardware
  pages, OPNsense boot log), serial numbers, passwords, and the household
  network's public IP.
- Record the demos separately and edit them in, so a failed take can be
  redone.
- Never show the Wazuh admin password or a terminal that contains it.

## Screenshots Already Captured (Check Before Use)

- OPNsense INFRA and LAN rule lists; the live log with F3 blocks
- OPNsense watchdog log search (blur the MAC in the `re0` boot lines)
- Proxmox VM 201 Confirm and Hardware pages (blur the MAC)
- Wazuh Overview and Endpoints (1 active agent)
- Wazuh Threat Hunting with rules 5710/5712
- Firmware update package list (26.7 → 26.7.10p2)

**Still to capture:** Kali → target scan, blocked Kali attempts, Wazuh
firewall-log events (W4), the Ansible run, file integrity event (S2), and a
photo of the hardware.
