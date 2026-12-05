# MAGI Infrastructure

**MAGI — Modular Automated Grid Infrastructure**

MAGI Infrastructure is a cybersecurity homelab project designed to provide a
secure environment for learning server administration, networking, security
monitoring, penetration testing, virtualization, and automation.

The name MAGI is inspired by the MAGI supercomputer system from *Neon Genesis
Evangelion*. For this project, MAGI also represents **Modular Automated Grid
Infrastructure**, reflecting the project's focus on expandable hardware,
automation, interconnected systems, and infrastructure services.

## Project Goals

MAGI is being developed as a hands-on environment for learning and practicing:

- Virtualization
- Network security
- Network segmentation
- Security monitoring
- Penetration testing
- Server administration
- Infrastructure automation

## Project Objectives

The MAGI design is guided by four objectives:

- **Monitoring** — Centralized visibility into the health and security of
  MAGI systems and network segments.
- **Automation** — Reproducible configuration and selected automated tasks
  that reduce repetitive administrative work.
- **Governance** — Documented decisions, reviewed changes, and administrator
  approval for security-sensitive actions.
- **Isolation** — Segmentation of systems and services by purpose and trust,
  including an isolated penetration-testing environment.

These objectives describe the project's focus. The MAGI acronym itself stands
for **Modular Automated Grid Infrastructure**.

The completed environment is planned to include a firewall, segmented networks,
virtualized infrastructure services, centralized security monitoring, an
isolated penetration-testing environment, DNS filtering, and selected automated
administrative tasks.

## Long-Term Goal

The long-term goal of MAGI is to become a largely self-monitoring and
selectively automated homelab.

Routine monitoring, health checks, reporting, backups, and other safe
administrative tasks will gradually be automated after the core network,
servers, monitoring, and testing environments are working correctly.

Important security actions will remain under administrator control unless they
have been tested and determined to be safe to automate.

## Hardware

MAGI currently uses three Dell OptiPlex systems, a 10ZiG thin client, and a
Raspberry Pi.

Detailed hardware information and planned system roles are maintained in the
[hardware inventory](docs/hardware/inventory.md).

## Current Status

**Current milestone: Core Network & Firewall**

The Scope, Research & Architecture phase is complete. The hardware inventory,
system roles, research scope, network architecture, and IP and VLAN plan are
documented, and OPNsense has been selected as the firewall platform.

OPNsense has been installed on MELCHIOR (Issue #14). The project is currently
focused on building the core network: managed switch configuration, VLAN
implementation (Issue #15), firewall rules, connectivity testing, and secure
administrative access.

Under Issue #15, the router-on-a-stick VLAN design is live on MELCHIOR and
the SG2210P, the switch is managed at `10.10.10.2` on the MGMT VLAN, and MAGI
reaches the Internet through the ISP gateway (double NAT).

Proxmox VE 9.3.1 is installed on BALTHASAR with a VLAN-aware bridge, and its
baseline is documented (Issue #19).

Under Issue #22, the demonstration environment is deployed: firewall rules
F1a–F3 isolate INFRA and PENTEST, a Wazuh SIEM runs on INFRA and receives
MELCHIOR's firewall log, and Kali Linux and Metasploitable 2 run on PENTEST.
Evaluation scenarios S1–S6 pass; see
[`docs/virtualization/demo-vms-plan.md`](docs/virtualization/demo-vms-plan.md).

Project work is tracked through GitHub milestones and issues. Each substantial
task is developed on its own branch and reviewed before being merged into
`main`.

## Repository Structure

- `docs/` — Technical documentation for the MAGI environment
- `notes/` — Research question, methodology plan, and literature notes
- `paper/` — LaTeX source for the MAGI research paper
- `scripts/` — Reusable scripts that become part of MAGI
- `sandbox/` — Small experiments and proof-of-concept work
- `CLAUDE.md` — Project instructions for Claude Code (imports `AGENTS.md`)
- `AGENTS.md` — Instructions for coding and AI agents
- `AGENT-LOG.md` — Substantial agent-assisted project work and verification

## Documentation

Current documentation:

### Hardware

- [Hardware Inventory](docs/hardware/inventory.md)
- [Initial Architecture](docs/hardware/initial-architecture.md)

### Network

- [IP and VLAN Plan](docs/network/ip-vlan-plan.md)
- [Firewall Platform](docs/network/firewall-platform.md)
- [MELCHIOR OPNsense Installation](docs/network/melchior-opnsense-install.md)
- [Router-on-a-Stick and Internet Uplink](docs/network/router-on-a-stick.md)

### Virtualization

- [BALTHASAR Proxmox VE Installation](docs/virtualization/balthasar-proxmox-install.md)

### Security

- [Automation Account Security Review](docs/security/automation-account-review.md)

More technical documentation will be added as the project progresses.

## Safety

All penetration testing will be performed inside the private MAGI homelab
against systems specifically created and authorized for testing.