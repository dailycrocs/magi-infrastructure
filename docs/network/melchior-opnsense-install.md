# MELCHIOR OPNsense Installation

This document records the preparation and installation of OPNsense on
MELCHIOR, the MAGI firewall and router.

The platform decision is documented in
[`firewall-platform.md`](firewall-platform.md). The target network design is
documented in [`ip-vlan-plan.md`](ip-vlan-plan.md).

Tracked in GitHub Issue #14.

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
- [ ] Interface name assigned by OPNsense (expected `em0`):
      `ifconfig -a`
- [ ] Onboard NIC MAC address, from the `ether` line in `ifconfig`.
- [ ] Link negotiates at 1000baseT full duplex when a cable is connected to
      the administrator laptop:
      `ifconfig em0 | grep media`
- [ ] SSD model and capacity:
      `camcontrol devlist`
- [ ] No unexpected network interfaces other than the onboard NIC (the Wi-Fi
      adapter should not appear if it was disabled in the BIOS).

### Recorded Results

To be completed by the project owner. Do not record passwords here.

| Item | Value |
| --- | --- |
| Existing data confirmed not needed | |
| How it was confirmed | |
| BIOS version (before / after update) | |
| Boot mode | |
| Secure Boot | |
| SATA operation | |
| AC power recovery | |
| Wireless / Bluetooth | |
| Intel AMT | |
| Wake-on-LAN | |
| BIOS administrator password set | |
| Onboard NIC model | |
| OPNsense interface name | |
| Onboard NIC MAC address | |
| Link speed / duplex | |
| SSD model and capacity | |
| Date completed | |

When this table is complete, MELCHIOR is ready for OPNsense installation.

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
[Next Steps](#next-steps).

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
   - LAN interface: `em0` (or the interface name recorded in the pre-wipe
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
4. Confirm the console menu now shows `LAN (em0) -> v4: 10.10.10.1/24`.

If the console does not accept an empty WAN assignment, the interface
assignment can instead be completed from the web interface after initial
access. Record what was required in the results table.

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
- [ ] Console menu shows `LAN (em0)` at `10.10.10.1/24`.
- [ ] Laptop can ping `10.10.10.1`.
- [ ] Web interface is reachable at `https://10.10.10.1` and login succeeds.
- [ ] Web interface shows the installed OPNsense version.
- [ ] After removing and restoring power, MELCHIOR starts automatically and
      the web interface becomes reachable again (confirms the AC power
      recovery BIOS setting).
- [ ] Configuration backup downloaded and stored outside the repository.

Firmware updates require Internet access and are deferred until WAN-TRANSIT is
configured. The installed version may be older than the current release.

### Installation Results

To be completed by the project owner. Do not record passwords here.

| Item | Value |
| --- | --- |
| OPNsense version installed | |
| File system | |
| Interface assignment method (console or web interface) | |
| LAN interface and address | |
| Boots without USB drive | |
| Web interface reachable | |
| Power-loss restart confirmed | |
| Configuration backup stored outside repository | |
| Issues encountered | |
| Date completed | |

## Next Steps

The router-on-a-stick configuration is planned for a later issue. The expected
sequence is:

1. Create VLANs 10, 20, 30, 66, and 100 on `em0` in OPNsense.
2. Configure the SG2210P port 1 trunk as documented in `ip-vlan-plan.md`.
3. Move the LAN/MGMT role from untagged `em0` to the VLAN 10 interface
   (`em0` VLAN 10), and assign VLAN 100 as WAN.
4. Leave the parent `em0` interface unassigned, matching the PARKING native
   VLAN design.

Step 3 changes the interface that management access depends on and can cause a
lockout. A detailed migration order, including a temporary access port in
VLAN 10 and console access as a fallback, will be documented before that work
begins. This resolves the deferred **bootstrap and migration order** decision
in `ip-vlan-plan.md`.


## Installation Results

OPNsense 26.7 was successfully installed on MELCHIOR.

### Pre-Installation Verification

Before the existing Proxmox installation was erased, the OPNsense live environment was used to verify that MELCHIOR's hardware was detected correctly.

Verified hardware:

- Ethernet interface: `re0`
- Internal system drive: PNY CS900 120 GB SSD (`ada0`)
- Installer media: Samsung USB flash drive (`da0`)
- Boot mode: UEFI
- Secure Boot: Off

The internal PNY CS900 SSD was selected as the OPNsense installation target. The existing Proxmox installation on MELCHIOR was erased as part of the installation.

### Installation Configuration

The following installation options were used:

- OPNsense version: 26.7 amd64
- Installer type: VGA
- Filesystem: ZFS
- ZFS virtual device type: Stripe
- Installation target: PNY CS900 120 GB SSD
- Boot mode: UEFI

A new root password was configured during installation.

### Post-Installation Verification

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

### Result

MELCHIOR is now operational as a bare-metal OPNsense firewall/router and is ready for the next stage of MAGI network configuration.
