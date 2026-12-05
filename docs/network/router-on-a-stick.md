# MELCHIOR and SG2210P Router-on-a-Stick Configuration

This document records the live configuration of MELCHIOR (OPNsense) and the
TP-Link Omada SG2210P that implements the MAGI VLAN design, the verification
of that configuration, and the procedure for connecting MAGI's Internet
uplink.

The target design is documented in
[`ip-vlan-plan.md`](ip-vlan-plan.md). MELCHIOR's installation is recorded in
[`melchior-opnsense-install.md`](melchior-opnsense-install.md).

Tracked in GitHub Issue #15 (Phase C: verification and documentation of
MELCHIOR, the SG2210P, VLANs, and network configuration).

## Document Status

**Draft.** Configuration was performed under Issue #15 before this document
existed and was not recorded at the time. This document records the live
state as it is verified. Nothing here is a change to the live systems.

Every result is labelled with one of these states:

| State | Meaning |
| --- | --- |
| **Administrator-observed** | Reported by the administrator from the device's web interface, console, or physical inspection. Not independently checked by an agent. |
| **Administrator-reported** | Recalled from earlier configuration work; not re-observed. |
| **Agent-verified** | Observed by an agent through a read-only check that the administrator approved before it ran. |
| **Planned** | Approved design that has not been implemented or verified. |
| **Not recorded** | Unknown, or not yet checked. |

## Prerequisites for Connectivity-Affecting Changes

`CLAUDE.md` requires all five before any change that can affect connectivity
or management access, including connecting the Internet uplink.

