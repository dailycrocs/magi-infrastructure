# BALTHASAR Proxmox VE Installation and Baseline Verification

This document records the Proxmox VE installation on BALTHASAR, the primary
MAGI virtualization host, and the read-only verification of its baseline
access and storage before automation begins.

The hardware is documented in
[`inventory.md`](../hardware/inventory.md). The target network design is
documented in [`ip-vlan-plan.md`](../network/ip-vlan-plan.md).

Tracked in GitHub Issue #19.

## Document Status

**Draft.** Proxmox VE was installed by the administrator, and the
administrator completed a first set of baseline checks on 2026-12-03. An agent
then verified reachability, the web service, and the SSH host key from WSL
(read-only, no login).

Every result in this document is labelled with one of these states:

| State | Meaning |
| --- | --- |
| **Administrator-observed** | Reported by the administrator from the physical console, the Proxmox web interface or shell, or the administrator workstation. Not independently checked by an agent. |
| **Agent-verified** | Observed by an agent through a read-only check that the administrator approved before it ran. The check and its date are recorded. |
| **Planned** | Approved design that has not been implemented or verified. |
| **Not recorded** | Unknown, or not yet checked. |

Do not move an item to a stronger state without the corresponding evidence.

## Administrator-Observed Results

Reported by the administrator on 2026-12-03.

### Installation and Identity

