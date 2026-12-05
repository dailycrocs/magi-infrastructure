# Demo VMs Plan (Issue #22)

This document plans the virtual machines and firewall rules that provide a
working demonstration of the MAGI **Monitoring** and **Isolation** objectives
on BALTHASAR.

## Document Status

**State: Stages F and W1–W3 applied, scenario S1 passed (2026-12-04);
remaining stages planned.** Design decisions accepted by the administrator
(2026-12-03). See [Stage F Results](#stage-f-results-2026-12-04),
[Wazuh Implementation Results](#wazuh-implementation-results-2026-12-04), and
[Scenario Results](#scenario-results). The `kali` and `target` VMs (stages K
and T) and MELCHIOR syslog forwarding (stage W4) have not been performed. Each
change requires explicit administrator approval before it is made.

Related records:

- BALTHASAR installation and baseline: Issue #19
  (`docs/virtualization/balthasar-proxmox-install.md`, PR #21)
- Router-on-a-stick and Internet uplink: Issue #15
  (`docs/network/router-on-a-stick.md`, PR #20)
- Addressing and trust policy: [`ip-vlan-plan.md`](../network/ip-vlan-plan.md)

## Prerequisites

| Prerequisite | State |
| --- | --- |
| Proxmox VE 9.3.1 on BALTHASAR, updated (kernel 7.0.14-32), no-subscription repository | Verified live (#19) |
| `vmbr0` VLAN-aware (change C-BAL1) | Verified live (#19) |
| SG2210P port 3: untagged 10, tagged 20 and 66 | Verified live (#15) |
| MELCHIOR interfaces INFRA `10.10.20.1/24` and PENTEST `10.10.66.1/24` | Verified live (#15) |
| Internet uplink (double NAT); only MGMT has pass rules | Verified live (#15) |
| MELCHIOR configuration backup taken before firewall changes | Done 2026-12-04, stored outside the repository (administrator-observed) |

## Virtual Machines

| VM | VMID | VLAN tag | Address | vCPU | RAM | Disk | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wazuh` | 201 | 20 INFRA | `10.10.20.20/24`, gateway `10.10.20.1` | 4 | 8 GB | 50 GB | Wazuh all-in-one (indexer, server, dashboard) |
| `kali` | 661 | 66 PENTEST | `10.10.66.10/24`, gateway `10.10.66.1` | 2 | 3 GB | 30 GB | Attacker workstation |
| `target` | 662 | 66 PENTEST | `10.10.66.20/24` | 1 | 1 GB | 10 GB | Intentionally vulnerable test target |

Addresses follow `ip-vlan-plan.md`: infrastructure VMs in INFRA use
`.20–.99`, and PENTEST VMs use static `.10–.99`. Static addresses avoid
depending on DHCP in INFRA and PENTEST.

All VM disks use the `local-lvm` thin pool on the SATA SSD. Installation
images use the `local` directory storage. Each VM uses one VirtIO network
interface on `vmbr0` with the VLAN tag shown, and the Proxmox firewall
remains disabled on the VMs (filtering is performed by MELCHIOR).

### Resource Budget

| Resource | Available on BALTHASAR | Planned total | Notes |
| --- | --- | --- | --- |
| RAM | 16 GB | 12 GB for VMs, plus about 2 GB for the host | Tight. Kali and the target are started only for the demo. Wazuh may be reduced to 6 GB if memory pressure appears. |
| CPU | 6 cores | 7 vCPU | Overcommit is acceptable for a lab |
| Thin pool | 136.5 GB | 90 GB allocated (thin) | Within capacity |
| `local` (root file system, 67.7 GB, 7% used) | — | Installation images (about 5–7 GB) | Within capacity |

## Installation Sources

Versions are confirmed against the vendor's official pages at installation
time, and image checksums are verified before use.

| VM | Source | Notes |
| --- | --- | --- |
| `wazuh` | Ubuntu Server LTS ISO, then the official Wazuh installation assistant (`wazuh-install.sh -a`) from `packages.wazuh.com` | Requires INFRA Internet access (rule F2). Confirm that the chosen Ubuntu release is listed as supported by the current Wazuh documentation. The generated admin password is stored outside the repository. |
| `kali` | Official Kali installer ISO from `kali.org` | The installer ISO includes the default tool set, so no Internet access is needed from PENTEST |
| `target` | Metasploitable 2 (Rapid7), an intentionally vulnerable Linux image distributed as a VMware disk | Imported with `qm importdisk`. Never connected outside PENTEST. See [Metasploitable 2 VM Settings](#metasploitable-2-vm-settings). |

## Firewall Rules (MELCHIOR, Applied 2026-12-04)

Rules follow the default-deny matrix in `ip-vlan-plan.md`. Inter-VLAN
traffic not listed remains blocked by OPNsense's default deny. All rules are
IPv4, have the Quick option set, and are identified in OPNsense by a
description beginning with the rule number (for example
`F3: Block MGMT to PENTEST`).

**Alias (applied):** `RFC1918` (type Network) = `10.0.0.0/8`,
`172.16.0.0/12`, `192.168.0.0/16`. The alias also covers the ISP gateway LAN
(`192.168.1.0/24`), so INFRA cannot reach household devices.

| # | Interface | Action | Protocol | Source | Destination | Port | Log | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1a | INFRA | Pass | TCP/UDP | INFRA net | INFRA address (`10.10.20.1`) | 53 (DNS) | No | DNS from MELCHIOR (`ip-vlan-plan.md`: non-MGMT VLANs may reach MELCHIOR for DHCP, DNS, NTP) |
| F1b | INFRA | Pass | UDP | INFRA net | INFRA address (`10.10.20.1`) | 123 (NTP) | No | NTP from MELCHIOR |
| F2a | INFRA | Block | any | INFRA net | `RFC1918` | any | Yes | INFRA cannot initiate connections to other VLANs or the household LAN |
| F2b | INFRA | Pass | any | INFRA net | any | any | No | INFRA Internet access (package installation and updates) |
| — | PENTEST | (no pass rules) | — | — | — | — | — | PENTEST remains fully blocked by default deny. Kali and the target share the VLAN and talk directly through the bridge without passing MELCHIOR. |
| F3 | LAN (MGMT) | Block | any | LAN net | PENTEST net | any | Yes | Aligns the broad MGMT allow rule with the plan ("MGMT → PENTEST: Deny, use Proxmox console") |

F1 was planned as one rule and was implemented as two (F1a and F1b), because
the DNS and NTP entries need different protocols.

Rule order as applied (first match wins):

- **INFRA:** F1a, F1b, F2a, F2b.
- **LAN:** F3, then the existing "Default allow LAN to any" (IPv4) and
  "Default allow LAN IPv6 to any" rules.

**Not needed:**

- **MGMT → INFRA** (dashboard on TCP 443, agent traffic on TCP 1514/1515):
  already permitted by the existing LAN pass rule. Return traffic is allowed
  by state tracking.
- **MELCHIOR → Wazuh syslog** (UDP 514): traffic originating from the
  firewall itself is permitted by OPNsense's default outbound policy.

### Stage F Results (2026-12-04)

| Check | Result | Source |
| --- | --- | --- |
| MELCHIOR configuration backup taken before changes | Done; stored outside the repository | Administrator-observed |
| `RFC1918` alias created with the three networks and applied | Done | Administrator-observed (screenshots reviewed by the agent) |
| INFRA rules F1a, F1b, F2a, F2b saved in that order and applied | Done | Administrator-observed (screenshots reviewed by the agent) |
| LAN rule F3 saved, moved above both LAN pass rules, and applied | Done | Administrator-observed (screenshot reviewed by the agent) |
| Ping from the laptop (MGMT) to `10.10.66.1` before F3 | 3 of 3 replies | Agent-verified (WSL) |
| Ping from the laptop (MGMT) to `10.10.66.1` after F3 | 0 of 3 replies | Agent-verified (WSL) |
| OPNsense live log after the ping | Three `LAN In ICMP` block entries from the laptop to `10.10.66.1`, labelled `F3: Block MGMT to PENTEST` | Administrator-observed |
| MGMT access after F3: ping MELCHIOR `10.10.10.1` and BALTHASAR `10.10.10.11`; BALTHASAR web interface (TCP 8006) | All succeed (web interface HTTP 200) | Agent-verified (WSL) |
| Internet from MGMT after F3: ping `1.1.1.1`; DNS lookup of `github.com` | Both succeed | Agent-verified (WSL) |

The INFRA rules (F1a–F2b) have not yet been tested with traffic because no
host exists in INFRA. They are tested once the `wazuh` VM is running
(package installation in stage W2 and scenario S6).

## Monitoring Design and the PENTEST Constraint

`ip-vlan-plan.md` allows log and agent traffic to the SIEM from every VLAN
**except PENTEST**. Installing a Wazuh agent on the target would therefore
require an exception from PENTEST into INFRA.

**Proposed approach (no exception):** observe PENTEST from the outside.

- **Wazuh agent on BALTHASAR** (MGMT): host monitoring of the hypervisor,
  including authentication events, file integrity, and configuration
  assessment.
- **MELCHIOR remote syslog to Wazuh**: firewall logs (including blocked
  PENTEST connection attempts) are sent from `10.10.20.1` to
  `10.10.20.20` on UDP 514. Wazuh accepts syslog only from that address.
- Whether Wazuh's built-in decoders parse OPNsense firewall logs is verified
  during implementation. Fallback: show the blocked connections in OPNsense's
  live firewall log alongside the raw events received by Wazuh.

This keeps PENTEST fully isolated while still making its activity visible.

## Wazuh Implementation Results (2026-12-04)

During this work MELCHIOR froze because of its network driver, which
interrupted the Ubuntu installation. The incident and its fix are recorded in
the MELCHIOR router-on-a-stick record (Issue #15).

### W1: `wazuh` VM and Ubuntu Server

| Step | Result | Source |
| --- | --- | --- |
| Ubuntu Server 24.04.5 LTS ISO downloaded to `local` with Proxmox "Download from URL" | TASK OK, 4,080,486,400 bytes | Administrator-observed |
| ISO SHA-256 compared with Ubuntu's published `SHA256SUMS` | Match (`97f3d7ff…ae0fd8`); the GPG signature of `SHA256SUMS` was not verified | Agent-verified (read-only SSH as `magi-ansible`) |
| VM 201 created | 4 cores (CPU type `host`, changed from the default `x86-64-v2-AES` before creation), 8 GiB RAM, q35, SeaBIOS, VirtIO SCSI single, 50 GB disk on `local-lvm` (discard, IO thread, SSD emulation), VirtIO NIC on `vmbr0` tag 20, Proxmox firewall off | Administrator-observed (Confirm tab and Hardware page reviewed by the agent) |
| Installer network | Interface `enp6s18` (the q35 machine type produces this name rather than `ens18`). Static `10.10.20.20/24`, gateway and DNS `10.10.20.1`. DHCP autoconfiguration failed as expected (no DHCP in INFRA). | Administrator-observed |
| Ping from the laptop (MGMT) to `10.10.20.20` during installation | 3 of 3 replies. Confirms VLAN 20 end to end: MELCHIOR, switch trunk, VLAN-aware `vmbr0`, VM | Agent-verified (WSL) |
| Installer mirror test (`us.archive.ubuntu.com`) | Passed. First traffic through rules F1a (DNS to `10.10.20.1`) and F2b (INFRA to Internet) | Administrator-observed |
| Storage | LVM on the whole disk. Ubuntu's default sized `ubuntu-lv` at 23.996 GB; it was extended to the full 47.996 GB volume group. `/boot` 2 GB. | Administrator-observed |
| Installer security-update step | Stalled for about 20 minutes with no network traffic while MELCHIOR was frozen; resumed and completed after MELCHIOR was restarted | Administrator-observed (Proxmox VM graphs) |
| First login | Root file system 46.94 GB; address `10.10.20.20`. The interactive administrator account name was mistyped during installation and kept; its credentials are stored outside the repository. | Administrator-observed |
| `apt full-upgrade` | Completed; no reboot required | Administrator-observed |
| Proxmox snapshot `pre-wazuh` of VM 201 | Taken before stage W2 | Administrator-observed |

### W2: Wazuh All-in-One

| Step | Result | Source |
| --- | --- | --- |
| Installation | Official assistant, `wazuh-install.sh -a` from `packages.wazuh.com/4.14/`, run over SSH from the laptop. Finished without errors ("Installation finished"). | Administrator-observed |
| Dashboard | `https://10.10.20.20` responds (HTTP 302 to the login page); administrator login works | Agent-verified (HTTPS check from WSL); administrator-observed (login) |
| Initial alerts | The Wazuh server reports alerts about itself immediately after installation | Administrator-observed |

**Credential handling incident.** The generated `admin` password was printed
in the installer summary and appeared in a screenshot shared with the agent.
The password was rotated with `wazuh-passwords-tool.sh`, but the replacement
was typed on the command line and appeared in a second screenshot. It was
rotated again by reading the password into a shell variable with `read -rs`,
so it was never displayed, and the shell history was cleared. Afterwards:

- `filebeat test output` reported `talk to server... OK` (TLS 1.2, certificate
  verification enabled), so alert forwarding works with the new credentials
  (administrator-observed).
- Dashboard login with the new password works, and both earlier passwords
  are invalid (administrator-observed).
- The two screenshots were deleted from the agent's local session storage
  (agent-verified). Copies remain in the local conversation transcript; they
  contain only invalid passwords.

Lesson: commands and summaries that print secrets need a deliberate
procedure, such as reading the secret into a variable and keeping it out of
screenshots and shell history.

### W3: Wazuh Agent on BALTHASAR

| Step | Result | Source |
| --- | --- | --- |
| Commands | Generated by the dashboard's "Deploy new agent" wizard (Linux DEB amd64, server `10.10.20.20`, name `balthasar`, group `default`); `sudo` removed for the Proxmox root shell. The agent `.deb` (4.14.11) was downloaded directly from `packages.wazuh.com`; **no Wazuh repository was added to the Proxmox host**, so the agent is never upgraded automatically. | Administrator-observed |
| First `dpkg -i` | Failed: dependency `lsb-release` was not installed, leaving the agent unconfigured and the service unable to start | Administrator-observed |
| Fix | `lsb-release` 12.1-1 installed from the Debian trixie repository with the `WAZUH_*` variables set, which completed the agent setup. `dpkg` status `ii wazuh-agent 4.14.11-1`; `ossec.conf` server address `10.10.20.20`. | Administrator-observed |
| Service | `systemctl is-active wazuh-agent` reports `active` | Administrator-observed |
| Dashboard | Endpoints: 1 agent, `balthasar`, Active, OS debian, group default | Administrator-observed |
| Configuration assessment | An SCA summary alert for `balthasar` appeared shortly after enrolment | Administrator-observed |

Network path: BALTHASAR (MGMT) to `10.10.20.20` on TCP 1514/1515 is permitted
by the existing LAN pass rule; no firewall change was required.

## Demonstration Scenarios and Acceptance Checks

| # | Objective | Scenario | Pass criteria |
| --- | --- | --- | --- |
| S1 | Monitoring | Repeated failed SSH logins to BALTHASAR from the laptop | Wazuh dashboard shows authentication-failure alerts for BALTHASAR |
| S2 | Monitoring | File integrity: a file in a monitored directory on BALTHASAR is changed | Wazuh shows the file-integrity event |
| S3 | Isolation | From Kali, scan the target (`10.10.66.20`) | Scan succeeds within PENTEST |
| S4 | Isolation | From Kali, attempt to reach `10.10.10.11`, `10.10.20.20`, `10.10.10.1` (web), and `1.1.1.1` | All attempts fail; MELCHIOR logs the blocks |
| S5 | Monitoring + Isolation | The blocked attempts from S4 | Visible in Wazuh (MELCHIOR syslog) or, as a fallback, in the OPNsense live log |
| S6 | Isolation | From INFRA (`wazuh`), attempt to reach MGMT and the household LAN | Blocked by rule F2a |

Results are recorded only after they are reproduced, and each is marked
administrator-observed or agent-verified.

### Scenario Results

| # | Date | Procedure | Observed result | Source | Outcome |
| --- | --- | --- | --- | --- | --- |
| S1 | 2026-12-04 | From WSL on the laptop (`10.10.10.160`, MGMT), eight SSH connection attempts to BALTHASAR as the nonexistent user `demo-attacker`, 12:45:05–12:45:13 UTC (04:45 Pacific). Each was refused (`Permission denied`). | Wazuh Threat Hunting, filter `agent.name:balthasar`: rule **5710** "sshd: Attempt to login using a non-existent user" (level 5) for each attempt, then rule **5712** "sshd: brute force trying to get access to the system" (level 10) at 04:45:11 | Agent-verified (attempts); administrator-observed (alerts) | **Pass** |
| S3 | 2026-12-05 | From Kali (`10.10.66.10`), `nmap -sV --top-ports 100 10.10.66.20` at 01:08 PST | Nmap 7.99: host up (0.98 ms), 18 open and 82 closed ports in 15.9 s, including vsftpd 2.3.4, OpenSSH 4.7p1, telnet, Samba 3.x, Apache 2.2.8, rlogin/rsh, NFS, ProFTPD 1.3.1, MySQL 5.0.51a, PostgreSQL 8.3, VNC, X11, and AJP13 | Administrator-observed (screenshot) | **Pass** |
| S4 | 2026-12-05 | From Kali, 01:11–01:13 PST: `ping -c 3 -W 2` to `10.10.10.11` (run twice), `10.10.20.20`, and `1.1.1.1`; `curl -k -m 5 https://10.10.10.1` | All pings 0 of 3 received; `curl` exit 28 (timeout after 5 s). OPNsense Live View, filtered on source `10.10.66.10`: interface PENTEST, action block, label "Default deny / state violation rule" for 6 ICMP to `10.10.10.11`, 3 ICMP to `10.10.20.20`, 3 ICMP to `1.1.1.1`, and 5 TCP to `10.10.10.1:443` (one connection, source port unchanged, SYN retransmissions). Kali's DNS queries to `10.10.66.1:53` are blocked the same way | Administrator-observed (screenshots) | **Pass** |
| S5 | 2026-12-05 | The S4 attempts, viewed in Wazuh Threat Hunting (`rule.id:87702`) and in `alerts.log` on `wazuh` | Rule 87702 (level 10, "Multiple pfSense firewall blocks events from same source") fired 5 times between 01:03 and 01:19 PST with `data.srcip` `10.10.66.10`, `data.action` block, `decoder.name` pf, interface `re0_vlan66`. `alerts.log` contains the blocked ICMP packets from Kali to `10.10.10.11` at 01:11:03 and 01:11:23; the blocks to `10.10.20.20`, `10.10.10.1:443`, and `1.1.1.1` appear in the firewall log but not in any Wazuh alert, because the default ruleset alerts only on repeated blocks from one source and Kali's DNS retries dominate those alerts | Administrator-observed (screenshots) | **Pass** (SIEM shows Kali's blocked attempts to the hypervisor; full set via the firewall-log fallback) |
| S6 | 2026-12-05 | From `wazuh` (`10.10.20.20`, INFRA), 01:26–01:28 PST: `ping -c 3 -W 2 10.10.10.11`; `curl -k -m 5` to `https://10.10.10.11:8006` and `https://10.10.10.1`; `ping` and `curl -m 5 http://` to the household router (address not recorded); control `ping -c 3 -W 2 1.1.1.1` | All internal attempts failed (pings 0 of 3; each `curl` exit 28). OPNsense Live View, filtered on source `10.10.20.20`: interface INFRA, action block, label "F2a: Block INFRA to private networks" for 3 ICMP to `10.10.10.11`, 5 TCP to `10.10.10.11:8006`, 5 TCP to `10.10.10.1:443`, 3 ICMP and 5 TCP (port 80) to the household router. Control: `1.1.1.1` 3 of 3 replies, about 9 ms (rule F2b) | Administrator-observed (screenshots) | **Pass** |
| S2 | 2026-12-05 | In the BALTHASAR root shell, `/etc/magi-s2-test.txt` was created (`MAGI S2 test`), appended to (`changed`), and deleted, at about 01:40–01:45 PST. FIM monitors `/etc` (`agent_control` lists BALTHASAR as agent 001, active). After each change, a scan was triggered on the manager with `agent_control -r -u 001` instead of waiting for the 12-hour schedule | Threat Hunting, `syscheck.path:"/etc/magi-s2-test.txt"`: rule **554** "File added to the system" (level 5) at 01:41:08; rule **550** "Integrity checksum changed" (level 7) at 01:43:30, 24 s after the change, with size 13 → 21 bytes and MD5, SHA-1, and SHA-256 before and after, mapped to MITRE ATT&CK T1565.001, NIST 800-53 SI-7, and PCI DSS 11.5; rule **553** "File deleted" (level 7) at 01:45:41. The sizes, MD5, and SHA-256 values in the 550 alert match a local recomputation of the same file contents | Administrator-observed (alerts); agent-verified (hash recomputation) | **Pass** |

## Order of Work and Approvals

Each stage is approved separately. Stages that change MELCHIOR require a
fresh configuration backup first.

| Stage | Work | Changes | Rollback |
| --- | --- | --- | --- |
| P | Review and approve this plan | Documentation only | — |
| F | MELCHIOR: alias, rules F1, F2a, F2b, F3 | MELCHIOR firewall | Disable or delete the new rules; restore the backup |
| W1 | Create the `wazuh` VM and install Ubuntu | Proxmox VM | Delete VM 201 |
| W2 | Install Wazuh with the installation assistant; record versions | Software inside VM 201 | Delete VM 201 |
| W3 | Wazuh agent on BALTHASAR | Package installation on the Proxmox host | Remove the agent package |
| W4 | MELCHIOR remote syslog to `10.10.20.20` | MELCHIOR logging setting | Remove the remote logging target |
| K | Create the `kali` VM from the ISO | Proxmox VM | Delete VM 661 |
| T | Import and create the `target` VM | Proxmox VM | Delete VM 662 |
| D | Run scenarios S1–S6 and record results | None (tests) | — |

Suggested order given the deadline: P, F, W1–W2, K, T, then W3–W4, then D.

## Decisions

The administrator accepted the agent's recommendations on 2026-12-03.

| Decision | Outcome | Reason |
| --- | --- | --- |
| Target image | **Metasploitable 2** | Purpose-built, offline, widely used for teaching. A Debian target would need temporary PENTEST Internet access. |
| Wazuh base operating system | **Ubuntu Server LTS plus the official installation assistant**, with the release confirmed against the current Wazuh support list at installation time | Best-documented installation path. The OVA requires conversion for Proxmox. |
| Rule F3 (MGMT → PENTEST block) | **Apply** | Matches `ip-vlan-plan.md`. Demonstrates that even MGMT cannot reach PENTEST. Kali and the target are operated through the Proxmox console. |
| Wazuh agent on the target (PENTEST → INFRA exception) | **Not added**; MELCHIOR syslog is used instead | Keeps PENTEST fully isolated, as `ip-vlan-plan.md` requires |

### Metasploitable 2 VM Settings

Metasploitable 2 is an old 32-bit Linux distribution. The VM uses older
emulated hardware, which it supports:

- Disk: imported VMware disk attached as **IDE** (not VirtIO).
- Network: **Intel E1000** adapter on `vmbr0`, VLAN tag 66.
- OS type: Linux 2.6 kernel; 1 vCPU; 1 GB RAM.
- Its built-in network configuration is changed from the console to the
  static address `10.10.66.20/24` (no gateway is required).
- The image's default credentials are publicly documented. They are not
  recorded in the repository, and the VM must never leave PENTEST.

## Open Items

- Whether OPNsense firewall logs are decoded by Wazuh without custom
  decoders.
- The Wazuh agent on BALTHASAR is installed from a downloaded package and
  must be updated manually. Its version must not exceed the Wazuh server's.
- `lsb-release` was added to BALTHASAR as an agent dependency.
- The `wazuh` VM advertises an upgrade to Ubuntu 26.04 LTS. It must not be
  upgraded until Wazuh lists 26.04 as supported.
- Detach the Ubuntu ISO from VM 201 (CD/DVD drive: no media).
- The QEMU guest agent installation in VM 201 was not confirmed.
- Review the initial SCA results for BALTHASAR.
- Rule F2a (INFRA blocked from RFC1918 destinations) is still to be tested
  (scenario S6). Rules F1a and F2b are shown to work by the installer mirror
  test, `apt`, and the Wazuh installation.
- Memory pressure with all three VMs running; possible Wazuh reduction to
  6 GB.
- F3 and the INFRA rules are IPv4 only. The existing "Default allow LAN IPv6
  to any" rule is unchanged. PENTEST and INFRA have no IPv6 addresses
  configured, so this has no current effect, but IPv6 handling should be
  reviewed before IPv6 is enabled on any internal VLAN.
- Moving from the broad MGMT allow rule to the least-privilege MGMT model in
  `ip-vlan-plan.md` (outside the scope of this issue).
- An Ansible read-only health check for the Automation objective (separate
  work item).