| # | Prerequisite | MELCHIOR | SG2210P |
| --- | --- | --- | --- |
| 1 | Verified current state | Partial (see [MELCHIOR](#melchior)) | Recorded 2026-12-03 (see [Recorded Switch State](#recorded-switch-state-2026-12-03-after-management-access-recovery)) |
| 2 | Configuration backup stored outside the repository | Done (C1a) | Done 2026-12-03 (C1b) |
| 3 | Console or out-of-band access | Administrator-reported: monitor and keyboard attached | No console port; out-of-band path is break-glass port 8 (VLAN 1, `192.168.0.1`) |
| 4 | Written runbook with rollback | Not started | Not started |
| 5 | Explicit approval | — | — |

## Configuration Backups

| Device | Result | State | Date |
| --- | --- | --- | --- |
| MELCHIOR | Configuration downloaded from the OPNsense web interface, encrypted, and stored outside both the project and wiki repositories | Administrator-observed | 2026-12-03 |
| SG2210P | Configuration exported from the switch web interface after C-SW1 was saved (replacing the earlier export taken via break-glass port 8) and stored outside both the project and wiki repositories; **not encrypted** (the switch offers no export encryption). Encryption deferred by the administrator (open item) | Administrator-reported | 2026-12-03 |

Backup files, their contents, and their passwords are never stored in the
repository.

## MELCHIOR

| Item | Observation | State |
| --- | --- | --- |
| OPNsense version | 26.7-amd64. Updated to **26.7.10p2** on 2026-12-04; see [NIC Stability Incident](#nic-stability-incident-and-driver-change-2026-12-04) | Administrator-observed, 2026-12-03 and 2026-12-04 |
| MGMT interface address | `10.10.10.1` answers ping and serves the web interface to MGMT | Agent-verified (ping from WSL and BALTHASAR), 2026-12-03 |
| DHCP on MGMT | Dnsmasq serves MGMT; its lease list contains only the administrator laptop (`10.10.10.160`). Kea has no leases. The plan allows either no DHCP on MGMT or a recovery pool at `.200–.209`; the live range was not recorded. | Administrator-observed, 2026-12-03 |
| ARP table | Entries for MELCHIOR, BALTHASAR, the laptop, and VLAN gateway addresses (which VLANs not recorded); no entry for the switch | Administrator-observed, 2026-12-03 |
| WAN / Internet | No Internet path. BALTHASAR's ping to `8.8.8.8` is answered with "Destination Host Unreachable" by `10.10.10.1`; SG2210P port 2 (planned ISP uplink) is empty. **Superseded later on 2026-12-03 by stage 5:** WAN connected, Internet reachable from MGMT | Administrator-observed, 2026-12-03 |
| Gateways, interface addresses (other than LAN), firewall rules, DNS resolver | Not recorded | — |

The repository's last record of MELCHIOR (end of Issue #14) shows only the
default LAN at `192.168.1.1/24` on `re0`. The live configuration has moved on
since then.

### Interface Assignments and VLAN Devices (C2, 2026-12-03)

Administrator-observed in the OPNsense web interface (Interfaces →
Assignments, Interfaces → Devices → VLAN). All VLAN devices have parent `re0`
and priority Best Effort (0). The parent MAC address is intentionally not
recorded.

| Identifier | Description | Device | VLAN tag |
| --- | --- | --- | --- |
| lan | LAN | `re0_vlan10` | 10 |
| opt1 | INFRA | `re0_vlan20` | 20 |
| opt2 | CLIENTS | `re0_vlan30` | 30 |
| opt3 | PENTEST | `re0_vlan66` | 66 |
| wan | WAN | `re0_vlan100` | 100 |

No interface is assigned to untagged `re0`, which matches the switch: untagged
traffic on port 1 lands in PARKING (VLAN 999).

**Outbound (Source) NAT:** mode "Automatic Source NAT rule generation".

**WAN interface (Interfaces → [WAN]):**

| Setting | Value |
| --- | --- |
| Enabled | Yes |
| Device | `re0_vlan100` |
| IPv4 Configuration Type | DHCP (Basic mode, no alias, no rejected lease sources) |
| IPv6 Configuration Type | None |
| Block private networks | Off (required for double NAT, because the ISP gateway LAN is private `192.168.1.0/24`) |
| Block bogon networks | On |
| MAC address, MTU, MSS | Default (empty) |

**Interface addresses (Interfaces → Overview):**

| Interface | Device | IPv4 |
| --- | --- | --- |
| LAN | `re0_vlan10` | `10.10.10.1/24` |
| INFRA | `re0_vlan20` | `10.10.20.1/24` |
| CLIENTS | `re0_vlan30` | `10.10.30.1/24` |
| PENTEST | `re0_vlan66` | `10.10.66.1/24` |
| WAN | `re0_vlan100` | None yet (DHCP; switch port 2 not connected) |

No interface uses `192.168.1.0/24`, so there is no overlap with the ISP
gateway LAN. The old default LAN address from Issue #14 is gone.

**Firewall interface rules (Firewall → Rules):** two user rules, both on LAN:
pass IPv4 and IPv6 from "LAN network" to any. INFRA, CLIENTS, PENTEST and WAN
have no pass rules, so OPNsense's default deny applies to traffic entering
them. Automatically generated rules were not expanded or recorded.

Consequence: once the WAN is connected, only MGMT (VLAN 10, including
BALTHASAR) can reach the Internet. INFRA, CLIENTS and PENTEST remain without
Internet access until rules are added under the firewall policy work.

**DHCP on VLAN 100:** in R2, the laptop on port 2 (untagged VLAN 100) received
no DHCP offer, so MELCHIOR does not serve DHCP on the WAN VLAN and will not act
as a rogue DHCP server on the ISP gateway LAN.

**Assessment:** MELCHIOR's WAN is already configured for the double NAT
design. Stage 4 (MELCHIOR WAN configuration) requires no change. The remaining
step to Internet access is stage 5 (connect the ISP gateway to switch port 2),
pending the interface address check and approval.

Firewall rules for INFRA and an MGMT-to-PENTEST block were added on
2026-12-04 under Issue #22 (`docs/virtualization/demo-vms-plan.md`).

### NIC Stability Incident and Driver Change (2026-12-04)

**Summary:** MELCHIOR's only network interface, a Realtek controller using
FreeBSD's built-in `re(4)` driver, repeatedly stopped responding under load
(`re0: watchdog timeout`), and on 2026-12-04 MELCHIOR froze completely.
OPNsense was updated to 26.7.10p2 and Realtek's vendor driver was installed
with the `os-realtek-re` plugin. No watchdog timeouts were logged afterwards
during the following heavy transfers.

All times are Pacific (UTC−8), as shown in the OPNsense logs.

**Symptoms before diagnosis:**

- Intermittent failures of `git push`, `gh`, and DNS from the administrator
  laptop on 2026-12-03 and 2026-12-04, and a generally slow connection.
- During the Ubuntu installation of the `wazuh` VM (Issue #22), the
  installer's update step stopped with no network traffic from about 02:37.

**Freeze (about 03:00–03:15):**

| Check | Result | Source |
| --- | --- | --- |
| Ping, web interface, and DNS of MELCHIOR (`10.10.10.1`) from the laptop | No response (100% loss; DNS and HTTPS timeouts) | Agent-verified (WSL) |
| SG2210P (`10.10.10.2`) and BALTHASAR (`10.10.10.11`) from the laptop | Reachable, so the laptop link, switch, and VLAN 10 were working | Agent-verified (WSL) |
| Laptop download speed | 1.7–6.7 kB/s with packet loss, as Windows fell back to its Wi-Fi route | Agent-verified (WSL) |
| MELCHIOR console | No video signal, no response to the keyboard | Administrator-observed |
| Switch port lights | Ports 1, 2, 3, and 5 lit. A link light does not show that the operating system is running. | Administrator-observed |

MELCHIOR was power-cycled by holding the power button (administrator
decision; the configuration is stored on ZFS) and booted normally at 03:15.
Afterwards ping, DNS (4–279 ms), and downloads (about 70 MB/s) were normal
(agent-verified).

**Diagnosis:** System → Log Files → General contained 15 `re0: watchdog
timeout` entries (administrator-observed). The first was on 2026-12-02 at
00:09, followed by three on 2026-12-03 and eleven on 2026-12-04. Seven of
these came between 02:23 and 02:37:44, about every two minutes, while the VM
installation was downloading packages. The 02:37:44 entry was the last before
the freeze. The boot log showed the stock driver: `RealTek 8168/8111
B/C/CP/D/DP/E/F/G PCIe Gigabit Ethernet`.

**Change R-RE1a (firmware update) and R-RE1 (vendor driver), approved by the
administrator:**

| Step | Result | Source |
| --- | --- | --- |
| Configuration backup (outside the repository) and ZFS snapshot `pre-realtek-re` | Taken | Administrator-observed |
| Install `os-realtek-re` | Refused: "Installation out of date. The update to opnsense-26.7.10p2 is required." Nothing was installed. | Administrator-observed |
| Firmware update | 104 packages, 336.4 MiB, including kernel, base, OpenSSL, OpenSSH, Unbound, and Suricata. Completed without a freeze; version 26.7.10p2 (updated 03:34:42); reboot at 03:35 | Administrator-observed |
| After the update | MELCHIOR, the `wazuh` VM, and the Internet reachable; rule F3 still blocks MGMT to PENTEST | Agent-verified (WSL) |
| Install `os-realtek-re` 1.0 (community plugin, tier 3, OPNsense repository) | Installed with its dependency `realtek-re-kmod` (version not recorded). The package's optional tuning settings were not applied. | Administrator-observed |
| Reboot and driver check | Boot at 03:40:17. `re0` attaches as `Realtek PCIe GbE Family Controller`, the vendor driver's name | Administrator-observed |
| After the reboot | All interfaces came up with their addresses; MELCHIOR, the VM, DNS, and the Internet reachable; F3 still blocks | Administrator-observed (boot log); agent-verified (WSL) |
| Load check | No new `watchdog` entries between 03:40 and about 04:30, a period that included the VM's `apt full-upgrade`, the Wazuh installation (over 1 GB of downloads), and the agent download | Administrator-observed |

**Rollback options (not needed):** boot the `pre-realtek-re` boot
environment from the console, or run `pkg remove os-realtek-re
realtek-re-kmod` from the console shell and reboot.

**Assessment:** the vendor driver removed the timeouts under the same kind
of load that previously produced one every few minutes. One hour of
observation does not prove long-term stability, so the `watchdog` search is
repeated before the demonstration. Realtek controllers are a known weak
point on FreeBSD; an Intel network interface would be the durable fix, but
MELCHIOR's Micro form factor offers no expansion slot for a standard card.

## SG2210P

### Reported Port Assignments

Administrator-reported from the Issue #15 work. They match the plan in
`ip-vlan-plan.md`. Not verified on the live switch.

| Port | Device | Mode | Untagged / PVID | Tagged |
| --- | --- | --- | --- | --- |
| 1 | MELCHIOR | Trunk | 999 | 10, 20, 30, 66, 100 |
| 2 | ISP gateway | Access | 100 | — |
| 3 | BALTHASAR | Hybrid | 10 | 20, 66 |
| 4 | CASPER | Hybrid | 10 | 20, 66 |
| 5 | DOGMA (temporarily the administrator laptop) | Access | 10 | — |
| 6 | ADAM | Access | 20 | — |
| 7 | LILITH | Access | 20 | — |
| 8 | Wi-Fi access point | Access | 30 | — |
| SFP 1–2 | Unused | — | — | — |

### Physical Inspection (2026-12-03)

Administrator-observed:

- Link lights on ports 1, 3, and 5 only. Ports 2, 4, 6, 7, 8 and both SFP
  slots are empty.
- The switch has no dedicated console port, so there is no out-of-band
  management path.
- The default management address on the label was not confirmed.

TP-Link's installation guide for the TL-SG2210P states that in standalone
mode the switch first requests an address by DHCP and otherwise uses the
default `192.168.0.1`; the default login is `admin` / `admin`. The default
management VLAN in standalone mode was not confirmed from TP-Link
documentation.

### Recorded Switch State (2026-12-03, after management access recovery)

Administrator-observed in the switch web interface (System → System Info).
Serial number and MAC address are intentionally not recorded.

| Item | Value |
| --- | --- |
| Hardware version | SG2210P 5.30 |
| Firmware version | 5.30.0 Build 20251203 Rel.69581 |
| System time | 2006-01-01 (clock not set; SNTP disabled) |
| Running time | About 10 minutes (consistent with the stage 0a power-cycle) |
| Link up | Ports 1, 3, 8 (laptop temporarily on port 8); SFP 9–10 down |
| Jumbo Frame / IGMP Snooping / SNMP / DHCP Relay | Disabled |
| Spanning Tree | Enabled |
| SNTP | Disabled |
| Management interface (L3 Features → Interface) | Single interface: VLAN1, mode DHCP, `192.168.0.1/255.255.255.0` (DHCP fallback address), status Up |

This confirms the lockout cause: the only management interface is on VLAN 1,
and no DHCP server answers on VLAN 1, so the switch uses its fallback address.
Ports moved to VLAN 10 (such as port 5) cannot reach it; port 8 (VLAN 1) can.

**802.1Q VLAN membership (L2 Features → VLAN → 802.1Q VLAN → VLAN Config):**
Administrator-observed in each VLAN's edit view (viewed without applying
changes).

| VLAN | Name | Untagged ports | Tagged ports |
| --- | --- | --- | --- |
| 1 | System-VLAN | 8 | — |
| 10 | MGMT | 3, 4, 5 | 1 |
| 20 | INFRA | 6, 7 | 1, 3, 4 |
| 30 | CLIENTS | — | 1 |
| 66 | PENTEST | — | 1, 3, 4 |
| 100 | WAN-TRANSIT | 2 | 1 |
| 999 | PARKING | 1, 9, 10 | — |

Port 1 (MELCHIOR trunk) carries VLANs 10, 20, 30, 66 and 100 tagged, and its
untagged traffic lands in the unused PARKING VLAN 999. Ports 3 and 4 (Proxmox
hosts) are untagged MGMT with INFRA and PENTEST tagged. This matches
`ip-vlan-plan.md`.

**Port configuration (Port Config tab):** Administrator-observed. Ingress
Checking is Enabled and Acceptable Frame Types is Admit All on every port. No
ports are in a LAG.

| Port | PVID |
| --- | --- |
| 1 | 999 |
| 2 | 100 |
| 3, 4, 5 | 10 |
| 6, 7 | 20 |
| 8 | 1 |
| 9, 10 (SFP) | 999 |

**Assessment:** the live VLAN membership and PVIDs already match the planned
stage 2 port layout, apart from port 8, which remains in VLAN 1 as the
break-glass port. The configuration is therefore not lost. The missing piece
is a management interface on VLAN 10. A full rebuild is not required, so
stage 0b is not needed and stages 1–2 reduce to verifying tagging and adding
a VLAN 10 management interface.

### Observed Forwarding

| Observation | State |
| --- | --- |
| Port 5 link light on; the laptop on port 5 receives a MGMT address from MELCHIOR | Administrator-observed, 2026-12-03 |
| BALTHASAR (port 3) reaches MELCHIOR's VLAN 10 address (`10.10.10.1`), and the laptop (port 5) reaches both | Agent-verified, 2026-12-03 |
| Port 2 is empty | Administrator-observed, 2026-12-03 |

The switch therefore forwards VLAN 10 between ports 1, 3, and 5, consistent
with the reported configuration for those ports. This does not verify the
configuration of any other port or VLAN, including VLAN 100.

### Management Interface Investigation (2026-12-03)

The plan places the switch's management interface at `10.10.10.2` in VLAN 10.
The switch did not respond there. All checks below were read-only and
approved before they ran.

| Check | Result | State |
| --- | --- | --- |
| HTTP to `10.10.10.2` from the laptop | Timed out | Administrator-observed |
| Ping and TCP 80, 443, 22, 23 to `10.10.10.2` from WSL | No answer | Agent-verified |
| Ping from BALTHASAR to `10.10.10.2` | "Destination Host Unreachable"; ARP for `10.10.10.2` failed | Agent-verified |
| Ping sweep of `10.10.10.0/24` from BALTHASAR, then its neighbor table | Only MELCHIOR (`.1`) and the laptop (`.160`) answered, besides BALTHASAR | Agent-verified |
| Vendor prefixes (OUI) of the responders | MELCHIOR and BALTHASAR: Dell; laptop USB adapter: Realtek. No TP-Link device. Full MAC addresses not recorded. | Agent-verified |
| IPv6 all-nodes probe on `vmbr0` from BALTHASAR | No responders at all (inconclusive; MELCHIOR did not answer either) | Agent-verified |
| DHCP leases on MELCHIOR (Dnsmasq, Kea) | No switch lease | Administrator-observed |
| MELCHIOR ARP table | No switch entry | Administrator-observed |

**Finding:** the switch forwards VLAN 10 traffic, but its management
interface does not answer at any IPv4 address in VLAN 10. The most likely
explanation (not confirmed) is that the management interface remains on
VLAN 1, at the TP-Link default address or a DHCP fallback. Under the reported
port assignments, no port carries VLAN 1 untagged, so the switch may not be
manageable in-band from any port.

Other explanations not yet excluded: a VLAN 10 management interface with an
IPv4 address outside `10.10.10.0/24`, or management through an Omada
controller.

**Side observation (unexplained):** one ping from WSL to `10.10.10.2` received
"Destination Net Unreachable" from a public ISP router, which suggests that at
least one packet left through the Wi-Fi/ISP path rather than Ethernet. This
did not occur for `10.10.10.1` or `10.10.10.11`. During R1, Windows likewise
reported TCP tests to an unreachable on-link address (`192.168.0.1`) on the
Wi-Fi interface. This is likely Windows falling back to the Wi-Fi default
route after a failed neighbor lookup, but it was not verified. Tests of
unreachable MGMT addresses from the laptop should therefore rely on the
Ethernet neighbor state rather than on TCP or ping results alone.

### Consequences

- The switch configuration backup (C1b) and the verification of the switch's
  live configuration (C3) cannot be done in-band.
- Connecting the Internet uplink to port 2 is blocked. The isolation of
  VLAN 100 to ports 1 and 2 cannot be verified, and an incorrect port 2
  configuration could join the ISP gateway LAN to a MAGI VLAN (for example,
  MELCHIOR's MGMT DHCP service answering on the household network).

## Management Access Recovery Plan (Proposed)

**Status: proposed, not approved.** Goal: reach the SG2210P management
interface without changing the switch, MELCHIOR, or any other MAGI device, so
that its configuration can be backed up (C1b) and recorded (C3).

Only the administrator laptop is changed, and every laptop change is
reversible. Wi-Fi remains the laptop's Internet path throughout. No reset,
no **Save Config**, and no switch or firewall setting is changed. Each step
runs only after approval.

### Hypotheses

| # | Hypothesis | How it is tested |
| --- | --- | --- |
| H1 | Management interface is in VLAN 10 but fell back to `192.168.0.1` (DHCP failed, for example because the switch booted before MELCHIOR) | R1 |
| H2 | Management interface is in VLAN 1 and some empty port is still an untagged VLAN 1 member | R2 |
| H3 | The switch is managed by an Omada controller or the Omada cloud | R0 |
| H4 | Management interface has another static address in some VLAN | R2 and R3 |

**R0 result (administrator-reported, 2026-12-03):** the switch runs in
standalone mode; no Omada controller, app, or cloud account was used. During
Issue #15 it was managed at the default address `192.168.0.1`; its management
address was not changed. H3 is excluded. The management VLAN in use was not
recorded. During that session the laptop was connected to port 5 with Wi-Fi
turned off, and the browser history shows the switch was reached at
`https://192.168.0.1`. Whether the configuration was saved (**Save Config**)
was not recorded.

Port 5 is now an access port in VLAN 10. The most likely sequence (inferred,
not confirmed) is that the switch was configured from port 5 while its
management interface remained in VLAN 1 at `192.168.0.1`, and that moving
port 5 into VLAN 10 removed the administrator's own management access.

### Steps

| Step | Action | Changes | Rollback |
| --- | --- | --- | --- |
| R0 | Administrator checks whether an Omada Software Controller, Omada app, or Omada cloud account was ever used with this switch | None | — |
| R1 | With the laptop on port 5, temporarily give the laptop's Ethernet adapter the static address `192.168.0.100/24` (no gateway) in place of its DHCP address, then test `192.168.0.1` (neighbor lookup, ping, TCP 80 and 443). Windows cannot keep a DHCP address and add a static one on the same adapter, so DHCP is disabled for the test. | Laptop only; does not overlap the ISP LAN (`192.168.1.0/24`). MGMT access from the laptop is lost during the test. | Remove the static address, re-enable DHCP, reset DNS servers, renew the lease, and confirm a `10.10.10.x` lease with gateway `10.10.10.1` |
| R1 result | **H1 excluded for port 5 (2026-12-03).** Baseline recorded first (agent, read-only): Ethernet DHCP enabled, `10.10.10.160/24`, gateway and DNS `10.10.10.1`, interface metric 25. With `192.168.0.100/24` active (state Preferred): ping to `192.168.0.1` failed (only a local "Destination host unreachable"); the Ethernet neighbor entry for `192.168.0.1` was `Unreachable`; TCP 80 and 443 failed but were reported on Wi-Fi, so they are not evidence about the switch. Rollback restored a DHCP lease of `10.10.10.160/24` with gateway `10.10.10.1` and DNS suffix `magi.home.arpa`; afterwards DHCP was Enabled, interface metric 25, address origin Dhcp, DNS server `10.10.10.1`, and no persistent `192.168.0.100` remained, matching the baseline. | Administrator-observed (test and rollback); baseline agent-verified | — |
| R2 | Move the laptop cable from port 5 to each empty port in turn (4, 6, 7, 8, then 2), returning to port 5 between ports. At each port, record the address the laptop receives (MAGI DHCP address, or a `169.254.x.x` address meaning no DHCP) and repeat the `192.168.0.1` test. This also verifies each port's live VLAN for C3. | Laptop cabling only. Port 2 is the planned ISP port; the ISP gateway is not connected. | Return the cable to port 5 |
| R2 results (in progress) | Administrator-observed, 2026-12-03, laptop DHCP enabled. **Port 4:** link up; DHCP lease `10.10.10.160` with gateway `10.10.10.1`, so port 4 is in VLAN 10 (matches the plan). **Port 6:** link up; DHCP renew timed out; self-assigned `169.254.x.x`, no gateway. **Port 7:** link up; same as port 6. **Port 8:** DHCP renew timed out (address not recorded). **Port 2:** DHCP renew timed out (address not recorded), so port 2 is not in any VLAN where MELCHIOR serves DHCP, consistent with VLAN 100 while the ISP gateway is disconnected. **Return to port 5:** lease `10.10.10.160` with gateway `10.10.10.1` restored. Ports 6, 7, and 8 are not in VLAN 10, and MELCHIOR does not answer DHCP on their VLANs; whether they are in VLANs 20 and 30 as planned or in VLAN 1 was not determined. | — | — |
| R3 | At any port where nothing is found, run a 60-second passive capture on the laptop's Ethernet adapter with Windows' built-in `pktmon` (administrator PowerShell) and look for frames from a TP-Link vendor prefix (ARP, DHCP, LLDP). Only IP addresses and vendor prefixes are reported. | None (passive capture) | Delete the capture file |
| R4 | If the management interface is found: log in read-only, export the configuration backup (C1b), and record the VLAN, port, PVID, and management settings (C3). Note whether the default password is still in use. | None on the switch | — |
| R5 | If not found: stop. All remaining options change MAGI devices and need their own runbook and approval. | — | — |

Excluded from this plan: a factory reset. It would erase the VLAN
configuration that currently carries VLAN 10 between MELCHIOR and BALTHASAR,
and there is no console port.

Moving the switch's management interface to `10.10.10.2` in VLAN 10 and
saving the switch configuration are switch changes. They are planned
separately, after R4, with a runbook and rollback.

## Runbook: Switch Recovery, Rebuild, and Internet Uplink (Proposed)

**Status: proposed, not approved.** Each stage requires explicit approval
before it starts. Stages are performed one step at a time, and each stage ends
with **Save Config** and a configuration backup stored outside the
repository.

TP-Link menu names below are approximate and may differ by firmware. The
administrator confirms each screen before changing anything.

### Decisions Required

| Decision | Recommendation | Administrator decision (2026-12-03) |
| --- | --- | --- |
| ISP gateway mode (deferred in `ip-vlan-plan.md`) | **Double NAT:** MELCHIOR is a DHCP client on the ISP gateway LAN; no ISP gateway settings change. IP passthrough is deferred. | No ISP gateway settings will change; double NAT explanation requested |
| Break-glass port during the rebuild | Port 8, left in VLAN 1 with the default management interface until stage 6 | Approved |
| MELCHIOR console access for stage 4 | Monitor and keyboard available at MELCHIOR (required by `CLAUDE.md`) | Administrator-reported: monitor and keyboard attached |

### Rules for the Whole Procedure

- Never change the port the laptop is managing from until the new management
  path has been tested from another port.
- **Save Config** and export a backup after every stage that passes its check.
- The laptop keeps Wi-Fi on for this session. Laptop address changes use the
  R1 procedure and its verified rollback.
- Stop at any unexpected result.

### Stage 0 — Regain Management Access

0a. **Power-cycle the switch.** Unplug the switch's power, wait 10 seconds,
reconnect, and wait about 2 minutes for it to boot. Unsaved configuration is
lost; saved configuration returns.

- Check: laptop on **port 8** with static `192.168.0.100/24` (R1.2
  procedure). If `https://192.168.0.1` answers, the switch returned to
  defaults: continue at stage 1. If not, the saved configuration returned:
  confirm port 5 still gets a `10.10.10.x` lease, then go to 0b.
- **Result (2026-12-03):**
  - Before: from WSL, MELCHIOR (`10.10.10.1`) and BALTHASAR (`10.10.10.11`) each answered 3/3 pings (agent-verified).
  - Power-cycle: performed by the administrator. Port lights 1, 3 and 5 returned (administrator-observed).
  - After: both hosts answered 3/3 pings again (agent-verified).
  - Conclusion: the VLAN 10 path through ports 1, 3 and 5 survived the reboot, so the VLAN configuration was saved.
  - Port 8 check (administrator-observed): the laptop was on port 8 with static `192.168.0.100/24` (address state Preferred). `ping 192.168.0.1` got 4/4 replies (TTL 64), and the Ethernet neighbor state for `192.168.0.1` was Reachable.
  - Inference: the switch's management interface still answers at `192.168.0.1` on VLAN 1, and port 8 is a VLAN 1 port. This supports the H2/lockout explanation. A factory reset (0b) is not needed.
  - Web login at `https://192.168.0.1` from port 8 succeeded (administrator-observed). **Management access recovered without a factory reset.** No switch settings were changed.

0b. **Factory reset (destructive, separate explicit approval).** With the
switch powered on, hold the Reset button until the system LED indicates a
reset (per TP-Link documentation), then wait for it to boot.

- Check: `https://192.168.0.1` answers from port 8 with the laptop at
  `192.168.0.100/24`.

Effect of stage 0: while the switch is at defaults, neither BALTHASAR nor the
laptop can reach MELCHIOR's VLAN 10 interface, so the OPNsense web interface
is unavailable from the network until stage 1 restores VLAN 10 on ports 1
and 5. MELCHIOR's own configuration (interfaces, addresses, VLANs, DHCP) is
stored on MELCHIOR and is not changed by a switch reset; its local console
remains available throughout. BALTHASAR runs no VMs. The ISP gateway is not
connected.

On first login after a reset, set a strong administrator password (not
recorded in the repository).

### C-SW1 — VLAN 10 Management Interface (Executed 2026-12-03)

Because the live VLAN and port configuration already matched the plan,
stages 1–2 below reduced to one approved change: add a VLAN 10 management
interface while keeping VLAN 1 on port 8 as break-glass.

| Step | Result | State |
| --- | --- | --- |
| Approval | Administrator approved C-SW1 | — |
| Add interface (from port 8 session at `192.168.0.1`) | L3 Features → Interface now lists VLAN10, Static, `10.10.10.2/255.255.255.0`, name MGMT, Up; VLAN1 (DHCP, `192.168.0.1`) unchanged. Not yet saved | Administrator-observed |
| Laptop rollback to DHCP, moved to port 5 | `10.10.10.160` Dhcp Preferred, gateway `10.10.10.1` | Administrator-observed |
| Reachability from WSL | `ping 10.10.10.2`: 3/3 replies; HTTPS status 200; HTTP status 200 | Agent-verified |
| Web login at `https://10.10.10.2` from port 5 | System Summary loaded. Running time about 34 minutes. System Info reports HTTP Server Disabled, Telnet Disabled, SSH Enabled, 802.1X Disabled | Administrator-observed |
| Save Config and backup | Configuration saved. A new backup was exported and replaced the pre-change backup (same location, outside both repositories, not encrypted). Rollback to the pre-change state is therefore by deleting the VLAN10 interface, not by restoring a backup | Administrator-reported |

Open question: System Info reports the HTTP server disabled, yet port 80
returned status 200 to an unauthenticated request. It may be a redirect or
landing page; this was not examined further. SSH being enabled on the switch
is noted for later hardening review.

### Stage 1 — Management on VLAN 10 First

Laptop stays on **port 8** (VLAN 1, `192.168.0.100/24`).

1. Create VLANs 10, 20, 30, 66, 100, and 999 (802.1Q VLAN configuration).
2. Port 1 (MELCHIOR): add as a **tagged** member of VLAN 10. Leave its other
   settings until stage 2.
3. Port 5: **untagged** member of VLAN 10, PVID 10, removed from VLAN 1.
4. Add a management interface on VLAN 10: static `10.10.10.2/24`, enabled.
   Add a default route to `10.10.10.1` if the firmware supports it.
5. **Save Config.** Export a backup.

Check: roll the laptop back to DHCP (R1 rollback), move it to **port 5**,
confirm a `10.10.10.x` lease with gateway `10.10.10.1` (proves the VLAN 10
trunk to MELCHIOR), and confirm `https://10.10.10.2` loads. Export a backup
from `10.10.10.2`.

Rollback: port 8 still reaches the default management interface at
`192.168.0.1`.

### Stage 2 — VLANs and Ports

Managed from **port 5** at `10.10.10.2`.

| Port | Untagged / PVID | Tagged | Remove from VLAN 1 |
| --- | --- | --- | --- |
| 1 | 999 | 10, 20, 30, 66, 100 | Yes |
| 2 | 100 | — | Yes |
| 3 | 10 | 20, 66 | Yes |
| 4 | 10 | 20, 66 | Yes |
| 6, 7 | 20 | — | Yes |
| 8 | VLAN 1 (break-glass) | — | No |
| SFP 1–2 | 999; administratively disabled | — | Yes |

VLAN 100 must have exactly two members: port 1 (tagged) and port 2
(untagged). **Save Config.** Export a backup.

Check: BALTHASAR reaches `10.10.10.1` (agent, read-only); laptop on port 4
gets a `10.10.10.x` lease; laptop on port 2 gets no DHCP lease.

Rollback: restore the stage 1 backup, or manage through port 8.

### Stage 3 — MELCHIOR Read-Only Record (C2)

From port 5, record without changing anything: interface assignments, VLAN
interfaces, whether a WAN interface exists on `re0` VLAN 100, gateways,
outbound NAT mode, firewall rules on MGMT, DHCP services per VLAN, the DNS
resolver, and whether any interface still uses `192.168.1.1/24`. Export a
fresh MELCHIOR backup.

### Stage 4 — MELCHIOR WAN (requires console access and approval)

Based on stage 3, a short MELCHIOR-specific procedure is written for
approval. Expected content:

- WAN interface on `re0` VLAN 100, IPv4 by DHCP.
- No interface on `192.168.1.0/24` other than the WAN.
- Outbound NAT in automatic mode, covering the internal VLAN subnets.
- A firewall rule allowing MGMT to the Internet (per `ip-vlan-plan.md`).
- Back up MELCHIOR after the change.

Rollback: restore the stage 3 MELCHIOR backup from the web interface or
console.

### Stage 5 — Connect the ISP Gateway

Connect a LAN port of the ISP gateway to switch **port 2**.

Checks:

- MELCHIOR's WAN receives a `192.168.1.x` address with gateway
  `192.168.1.254`.
- From BALTHASAR (agent, read-only): ping `8.8.8.8`, resolve
  `deb.debian.org`, and fetch its HTTPS headers; `timedatectl` shows the
  clock synchronized.
- No MAGI DHCP lease appears on the household network (no `10.10.x.x`
  addresses offered on the ISP gateway LAN).
- Recheck the laptop's Internet path (Issue #19, step 6).

Rollback: unplug port 2. MAGI returns to its isolated state immediately.

**Result (2026-12-03):**

| Check | Result | State |
| --- | --- | --- |
| Approval | Administrator approved stage 5 and the read-only BALTHASAR checks | — |
| Cable | ISP gateway LAN port connected to switch port 2; port 2 link light on | Administrator-observed |
| MELCHIOR WAN | Interfaces → Overview: WAN (`re0_vlan100`, DHCP) `192.168.1.135/24`, gateway `192.168.1.254`, default route present. Stage 4 required no change | Administrator-observed |
| BALTHASAR Internet (SSH as `magi-ansible`, read-only) | `ping 1.1.1.1`: 3/3 replies, about 5 ms | Agent-verified |
| BALTHASAR DNS | `/etc/resolv.conf`: nameserver `10.10.10.1`, search `magi.home.arpa`; `getent hosts deb.debian.org` resolved (an IPv6 record was returned first) | Agent-verified |
| BALTHASAR HTTPS | `curl -sI https://deb.debian.org/`: `HTTP/2 200` (over IPv4; MAGI has no IPv6 WAN) | Agent-verified |
| BALTHASAR time | `timedatectl`: `NTP=yes`, `NTPSynchronized=yes`; UTC time correct | Agent-verified |
| No MAGI DHCP on the ISP gateway LAN | Supported by R2 (no DHCP offer on port 2 before the uplink was connected); not re-tested from the household side | Inferred |
| Laptop Internet path recheck (Issue #19, step 6) | Not re-run | — |

**MAGI has Internet access through double NAT.** Only MGMT (VLAN 10) is
permitted outbound by the current firewall rules.

### Stage 6 — Retire the Break-Glass Port

From port 5 at `10.10.10.2`: move port 8 to untagged VLAN 30 (PVID 30) and
remove it from VLAN 1; disable or remove the VLAN 1 management interface if
the firmware allows. **Save Config.** Export the final backup.

Check: `https://10.10.10.2` still loads from port 5; `192.168.0.1` no longer
answers from port 8.

### Stage 7 — Document

Record the final switch and MELCHIOR configuration, every stage's results,
and the evidence in this document; update `ip-vlan-plan.md` for the
break-glass and save-after-each-stage practice; update the inventory,
`CLAUDE.md` systems table, and `AGENT-LOG.md`.

## Open Items

- Resolved 2026-12-03: the switch was managed from port 5 at `192.168.0.1`
  in standalone mode; its management interface is VLAN 1 (DHCP with
  fallback `192.168.0.1`), reachable from break-glass port 8.
- Encrypt the SG2210P configuration backup (for example, a 7-Zip AES-256
  archive) and delete the plaintext copy. Deferred by the administrator.
- The SG2210P has no console port, so its recovery depends on in-band access
  through break-glass port 8.
- SG2210P clock is unset (2006) and SNTP is disabled; this needs a default
  gateway or static route on the switch (later step).
- MELCHIOR interface assignments, VLAN interfaces, WAN configuration,
  outbound NAT mode, firewall rules, and DNS resolver (C2).
- MELCHIOR console access (monitor and keyboard) for recovery.
- Whether any MELCHIOR interface still uses `192.168.1.1/24`, which would
  overlap the ISP gateway LAN (`192.168.1.0/24`) once the uplink is connected.
- Reconciling the live MGMT DHCP range with the plan.
- MELCHIOR NIC stability: repeat the `re0: watchdog timeout` log search
  before the demonstration; record the installed `realtek-re-kmod` version.
  OPNsense updates are no longer at the installed 26.7 baseline, and plugins
  require the system to be current.
