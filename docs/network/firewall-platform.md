# MAGI Firewall Platform

This document compares the candidate firewall platforms for MELCHIOR and
records the platform selected for MAGI.

It applies the design in
[`docs/network/ip-vlan-plan.md`](ip-vlan-plan.md) and the MELCHIOR hardware
recorded in [`docs/hardware/inventory.md`](../hardware/inventory.md).

Tracked in GitHub Issue #14.

## Requirements

The firewall platform must support the finalized MAGI architecture:

- **Router-on-a-stick:** WAN-TRANSIT (VLAN 100) and all internal VLANs carried
  as IEEE 802.1Q tagged VLANs on MELCHIOR's single onboard Ethernet interface.
- **Default-deny inter-VLAN filtering:** per-VLAN rules implementing the
  inter-VLAN matrix, including a disabled-by-default PENTEST Internet rule.
- **Per-VLAN services:** DHCP, DNS, and NTP on MELCHIOR's interface addresses.
  PENTEST receives DHCP and DNS from MELCHIOR only.
- **Remote access VPN:** WireGuard or OpenVPN, for the deferred remote
  administration design.
- **IDS/IPS:** Suricata or equivalent, for later detection testing.
- **Log forwarding:** remote syslog to the SIEM VM in INFRA.
- **Monitoring and automation:** SNMP for DOGMA polling and an API that
  supports MAGI's long-term goal of selective automation.
- **Manageable by one administrator:** predictable updates and clear
  documentation.

## Hardware Considerations

MELCHIOR is a Dell OptiPlex 3070 Micro with an Intel Core i5-9500T, 16 GB of
RAM, a 120 GB SATA SSD, and one onboard Ethernet interface.

- Both candidates are FreeBSD-based and support amd64 hardware of this class.
  The CPU and memory exceed the needs of a homelab firewall with Suricata
  enabled.
- 120 GB of storage is sufficient for either platform. Long-term log retention
  belongs on the SIEM, not on MELCHIOR.
- The onboard NIC was expected to be from the Intel I219 family (FreeBSD
  `em` driver). During installation, OPNsense detected the interface as
  `re0`, which indicates a Realtek controller handled by the FreeBSD `re`
  driver. The exact NIC model was not recorded. See
  [`melchior-opnsense-install.md`](melchior-opnsense-install.md).
- The installed Qualcomm Wi-Fi adapter is not used. Neither platform is
  intended to act as a Wi-Fi access point on this hardware.
- Because all VLANs share one Gigabit link, inter-VLAN and Internet traffic
  combined is limited to that link's capacity. This applies equally to both
  platforms.

## Candidates

### pfSense

pfSense is developed by Netgate. During 2026, Netgate maintained two editions:
pfSense CE (Community Edition, 2.x releases) and pfSense Plus. Netgate
announced that starting with release 26.10, expected before the end of
November 2026, CE and Plus merge into a single edition of pfSense software.

Under the announced model, as described in Netgate's "pfSense at 20"
announcement:

- The full feature set is available at no cost on any amd64 hardware.
- Security updates and bug fixes are free and delivered online, on Netgate
  or third-party hardware.
- Upgrading from pfSense CE 2.9 to release 26.10 is free and performed in
  place.
- After that, moving to a new version is free by reinstalling from the
  installer, which saves and restores the configuration.
- On third-party hardware, one-step online upgrades to new versions require a
  paid subscription.
- On Netgate appliances, online upgrades to every new version are included
  for the life of the appliance, without a subscription.

At the time of review, Netgate's "Versions of pfSense software and FreeBSD"
page listed 26.10 without a release date and did not describe the new upgrade
model. The upgrade terms above are taken from the announcement.

### OPNsense

OPNsense is developed by Deciso and was forked from pfSense in 2015. The free
Community Edition publishes two major releases per year, in January and July,
with minor updates delivered online between them. The current series is 26.7,
based on FreeBSD 15.1.

Upgrades between major releases are performed online at no cost.

## Comparison

| Criterion | pfSense | OPNsense |
| --- | --- | --- |
| Cost | Free on amd64 hardware; paid subscription only for one-step online upgrades on third-party hardware | Free |
| Major upgrades | Third-party hardware: free by reinstall with configuration restore, or online with a subscription. Netgate appliances: online, included | Free, online |
| Release cadence | Changing with 26.10; long-term cadence not yet established | Two major releases per year, frequent minor updates |
| VLANs on one NIC | Supported | Supported |
| Firewall rules | Mature, widely documented | Mature; 26.7 moved rules to the MVC/API framework |
| DHCP / DNS | Kea DHCP; Unbound DNS resolver | Kea or Dnsmasq DHCP; Unbound DNS resolver |
| WireGuard | Available as a package | Built in |
| OpenVPN | Built in | Built in (OpenVPN 2.7 in 26.7) |
| IDS / IPS | Suricata or Snort packages | Suricata built in |
| Remote syslog | Built in | Built in |
| SNMP | Built in | Plugin |
| API | Limited official API; community REST API package available | Built-in REST API covering most configuration areas |
| Documentation and community | Large, long-established community and third-party guides | Official documentation and active forum; fewer third-party guides |
| Licensing history | Changed several times since 2021; another change in 26.10 | Stable open-source model |

## Assessment for MAGI

Both platforms meet the core requirements: router-on-a-stick VLANs,
default-deny inter-VLAN rules, per-VLAN DHCP and DNS, VPN, IDS/IPS, remote
syslog, and SNMP. The VLAN design in `ip-vlan-plan.md` is platform-neutral and
can be implemented on either.

The differences that matter most for MAGI are:

- **Automation:** OPNsense's built-in API aligns more directly with MAGI's
  long-term goal of selective automation and health reporting.
- **Upgrade maintenance on MAGI's hardware:** MELCHIOR is third-party amd64
  hardware (a Dell OptiPlex), not a Netgate appliance, so the Netgate
  appliance upgrade exception does not apply. On this hardware, OPNsense
  major upgrades are online and free, while pfSense major upgrades after
  26.10 would require a reinstall with configuration restore unless a
  subscription is purchased. This adds a recurring maintenance step for a
  single administrator.
- **Integrated security features:** OPNsense includes WireGuard and Suricata
  without additional packages.
- **Learning resources:** pfSense has a larger body of third-party tutorials
  and community knowledge, which can make troubleshooting easier.
- **Platform stability:** pfSense's edition and update model is changing at
  the time of this decision, so its long-term behavior is less predictable.

## Decision

**OPNsense Community Edition** is selected as the MAGI firewall platform and
will be installed on MELCHIOR.

Reasons:

- Built-in API supports MAGI's long-term automation and reporting goals.
- Free online major upgrades on MELCHIOR's third-party hardware reduce
  maintenance for a single administrator.
- WireGuard and Suricata are included without additional packages.
- Stable open-source licensing model.

Trade-off accepted: fewer third-party guides than pfSense. The official
OPNsense documentation will be the primary reference.

SNMP polling from DOGMA requires the OPNsense SNMP plugin
(`os-net-snmp`), which will be installed when monitoring is configured.

## Sources

- Netgate, "pfSense at 20": <https://www.netgate.com/blog/pfsense-at-20>
- Netgate, "Versions of pfSense software and FreeBSD":
  <https://docs.netgate.com/pfsense/en/latest/releases/versions.html>
- OPNsense, "26.7 Series" release notes:
  <https://docs.opnsense.org/releases/CE_26.7.html>
- Linuxiac, "OPNsense 26.7 Open-Source Firewall Released":
  <https://linuxiac.com/opnsense-26-7-open-source-firewall-released-powered-by-freebsd-15-1/>
