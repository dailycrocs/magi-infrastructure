# MELCHIOR OPNsense Installation

This document records the preparation and installation of OPNsense on
MELCHIOR, the MAGI firewall and router.

The platform decision is documented in
[`firewall-platform.md`](firewall-platform.md). The target network design is
documented in [`ip-vlan-plan.md`](ip-vlan-plan.md).

Tracked in GitHub Issue #14.

## Document Status

OPNsense was installed on MELCHIOR under Issue #14.

This document has two parts:

- **[Part 1 — Planned Procedure](#part-1--planned-procedure)** preserves the
  original procedure written before the installation. It was retrospectively
  corrected in one respect only: the planned Ethernet interface name `em0`
  was replaced with the actual interface name `re0`. Its checkboxes are left
  as written and do not indicate what was verified.
- **[Part 2 — As-Installed Record](#part-2--as-installed-record)** records
  what was actually done and verified. Where the two parts differ, Part 2 is
  authoritative for MELCHIOR's state at the end of Issue #14.

Configuration performed after Issue #14, including work under Issue #15, is
not recorded here. MELCHIOR's current live configuration may differ from this
document.

# Part 1 — Planned Procedure

This part preserves the procedure as planned before installation. The only
retrospective change is the Ethernet interface name, corrected from the
planned `em0` to the actual `re0`. For what was actually done, see
[Part 2 — As-Installed Record](#part-2--as-installed-record).

## Pre-Wipe Checklist

MELCHIOR currently runs a pre-existing Proxmox VE installation with unknown
credentials. Installing OPNsense will erase the 120 GB SSD. The items below
must be completed and recorded before the existing installation is wiped.

Because the Proxmox credentials are unknown, information is collected from the
Dell BIOS setup and from the OPNsense installer image booted in live mode. Live
mode also confirms that OPNsense detects MELCHIOR's hardware before anything is
erased.

### 1. Prepare Equipment

- [ ] Monitor and USB keyboard connected to MELCHIOR.
- [ ] Power adapter available for MELCHIOR (adapters are shared across the
      three OptiPlex systems).
- [ ] USB drive (4 GB or larger) for the OPNsense installer.
- [ ] Administrator laptop with an Ethernet port, for the first management
      connection after installation.
- [ ] MELCHIOR **not** connected to the SG2210P or the ISP gateway during
      installation.

### 2. Download and Verify the Installer

- [ ] Download the current OPNsense **`vga`** image (USB installer) for
      `amd64` from <https://opnsense.org/download/>.
- [ ] Verify the image checksum (SHA-256) against the value published by
      OPNsense.
- [ ] Write the image to the USB drive.

### 3. Confirm No Existing Data Is Needed

The existing Proxmox installation predates MAGI and its credentials are
unknown.

- [ ] Confirm that no VMs, containers, configuration, or files on the existing
      installation need to be kept.
- [ ] Record how this was confirmed (for example, confirmed with the previous
      owner, or the installation is known to contain nothing needed).

If there is any doubt, the existing disk contents should be backed up or
inspected from a live Linux USB before continuing.

### 4. Review and Record BIOS Settings

Enter Dell BIOS setup with **F2** at power-on.

- [ ] Record the current BIOS version and check Dell support for a newer
      BIOS for the OptiPlex 3070 Micro. Apply any BIOS update **before**
      installing OPNsense.
- [ ] Boot mode: **UEFI**.
- [ ] Secure Boot: **Disabled**. The OPNsense installer is not signed for
      Secure Boot.
- [ ] SATA operation: **AHCI**. Dell systems may default to *RAID On*, which
      can prevent FreeBSD from detecting the SSD.
- [ ] AC power recovery: **Power On**, so MELCHIOR restarts automatically
      after a power outage. The whole network depends on it.
- [ ] Wireless and Bluetooth: **Disabled**. They are not used by MAGI and
      disabling them reduces the attack surface.
- [ ] Intel AMT / Intel ME management, if present: **Disabled** or
      unprovisioned. AMT shares the onboard Ethernet interface, which will
      carry the WAN-TRANSIT VLAN.
- [ ] Wake-on-LAN: **Disabled** unless a specific need is identified.
- [ ] BIOS administrator password: set, and stored outside the repository.
- [ ] VT-x and VT-d: may remain enabled. They are not required by OPNsense.

### 5. Boot OPNsense in Live Mode and Record Hardware

Boot from the USB drive using the one-time boot menu (**F12**). Do not run the
installer yet. Log in to the live system as `root` using the default password
documented by OPNsense, and select the shell option.

Record the following:

- [ ] Onboard NIC model:
      `pciconf -lv | grep -B3 -A4 -i ethernet`
- [ ] Interface name assigned by OPNsense: `ifconfig -a`
      (planning assumed an Intel NIC as `em0`; the interface was found to be
      `re0`, see Part 2)
- [ ] Onboard NIC MAC address, from the `ether` line in `ifconfig`. Keep it
      outside this public repository.
- [ ] Link negotiates at 1000baseT full duplex when a cable is connected to
      the administrator laptop:
      `ifconfig re0 | grep media`
- [ ] SSD model and capacity:
      `camcontrol devlist`
- [ ] No unexpected network interfaces other than the onboard NIC (the Wi-Fi
      adapter should not appear if it was disabled in the BIOS).

Pre-wipe results are recorded in
[Part 2 — As-Installed Record](#part-2--as-installed-record).

## Installation

Complete the [Pre-Wipe Checklist](#pre-wipe-checklist) before starting.
These steps erase MELCHIOR's SSD.

### Bootstrap Approach

MELCHIOR has a single Ethernet interface. During installation and initial
setup, that interface is assigned directly as the OPNsense **LAN** interface,
untagged, with the future MGMT gateway address `10.10.10.1/24`. The
administrator laptop is connected to MELCHIOR with a single Ethernet cable.

No WAN interface, VLANs, or Internet access are configured in this issue.
Moving to the router-on-a-stick trunk described in
[`ip-vlan-plan.md`](ip-vlan-plan.md) is a later step; see
[Next Steps](#next-steps-planned-at-the-end-of-issue-14).

### 1. Run the Installer

1. Boot MELCHIOR from the OPNsense USB drive using the one-time boot menu
   (**F12**).
2. At the login prompt, log in as the `installer` user with the default
   installer password documented by OPNsense.
3. Select the keymap.
4. Select **Install (ZFS)**.
   - ZFS is chosen over UFS because it is more resilient to unexpected power
     loss, which matters for a system the whole network depends on.
     16 GB of RAM is more than sufficient for ZFS.
5. Select **stripe** (single disk, no redundancy) and select the 120 GB SSD.
6. Confirm that the disk will be erased.
7. When prompted, set a new **root password**. Store it in a password
   manager, not in the repository.
8. Complete the installation and select **Reboot**.
9. Remove the USB drive while MELCHIOR restarts.

### 2. Assign the Interface from the Console

After the first boot, OPNsense shows the console menu.

1. Log in as `root` with the password set during installation.
2. Select **1) Assign interfaces**.
   - Configure LAGGs: **No**.
   - Configure VLANs: **No**. VLANs are configured in a later issue.
   - WAN interface: leave empty.
   - LAN interface: `re0` (the interface name recorded in the pre-wipe
     checklist).
   - Confirm the assignment.
3. Select **2) Set interface IP address** and choose **LAN**.
   - Configure IPv4 via DHCP: **No**.
   - IPv4 address: `10.10.10.1`
   - Subnet bit count: `24`
   - Upstream gateway: none.
   - Configure IPv6: **No**. IPv6 is deferred in `ip-vlan-plan.md`.
   - Enable DHCP server on LAN: **No**. MGMT uses static addressing.
   - Web GUI protocol: **HTTPS**.
   - Generate a new self-signed certificate: **Yes**.
4. Confirm the console menu now shows `LAN (re0) -> v4: 10.10.10.1/24`.

If the console does not accept an empty WAN assignment, the interface
assignment can instead be completed from the web interface after initial
access.

## Initial Management Access

### 1. Connect the Administrator Laptop

1. Connect the laptop directly to MELCHIOR's Ethernet port.
2. Configure the laptop's wired interface with a static address:
   - IPv4 address: `10.10.10.200`
   - Subnet mask: `255.255.255.0`
   - Gateway and DNS: none.

   `10.10.10.200` is in the MGMT recovery range `.200–.209` defined in
   `ip-vlan-plan.md`.
3. Confirm connectivity: `ping 10.10.10.1`

### 2. Complete the Setup Wizard

1. Browse to `https://10.10.10.1` and accept the self-signed certificate
   warning.
2. Log in as `root`.
3. Complete the setup wizard:
   - Hostname: `melchior`
   - Domain: `magi.home.arpa` (provisional; the internal DNS domain is a
     deferred decision in `ip-vlan-plan.md`)
   - DNS servers: leave empty for now.
   - Time zone: the local time zone.
   - WAN: leave unconfigured if the wizard displays it.
   - LAN: confirm `10.10.10.1/24`.
   - Root password: keep the password set during installation.

### 3. Baseline Settings

Under **System > Settings > Administration**:

- [ ] Web GUI protocol is **HTTPS**.
- [ ] Web GUI listen interface: **LAN** only. This becomes the MGMT VLAN
      interface when VLANs are configured.
- [ ] Secure Shell: **Disabled** for now. SSH access will be designed with
      remote administration.
- [ ] Console: password-protected.

Leave the default LAN anti-lockout rule enabled. It keeps the web interface
reachable from LAN while firewall rules are developed.

### 4. Back Up the Configuration

- [ ] Download a configuration backup from
      **System > Configuration > Backups**.
- [ ] Store the backup outside the repository. OPNsense configuration files
      contain password hashes, certificates, and keys, and must not be
      committed.

### 5. Verify the Installation

- [ ] MELCHIOR boots from the SSD with the USB drive removed.
- [ ] Console menu shows `LAN (re0)` at `10.10.10.1/24`.
- [ ] Laptop can ping `10.10.10.1`.
- [ ] Web interface is reachable at `https://10.10.10.1` and login succeeds.
- [ ] Web interface shows the installed OPNsense version.
- [ ] After removing and restoring power, MELCHIOR starts automatically and
      the web interface becomes reachable again (confirms the AC power
      recovery BIOS setting).
- [ ] Configuration backup downloaded and stored outside the repository.

Firmware updates require Internet access and are deferred until WAN-TRANSIT is
configured. The installed version may be older than the current release.

Installation results are recorded in
[Part 2 — As-Installed Record](#part-2--as-installed-record).

## Next Steps (Planned at the End of Issue #14)

The router-on-a-stick configuration was planned for a later issue (Issue #15).
The sequence planned at the end of Issue #14 was:

1. Create VLANs 10, 20, 30, 66, and 100 on `re0` in OPNsense.
2. Configure the SG2210P port 1 trunk as documented in `ip-vlan-plan.md`.
3. Move the LAN/MGMT role from untagged `re0` to the VLAN 10 interface
   (`re0` VLAN 10), and assign VLAN 100 as WAN.
4. Leave the parent `re0` interface unassigned, matching the PARKING native
   VLAN design.

Step 3 changes the interface that management access depends on and can cause a
lockout. A detailed migration order, including a temporary access port in
VLAN 10 and console access as a fallback, should be documented before that
work begins. This resolves the deferred **bootstrap and migration order**
decision in `ip-vlan-plan.md`.

Work under Issue #15 may already have performed some of these steps. That work
is documented separately under Issue #15.

# Part 2 — As-Installed Record

OPNsense 26.7 was successfully installed on MELCHIOR. The facts below are
taken from the administrator's records in Issue #14, posted on 2026-11-28
(UTC). Items that were not recorded are marked **Not recorded**. They are not
assumed to have been completed.

## Pre-Installation Verification

Before the existing Proxmox installation was erased, the OPNsense live environment was used to verify that MELCHIOR's hardware was detected correctly.

Verified hardware:

- Ethernet interface: `re0`
- Internal system drive: PNY CS900 120 GB SSD (`ada0`)
- Installer media: Samsung USB flash drive (`da0`)
- Boot mode: UEFI
- Secure Boot: Off

The internal PNY CS900 SSD was selected as the OPNsense installation target. The existing Proxmox installation on MELCHIOR was erased as part of the installation.

## Installation Configuration

The following installation options were used:

- OPNsense version: 26.7 amd64
- Installer type: VGA
- Filesystem: ZFS
- ZFS virtual device type: Stripe
- Installation target: PNY CS900 120 GB SSD
- Boot mode: UEFI

The single-disk ZFS stripe provides ZFS filesystem integrity features, such
as checksums that detect data corruption and copy-on-write updates that help
keep the filesystem consistent after unexpected power loss. It does not
provide disk redundancy: there is no second copy of the data, so detected
corruption cannot be repaired automatically, and a failure of the SSD would
make MELCHIOR's installation and configuration unavailable. Recovery from SSD
failure depends on reinstalling OPNsense and restoring a configuration backup
stored outside MELCHIOR.

A new root password was configured during installation.

## Post-Installation Verification

After installation, the USB installer was removed and MELCHIOR successfully booted OPNsense from the internal SSD.

The installed system reported:

- OPNsense 26.7 amd64
- Root filesystem: `zroot/ROOT/default`
- LAN interface: `re0`
- Default LAN address: `192.168.1.1/24`

A laptop was connected directly to MELCHIOR over Ethernet.

OPNsense DHCP assigned the laptop:

- IPv4 address: `192.168.1.160`
- Subnet mask: `255.255.255.0`
- Default gateway: `192.168.1.1`

The OPNsense web interface was successfully reached at:

`https://192.168.1.1`

Login with the newly configured root account was successful and the initial OPNsense configuration wizard was displayed.

The wizard was not completed at this stage because production VLANs, interface assignments, and firewall policies will be configured separately according to the MAGI network design.

## Differences From the Planned Procedure

| Planned (Part 1) | As installed |
| --- | --- |
| Interface expected as `em0` (Intel) | Interface is `re0` |
| LAN set from the console to `10.10.10.1/24` | Default LAN `192.168.1.1/24` retained |
| DHCP server on LAN disabled | Default LAN DHCP server active; laptop received `192.168.1.160` |
| Laptop configured statically at `10.10.10.200` | Laptop received an address through DHCP |
| Setup wizard completed (hostname `melchior`, domain `magi.home.arpa`) | Setup wizard displayed but not completed |
| Baseline administration settings and configuration backup | Not recorded |

## Recorded Results

| Item | Value |
| --- | --- |
| Installer image | OPNsense 26.7 amd64, VGA; SHA-256 checksum verified |
| Existing data confirmed not needed | Not recorded |
| BIOS version (before / after update) | 1.4.4 at initial hardware inspection (see inventory); BIOS update not recorded |
| Boot mode | UEFI |
| Secure Boot | Off |
| SATA operation | Not recorded |
| AC power recovery | Not recorded |
| Wireless / Bluetooth | Not recorded |
| Intel AMT | Not recorded |
| Wake-on-LAN | Not recorded |
| BIOS administrator password set | Not recorded |
| Onboard NIC model | Not recorded |
| OPNsense interface name | `re0` |
| Onboard NIC MAC address | Not recorded in this public repository |
| Link speed / duplex | Not recorded |
| SSD model and device | PNY CS900 120 GB SSD (`ada0`) |
| File system | ZFS, single-disk stripe (no redundancy); root `zroot/ROOT/default` |
| Interface assignment method | None performed; default assignment retained |
| LAN interface and address | `re0`, `192.168.1.1/24` |
| Boots without USB drive | Yes |
| Web interface reachable and login succeeds | Yes, `https://192.168.1.1` |
| Setup wizard | Displayed; not completed |
| Baseline administration settings (HTTPS-only GUI, SSH disabled, console password) | Not recorded |
| Power-loss restart confirmed | Not recorded |
| Configuration backup stored outside repository | Not recorded |
| Date recorded | 2026-11-28 (UTC), Issue #14 |

## Result

At the end of Issue #14, MELCHIOR was operational as a bare-metal OPNsense
firewall/router, reachable on its default LAN, and ready for the
router-on-a-stick configuration planned under Issue #15.

The items marked **Not recorded** should be confirmed or completed before
MELCHIOR's configuration is changed further. In particular, a configuration
backup and console access are required before any connectivity-affecting
change.
