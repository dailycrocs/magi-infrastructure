# Rack Move (2026-12-05)

Record of moving MELCHIOR, BALTHASAR, and the SG2210P into the rack, with a
patch panel, under Issue #25. Administrator names: MELCHIOR is **pve05** and
BALTHASAR is **pve06**.

Evidence labels: **AO** administrator-observed, **AV** agent-verified.

## Before the Move

| Step | Result | Evidence |
| --- | --- | --- |
| SG2210P running configuration saved; configuration exported outside the repository | Done | AO |
| MELCHIOR encrypted configuration backup taken after W4, stored outside the repository | Done | AO |
| Ubuntu ISO detached from VM 201 (`wazuh`); VM 201 set to start at boot | Done | AO |
| SG2210P port status | All connected ports 1000M | AO |

Shutdown order: BALTHASAR (Proxmox node **Shutdown**), MELCHIOR (OPNsense
**Power → Power Off**), then the switch (power unplugged). Metasploitable 2
(VM 662) did not appear to respond to the shutdown request at first; the
host shutdown nevertheless completed (power light off).

Cabling: patch panel jack *N* to switch port *N* for ports 1–8; jacks 9–12
spare.

## After the Move

Power-on order: switch, MELCHIOR, BALTHASAR.

| Check | Result | Evidence |
| --- | --- | --- |
| SG2210P port status | All connected ports still 1000M | AO |
| MELCHIOR `re0` media | `1000baseT <full-duplex>`, status up | AO |
| MELCHIOR VLAN interfaces and WAN | All up; WAN obtained its DHCP lease | AO |
| `re0: watchdog timeout` in MELCHIOR's system log | Only the entry from 2026-12-04 02:37:44; none since the vendor driver was loaded at 03:40 that day, including this cold boot | AO |
| VM 201 (`wazuh`) started at boot; VM 662 (`target`) stopped | As configured | AO |
| Ansible health check, run 2 | All passed, `changed=0` (see `sandbox/ansible-health-check/README.md`) | AV |

## Incident: BALTHASAR Did Not Come Up

After power-on, BALTHASAR's power and switch-port lights were on, but it was
not on the network: no ARP entry for `10.10.10.11` on MELCHIOR (AO), and the
Proxmox web interface timed out. A monitor connected afterwards showed no
signal and did not wake with the keyboard. The network link light alone did
not show that the host was running.

After a power cycle with the monitor connected, the GRUB menu appeared
without a countdown. Selecting **Proxmox VE GNU/Linux** booted the host
normally (boot at 04:28:36 PST, AV).

A read-only check of the boot configuration (AV, approved by the
administrator) found `GRUB_TIMEOUT=5` in `/etc/default/grub` and, for this
UEFI and LVM layout, a 30-second fallback in `/etc/grub.d/00_header`; neither
waits indefinitely. The generated `/boot/grub/grub.cfg` is readable only by
root and was not inspected. The most likely explanation for the missing
countdown is that a keypress made while waking the monitor cancelled it. Why
the host was not reachable before the monitor was connected was **not
determined**.

**No change was made.**

**Follow-up test (2026-12-05, AO):** the administrator ran
`grep -n 'set timeout' /boot/grub/grub.cfg` as root, which showed a timeout of
`5`, and rebooted BALTHASAR from Proxmox with a monitor connected, without
touching the keyboard. No countdown was visible on the screen, but the host
booted into Proxmox by itself, the web interface returned, and VM 201
(`wazuh`) started at boot. **BALTHASAR boots unattended.** The earlier failure
to come up after the rack move remains unexplained and was not repeated.