| Item | Observation |
| --- | --- |
| Proxmox VE version | 9.3.1 |
| Installation target | 250 GB SATA SSD |
| Root file system | ext4 |
| Hostname | `balthasar`; FQDN `balthasar.magi.home.arpa` (see [Open Items](#open-items)) |
| DNS search domain | `magi.home.arpa` |
| Time zone | `America/Los_Angeles` |

### Network

| Item | Observation |
| --- | --- |
| Management address | `10.10.10.11/24` |
| Physical interface | `nic0`, state UP |
| Linux bridge | `vmbr0`, active, bridged to `nic0` |
| Gateway | `10.10.10.1` (MELCHIOR) |
| Configured DNS server | `10.10.10.1` (MELCHIOR) |
| Physical connection | Ethernet to the SG2210P (administrator-reported as port 3; live port configuration not checked) |
| Ping to MELCHIOR `10.10.10.1` (console) | 4 transmitted, 4 received, 0% packet loss |
| Ping to `8.8.8.8` | Failed: 100% packet loss, "Destination Host Unreachable" returned by `10.10.10.1` |
| SG2210P port 2 (planned ISP uplink) | Empty. MAGI's intended Internet uplink is not connected. |

### Storage

| Item | Observation |
| --- | --- |
| Disks detected | SATA SSD and M.2 NVMe SSD both detected |
| SMART health | Passed on both drives |
| SATA LVM-thin storage | Present and active in Proxmox |
| NVMe | Old volume group `pve-OLD-907B2336` and its thin pool remain present and unchanged |

Sizes of the thin pool and volume groups were not recorded.

The NVMe has **not** been approved for wiping or reconfiguration. It must not
be modified until a separate, explicit approval is given.

### Access

| Item | Observation |
| --- | --- |
| Proxmox web interface | Reachable at `https://10.10.10.11:8006`; root login succeeded |
| SSH service | TCP port 22 reachable from Windows PowerShell on the administrator workstation |
| SSH host key | ED25519 host key fingerprint seen from the workstation matched the fingerprint shown in the Proxmox shell. The fingerprint is not recorded in this document. |
| Root SSH password authentication | Succeeded from Windows PowerShell (see [Findings](#findings)) |

### Time

| Item | Observation |
| --- | --- |
| NTP service | Active |
| Clock synchronization | Not synchronized (consistent with the missing Internet uplink; not confirmed as the cause) |

## Agent-Verified Results

Read-only checks run by an agent from WSL on the administrator workstation,
each approved by the administrator before it ran. No login to BALTHASAR was
attempted. Details are in the workstation connectivity results (steps 4–5c).

| Check | Result | Date | Method |
| --- | --- | --- | --- |
| WSL networking | NAT mode; MGMT reached through Windows | 2026-12-03 | `wslinfo --networking-mode`, `ip -4 route` |
| Reachability | 4/4 replies, 0% loss, about 2 ms average | 2026-12-03 | `ping -c 4 10.10.10.11` |
| Web interface | HTTP 200 on `https://10.10.10.11:8006/` (no login) | 2026-12-03 | `curl -k` status-code request |
| SSH service and host key | SSH answers; ED25519 fingerprint matches the one shown in the Proxmox shell (comparison administrator-confirmed) | 2026-12-03 | `ssh-keyscan` and `ssh-keygen -lf` |
| Key-based SSH as `magi-ansible` | Login with the `magi_ed25519` key only (no password fallback, pinned host key) succeeded; account has no additional groups; FQDN `balthasar.magi.home.arpa`; kernel `7.0.14-30-pve` | 2026-12-03 | Read-only `ssh ... 'id; hostname -f; uname -r'`; see [`automation-account-review.md`](../security/automation-account-review.md) |

### Unplanned Power Loss (2026-12-03)

BALTHASAR was accidentally powered off and powered back on
(administrator-reported). Read-only checks were then run as `magi-ansible`
over key-only SSH, with approval:

| Check | Result |
| --- | --- |
| SSH access | Key-only login as `magi-ansible` succeeded; pinned host key accepted |
| Boot | Booted 2026-12-03 10:13 PST; `last -x` records the previous boot as ending in `crash` (an unclean shutdown, consistent with the power loss) |
| System state | `systemctl is-system-running`: `running`; no failed units |
| Proxmox and core services | `pve-cluster`, `pvedaemon`, `pveproxy`, `pvestatd`, `pve-firewall`, `pvescheduler`, `sshd`, `chrony`, `lvm2-monitor` all active |
| SATA layout | 232.9 GB disk: EFI 1 GB (`/boot/efi`), `pve` volume group with `swap` 8 GB, `root` 67.7 GB ext4 (`/`, 7% used), and thin pool `data` 136.5 GB |
| NVMe layout | 238.5 GB disk: old `pve-OLD-907B2336` volume group with `swap`, `root` 69.4 GB, and thin pool `data` 141.2 GB; not mounted or in use |
| Root file system errors | ext4 `errors_count` 0 |
| Network | `vmbr0` up at `10.10.10.11/24`; default route via `10.10.10.1` |
| Time | Local time plausible (PST); clock not synchronized; NTP service active |

Not checked (requires root): SMART health after the power loss, thin pool
data and metadata usage (`lvs`), Proxmox storage status (`pvesm status`), and
errors logged during the previous boot (`journalctl -b -1 -p err`).

### Package Update and Reboot (2026-12-03)

Approved by the administrator after the repository change (see
[Not Recorded / Pending](#not-recorded--pending)).

| Step | Result | State |
| --- | --- | --- |
| Refresh (`apt update` from the web interface) | Task OK. 25 updates were listed: 7 Debian (including OpenSSL 3.5.9 → 3.5.10 and the `passwd`/`login.defs`/`uidmap` group) and 18 Proxmox (including kernel 7.0.14-30 → 7.0.14-32, `pve-firmware`, and `pve-cluster`/`libpve-*` 9.1.17 → 9.1.18) | Administrator-observed |
| Upgrade (web interface Upgrade, `apt-get dist-upgrade`) | Completed with "Your System is up-to-date". The initramfs was generated for `7.0.14-32-pve`. "No /etc/kernel/proxmox-boot-uuids found, skipping ESP sync" (expected for a GRUB-booted ext4 install). No configuration-file prompts | Administrator-observed |
| Pre-reboot check | `dpkg --audit` clean; `/boot` contains `vmlinuz-7.0.14-30-pve` and `vmlinuz-7.0.14-32-pve`; 0 failed units | Agent-verified |
| Reboot (web interface) | Returned to the console login screen; the monitor was attached at BALTHASAR | Administrator-observed |
| Post-reboot check | Running kernel `7.0.14-32-pve`; `pve-manager/9.3.1`; system state `running`; no failed units; `pveproxy`, `pvedaemon`, `pve-cluster`, `pvestatd` active; `NTPSynchronized=yes`; `ping 1.1.1.1` succeeded; web interface HTTP 200 from WSL | Agent-verified |

The previous kernel (`7.0.14-30-pve`) remains installed as a boot fallback.

## Planned Configuration

Approved (Planned) storage design from `CLAUDE.md`:

- Proxmox VE installed on the 250 GB SATA SSD using ext4 with LVM-thin.
  *(Installation and an active SATA LVM-thin storage are
  administrator-observed.)*
- The 256 GB M.2 SSD reserved for virtual machine and container storage.
  *(Not implemented: the NVMe still holds the old volume group.)*

Planned network placement from `ip-vlan-plan.md`:

- Management address `10.10.10.11` in VLAN 10 (MGMT). *(Address
  administrator-observed; VLAN membership not checked.)*
- SG2210P port 3: hybrid, untagged/PVID 10, tagged 20 and 66. *(Not checked
  on the live switch.)*
- `vmbr0` VLAN-aware; every VM interface carries an explicit VLAN tag.
  *(Whether `vmbr0` is VLAN-aware was not recorded.)*

Policy: automatic upgrades must not be configured on this host.

## Findings

These are observations and recommendations. None of them has been acted on.

1. **No Internet path for MAGI.** SG2210P port 2 is empty, so MELCHIOR has no
   WAN uplink. BALTHASAR cannot reach the Internet, resolve external names,
   synchronize time, or reach package repositories. Connecting the uplink is
   a connectivity-affecting change to MELCHIOR and the SG2210P and is
   handled under Phase C, after its prerequisites (verified state,
   configuration backup, console access, runbook, approval).
2. **DHCP is active on MGMT.** The administrator workstation received
   `10.10.10.160/24` on switch port 5, with gateway `10.10.10.1`. The plan
   allows either no DHCP on MGMT or a small recovery pool at `.200–.209`.
   The live DHCP range is outside that pool. MELCHIOR's MGMT DHCP
   configuration should be recorded and reconciled under Phase C.
3. **Root SSH password authentication is enabled.** This is the Proxmox
   default. The intended model is key-based access with the dedicated
   `magi_ed25519` key. Restricting password authentication is a change to
   SSH configuration and requires a plan, a confirmed alternative access path
   (key login and console), and approval. Until then, root password SSH
   remains an interim access method.
4. **Workstation route selection.** Both interfaces supply a default route,
   and Ethernet (MGMT) has the lower interface metric (25 versus 30). With
   MAGI disconnected from the ISP uplink, Windows nevertheless sent new
   Internet connections through Wi-Fi (step 6). The reason was not
   determined. After MAGI's uplink was connected (Issue #15), Windows
   switched new Internet connections to Ethernet through `10.10.10.1`
   (step 6a), consistent with the lower metric. Wi-Fi remains available as a
   fallback. See
   [Administrator Workstation Connectivity](#administrator-workstation-connectivity).
5. **Clock not synchronized.** (Resolved by the uplink: after Issue #15
   stage 5, `timedatectl` reports `NTPSynchronized=yes`.) Expected without
   Internet access, but the
   BIOS/RTC (CMOS battery) warning from the hardware inventory has not been
   rechecked. Both should be confirmed once the uplink exists.

## Not Recorded / Pending

| Item | Notes |
| --- | --- |
| Agent SSH access from WSL | Done: key-based login as `magi-ansible` agent-verified (see [Agent-Verified Results](#agent-verified-results)) |
| Dedicated automation credentials | Done: security review approved and interim model implemented (see [`automation-account-review.md`](../security/automation-account-review.md)). Moving to `sudo` with a password is deferred until the uplink exists. |
| Internet and package repository access | Done 2026-12-03 after the Issue #15 uplink: `ping 1.1.1.1` and HTTPS to `deb.debian.org` succeeded (agent-verified) |
| DNS resolution | Done 2026-12-03: `deb.debian.org` resolved through `10.10.10.1` (agent-verified) |
| Time synchronization | Done 2026-12-03: `NTPSynchronized=yes` (agent-verified) |
| BIOS/RTC (CMOS battery) | Not rechecked since the inventory flagged it |
| NVMe reconfiguration | Pending a destructive-operation approval and procedure |
| Thin pool and volume group sizes | Not recorded |
| `vmbr0` VLAN awareness | Agent-verified 2026-12-03 (read-only): **not VLAN-aware**. `/etc/network/interfaces` defines `vmbr0` static `10.10.10.11/24`, gateway `10.10.10.1`, `bridge-ports nic0`, `bridge-stp off`, `bridge-fd 0`, with no `bridge-vlan-aware` line; `/sys/class/net/vmbr0/bridge/vlan_filtering` is `0`. A second interface `nic1` is defined as `inet manual` and is unused; its hardware was not identified. VMs on INFRA (20) and PENTEST (66) require VLAN awareness (a host networking change needing approval). **Changed 2026-12-03 (C-BAL1, approved):** the administrator copied the file to `/etc/network/interfaces.pre-vlan-aware`, enabled **VLAN aware** on `vmbr0` in the web interface (System → Network), reviewed the pending diff, and applied it. The diff added `bridge-vlan-aware yes` and `bridge-vids 2-4094`, plus an automatically detected `iface wlp2s0 inet manual` (the Wi-Fi adapter, not autostarted, no address). Agent-verified afterwards: `vlan_filtering` is `1`; the `vmbr0` stanza contains both lines; the backup file exists; `vmbr0` keeps `10.10.10.11/24` with the default route via `10.10.10.1`; `ping 1.1.1.1` succeeds; 0 failed units; web interface HTTP 200. Rollback: `cp /etc/network/interfaces.pre-vlan-aware /etc/network/interfaces && ifreload -a` from the console. |
| Package repositories configured | Recorded 2026-12-03 (agent-verified, read-only): installer defaults. `pve-enterprise.sources` (Proxmox VE enterprise, `trixie`) and `ceph.sources` (Ceph Tentacle enterprise) are enabled; `debian.sources` lists Debian `trixie`, `trixie-updates`, and `trixie-security` (main, contrib, non-free-firmware). No `pve-no-subscription` repository is configured, and there is no `/etc/apt/sources.list`. Without a subscription, the enterprise repositories will fail with an authentication error on `apt update`. **Changed 2026-12-03 (administrator, approved):** in the Proxmox web interface (Updates → Repositories), the PVE and Ceph enterprise repositories were disabled and the `pve-no-subscription` repository was added (`proxmox.sources`, `http://download.proxmox.com/debian/pve`). The status shows "You get updates for Proxmox VE" with the expected non-production warning (administrator-observed). The files show `Enabled: false` on both enterprise sources (agent-verified). No `apt update` or upgrade has been run. |
| Automatic upgrade status | Agent-verified 2026-12-03: the `unattended-upgrades` package is not installed and no `APT::Periodic` settings exist in `/etc/apt/apt.conf.d/`. The Debian `apt-daily.timer` and `apt-daily-upgrade.timer` units are enabled, but without those settings they do not download or install upgrades. No automatic upgrades are configured. Proxmox's own daily update-check service (which refreshes package lists but does not install packages) was not checked. |
| SG2210P live port and VLAN configuration | Administrator-reported from the Issue #15 work: port 3, untagged/PVID 10, tagged 20 and 66 (matches the plan). Live configuration not checked (Phase C). |
| Configuration backup | Not recorded |

## Administrator Workstation Connectivity

The administrator's laptop (Windows with WSL Ubuntu) is the temporary
management and Ansible control workstation.

**Intended configuration:** Wi-Fi for Internet access and Ethernet for MAGI
management access, at the same time.

**Current state (2026-12-03):** The intended configuration works without any
change to Windows or WSL networking. Ethernet is connected to SG2210P port 5
(MGMT) and Wi-Fi to the ISP gateway. Management access to BALTHASAR works
from Windows (administrator-observed) and from WSL (agent-verified). New
Internet connections use Wi-Fi (administrator-observed).

This behavior should be rechecked after MAGI's Internet uplink is connected.
Once MELCHIOR can route to the Internet, Windows may begin sending Internet
traffic through the Ethernet (MGMT) default route instead of Wi-Fi.

The existing configuration is tested before any change to Windows or WSL
networking. Each step is performed one at a time and recorded only after the
administrator confirms the result.

| Step | Purpose | Performed by | Changes state? |
| --- | --- | --- | --- |
| 1. Identify the SG2210P port for the laptop and confirm its live VLAN | Make sure the laptop lands in MGMT without displacing another device | Administrator | No |
| 1a. Record the current working laptop network configuration (IPv4 addresses, default routes, adapters) | Known-good baseline to restore; shows how Windows selects the default route | Administrator | No |
| 2. Confirm Wi-Fi Internet access with Ethernet unplugged | Establish the Internet path independently | Administrator | No |
| 3. Connect Ethernet to SG2210P port 5; record the address and default routes; ping MELCHIOR and BALTHASAR | Confirm that the laptop lands in MGMT and can reach the management network | Administrator | Workstation cabling only |
| 4. Record the WSL networking mode and WSL routes with `wslinfo --networking-mode` and `ip route` | Determine whether WSL can reach `10.10.10.0/24` through Windows | Agent, with approval | No |
| 5. From WSL: ping `10.10.10.1` and `10.10.10.11` | Confirm management reachability from WSL | Agent, with approval | No |
| 6. Confirm which interface carries Internet traffic | Confirm that management access does not break the Internet path | Administrator or agent, with approval | No |

`ipconfig /all` is avoided because it prints MAC addresses. Do not paste MAC
addresses, public IP addresses, or Wi-Fi network names into the repository.

If Internet traffic is found to use the Ethernet (MGMT) default route, the
expected remedy is to stop Ethernet from supplying a default route (for
example, a static Ethernet address with no gateway, or a higher Ethernet
interface metric). That is a workstation configuration change and will be
proposed separately before it is made.

| Step | Result | State | Date |
| --- | --- | --- | --- |
| 1 | Previously established port plan reported by the administrator; port 5 proposed for the laptop. Live switch configuration not checked. | Administrator-reported | 2026-12-03 |
| 1a | Ethernet (USB 1 GbE adapter) up at 1 Gbps; Wi-Fi (Wi-Fi 6E) up; WSL virtual adapter up at `172.28.0.1/20`. Ethernet and Wi-Fi both connected to the ISP gateway LAN `192.168.1.0/24` by DHCP, each with default gateway `192.168.1.254`. Default route metrics: Ethernet route 0 / interface 25; Wi-Fi route 0 / interface 30. Windows prefers Ethernet for IPv4 default routing. No changes made. | Administrator-observed | 2026-12-03 |
| 2 | With Ethernet unplugged, Wi-Fi was the only IPv4 default route (via `192.168.1.254`). An HTTPS request to GitHub returned HTTP 200, and the Claude Code session continued over Wi-Fi. Single test; longer-term Wi-Fi reliability and the earlier browser problems not assessed. | Administrator-observed | 2026-12-03 |
| 3 | Port 5 link light on. Ethernet received `10.10.10.160/24` by DHCP with gateway `10.10.10.1` (route metric 0, interface metric 25). Wi-Fi default route via `192.168.1.254` remained (route metric 0, interface metric 30). Ping from Windows to BALTHASAR: 4/4, 0% loss, about 1 ms average. The Claude Code session remained responsive with both interfaces connected; the Internet traffic path was not verified. | Administrator-observed | 2026-12-03 |
| 4 | `wslinfo --networking-mode` returned `nat`. WSL `eth0` is `172.28.1.194/20`, with its only default route via `172.28.0.1` (the Windows host's WSL virtual adapter). No direct route to `10.10.10.0/24`; MGMT traffic from WSL depends on Windows routing it through the Ethernet interface. Reachability of MGMT from WSL not yet tested (step 5). | Agent-verified (read-only, approved) | 2026-12-03 |
| 5a | `ping -c 4 10.10.10.11` from WSL: 4 transmitted, 4 received, 0% packet loss; RTT min/avg/max 1.875/2.086/2.329 ms; TTL 63. TTL 63 is consistent with one routing hop (the Windows NAT host) in front of a Linux host's default TTL of 64, i.e. BALTHASAR reached directly over the MGMT subnet rather than through MELCHIOR. | Agent-verified (read-only, approved) | 2026-12-03 |
| 5b | `curl -k -s -o /dev/null -w '%{http_code}\n' --max-time 10 https://10.10.10.11:8006/` from WSL returned HTTP `200`. The Proxmox web service answers from WSL. Certificate validation was skipped (`-k`, self-signed certificate); no login was attempted. | Agent-verified (read-only, approved) | 2026-12-03 |
| 5c | `ssh-keyscan -T 10 -t ed25519 10.10.10.11 \| ssh-keygen -lf -` from WSL returned a 256-bit ED25519 host key fingerprint. The SSH service answers from WSL. No login was attempted and `known_hosts` was not modified. The fingerprint is not recorded here. The administrator compared it with the fingerprint shown in the Proxmox shell and confirmed that they match. | Agent-verified (read-only, approved); match administrator-confirmed | 2026-12-03 |
| 6 | With Ethernet connected to SG2210P port 5 and MAGI disconnected from the ISP uplink: `Find-NetRoute -RemoteIPAddress 8.8.8.8` selected Wi-Fi (source `192.168.1.249`, next hop `192.168.1.254`, interface metric 30). `Test-NetConnection github.com -Port 443` used Wi-Fi (source `192.168.1.249`) and succeeded. New Internet connections use Wi-Fi while management traffic to `10.10.10.0/24` uses Ethernet. Why Windows selected Wi-Fi despite the lower Ethernet interface metric was not determined. | Administrator-observed | 2026-12-03 |
| 6a | Recheck after the ISP gateway was connected to SG2210P port 2 (Issue #15): `Find-NetRoute -RemoteIPAddress 140.82.112.3` (a GitHub address) selected Ethernet with next hop `10.10.10.1`. New Internet connections from the laptop now pass through MELCHIOR (MGMT is permitted outbound). Brief GitHub connection failures from WSL occurred around the switchover and did not recur. | Administrator-observed (route); agent-observed (GitHub failures) | 2026-12-03 |

## Baseline Verification Procedure

These checks are read-only. Each runs only after the administrator approves
it. Until the dedicated `magi_ed25519` key and automation account exist,
agents do not log in to BALTHASAR.

### Agent checks from WSL (no login)

| Check | Command (from WSL) | Purpose | Status |
| --- | --- | --- | --- |
| Reachability | `ping -c 4 10.10.10.11` | Layer 3 path to BALTHASAR | Agent-verified 2026-12-03: 4/4, 0% loss |
| Web interface | `curl -k -s -o /dev/null -w '%{http_code}\n' https://10.10.10.11:8006/` | Confirms the Proxmox web service answers. It does not log in. | Agent-verified 2026-12-03: HTTP 200 |
| SSH service | `ssh-keyscan -t ed25519 10.10.10.11` piped to `ssh-keygen -lf -` | Confirms SSH answers and compares the public host key fingerprint with the administrator-observed one. It does not log in. | Agent-verified 2026-12-03; match confirmed by the administrator |

### Administrator checks at the console or web shell

| Check | Command | Purpose | Status |
| --- | --- | --- | --- |
| Version | `pveversion` | Confirm the Proxmox VE version | Administrator-observed |
| Hostname | `hostname -f` | Confirm the FQDN | Administrator-observed |
| Addresses and bridge | `ip -br addr` and `ip -br link` | Confirm `nic0`, `vmbr0`, and the address | Administrator-observed |
| Routes | `ip route` | Confirm the default gateway | Administrator-observed |
| DNS | `cat /etc/resolv.conf` and `getent hosts deb.debian.org` | Confirm the resolver and that resolution works | Agent-verified 2026-12-03 after the uplink |
| Internet and repository | `curl -sI https://deb.debian.org/debian/ \| head -1` | Confirm outbound HTTPS works. `apt update` is avoided because it changes local package lists. | Agent-verified 2026-12-03 (`HTTP/2 200`) |
| Disks | `lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS` | Confirm the disk layout without printing serial numbers | Drives observed; sizes not recorded |
| LVM | `pvs`, `vgs`, `lvs` | Record the `pve` volume group, the `data` thin pool, and the old NVMe volume group | Presence observed; sizes not recorded |
| Proxmox storage | `pvesm status` | Confirm the storage definitions Proxmox uses | SATA LVM-thin observed active |
| Bridge VLAN awareness | `grep -A6 'iface vmbr0' /etc/network/interfaces` | Check for `bridge-vlan-aware yes` | Agent-verified 2026-12-03: not VLAN-aware, then VLAN-aware after C-BAL1 |
| Repositories | `ls /etc/apt/sources.list.d/` | Identify the configured repositories | Agent-verified 2026-12-03 (see Not Recorded / Pending) |
| Automatic upgrades | `systemctl is-enabled unattended-upgrades apt-daily-upgrade.timer` | Confirm automatic upgrades are not enabled. "Not found" or "disabled" is the expected result. | Agent-verified 2026-12-03 (see Not Recorded / Pending) |
| Clock | `timedatectl` | Confirm the time, time zone, and NTP synchronization | Agent-verified 2026-12-03: `NTP=yes`, `NTPSynchronized=yes` |
| RTC/CMOS | Dell BIOS setup (F2): check the date and time and any warnings | Record the CMOS battery status | Pending |

Commands that print MAC addresses or serial numbers are avoided. Do not
paste them into the repository.

## Open Items

- **MAGI Internet uplink (Phase C):** port 2 is empty. Connecting the ISP
  gateway to the switch requires the Phase C prerequisites: the live
  MELCHIOR and SG2210P configuration, configuration backups stored outside
  the repository, console access, a runbook with rollback, and approval.
- **Subnet overlap check (Phase C):** the ISP gateway LAN is
  `192.168.1.0/24`, the same subnet as the OPNsense default LAN
  (`192.168.1.1/24`) recorded for MELCHIOR at the end of Issue #14.
  MELCHIOR's WAN will receive an address on that subnet, so no MELCHIOR
  interface may still use the default LAN address when the uplink is
  connected.
- **Hostname and domain:** BALTHASAR uses `magi.home.arpa`, but the internal
  DNS domain is still listed as a deferred decision in `ip-vlan-plan.md`.
  Confirm whether `magi.home.arpa` is adopted.
- **MELCHIOR live state:** MELCHIOR answers at `10.10.10.1` and serves DHCP on
  MGMT, but the repository records its LAN at the default `192.168.1.1/24`.
  The live configuration from Issue #15 is undocumented (Phase C).
- **NVMe:** the planned VM storage requires wiping the old `pve-OLD-907B2336`
  volume group. That requires a destructive-operation approval and a separate
  procedure.
- **Root SSH password authentication:** to be restricted only after key-based
  access is working and approved.
