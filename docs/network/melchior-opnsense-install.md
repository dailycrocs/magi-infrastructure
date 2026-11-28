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

To be documented.

## Initial Management Access

To be documented.
