# Demo VMs Plan (Issue #22)

This document plans the virtual machines and firewall rules that provide a
working demonstration of the MAGI **Monitoring** and **Isolation** objectives
on BALTHASAR.

## Document Status

**State: Planned.** Design decisions accepted by the administrator
(2026-12-03). No VMs, firewall rules, or software installations described here
have been performed. Each change
requires explicit administrator approval before it is made.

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
| MELCHIOR configuration backup taken before firewall changes | Required before stage F |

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

## Firewall Rules (MELCHIOR, Proposed)

Rules follow the default-deny matrix in `ip-vlan-plan.md`. Inter-VLAN
traffic not listed remains blocked by OPNsense's default deny.

**Alias (proposed):** `RFC1918` = `10.0.0.0/8`, `172.16.0.0/12`,
`192.168.0.0/16`. The alias also covers the ISP gateway LAN
(`192.168.1.0/24`), so INFRA cannot reach household devices.

| # | Interface | Action | Source | Destination | Port | Purpose |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | INFRA | Pass | INFRA net | INFRA address (`10.10.20.1`) | TCP/UDP 53, UDP 123 | DNS and NTP from MELCHIOR (`ip-vlan-plan.md`: non-MGMT VLANs may reach MELCHIOR for DHCP, DNS, NTP) |
| F2a | INFRA | Block | INFRA net | `RFC1918` | any | INFRA cannot initiate connections to other VLANs or the household LAN |
| F2b | INFRA | Pass | INFRA net | any | any | INFRA Internet access (package installation and updates) |
| — | PENTEST | (no pass rules) | — | — | — | PENTEST remains fully blocked by default deny. Kali and the target share the VLAN and talk directly through the bridge without passing MELCHIOR. |
| F3 | LAN (MGMT) | Block | LAN net | PENTEST net | any | Aligns the current broad MGMT allow rule with the plan ("MGMT → PENTEST: Deny, use Proxmox console"). Placed above the existing LAN pass rules. |

Order on the INFRA interface: F1, then F2a, then F2b (first match wins).

**Not needed:**

- **MGMT → INFRA** (dashboard on TCP 443, agent traffic on TCP 1514/1515):
  already permitted by the existing LAN pass rule. Return traffic is allowed
  by state tracking.
- **MELCHIOR → Wazuh syslog** (UDP 514): traffic originating from the
  firewall itself is permitted by OPNsense's default outbound policy.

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
- Memory pressure with all three VMs running; possible Wazuh reduction to
  6 GB.
- Moving from the broad MGMT allow rule to the least-privilege MGMT model in
  `ip-vlan-plan.md` (outside the scope of this issue).
- An Ansible read-only health check for the Automation objective (separate
  work item).
