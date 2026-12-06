# CLAUDE.md — MAGI Infrastructure

@AGENTS.md

The rules in `AGENTS.md` apply in full. This file adds MAGI project context
and additional guardrails for Claude Code.

## Project

MAGI (**Modular Automated Grid Infrastructure**) is a single-administrator
cybersecurity homelab and independent research project at California State
University, Dominguez Hills, for the cross-listed course CSC492/ITC492
(confirmed by the administrator on 2026-12-05). Do not change the course
designation in the paper or documentation without the administrator's
approval.

Project objectives: **Monitoring, Automation, Governance, and Isolation.**

- Research question and scope: `notes/research-question.md`
- Methodology: `notes/methodology-plan.md`
- Authoritative design documents:
  - `docs/hardware/inventory.md`
  - `docs/hardware/initial-architecture.md`
  - `docs/network/ip-vlan-plan.md`

If these documents conflict with this file or with an instruction, flag the
conflict to the administrator instead of resolving it silently.

## Configuration States

Always distinguish three states for any configuration:

- **Documented** — described in the repository.
- **Planned** — approved but not yet applied.
- **Verified live** — confirmed by the administrator, or observed through a
  read-only check the administrator approved.

Never record documented or planned configuration as verified. Never assume
that live systems match the documentation.

## Systems

Keep this table consistent with `docs/hardware/inventory.md`.

| Host | Role | Planned management address | Status |
| --- | --- | --- | --- |
| MELCHIOR | OPNsense firewall/router, router-on-a-stick on `re0` | `10.10.10.1` | Live; preserve all functional configuration |
| SG2210P | Layer 2 managed PoE+ switch | `10.10.10.2` | Live; managed at `10.10.10.2`, break-glass on port 8 (`192.168.0.1`, VLAN 1); preserve all functional configuration |
| BALTHASAR | Primary Proxmox VE host | `10.10.10.11` | Proxmox VE 9.3.1 installed; baseline documented under Issue #19; Internet access through MELCHIOR |
| CASPER | Secondary Proxmox VE host | `10.10.10.12` | Unavailable: missing power adapter |
| DOGMA | Proposed Debian management and automation node | `10.10.10.13` | Pending hardware assessment |
| ADAM / LILITH | Primary / secondary Pi-hole DNS | `10.10.20.11` / `10.10.20.12` | Awaiting PoE+ HATs |
| GEHIRN | Future GPU / AI node | `10.10.40.11` | Future |

DOGMA, CASPER, ADAM, LILITH, and GEHIRN are not prerequisites for the initial
infrastructure deployment.

The live state of MELCHIOR and the SG2210P may be ahead of the repository
because of configuration performed under Issue #15. Verify with the
administrator before relying on or changing it.

### BALTHASAR Storage Decision

This storage configuration is approved (Planned). The Proxmox installation on
the SATA SSD with ext4 and an active LVM-thin storage is
administrator-observed; the M.2 SSD has not been reconfigured (see
`docs/virtualization/balthasar-proxmox-install.md`).

- Proxmox VE will be installed on the 250 GB SATA SSD using ext4 with
  LVM-thin.
- The 256 GB M.2 SSD will be reserved for virtual machine and container
  storage.

### Ansible Control Node

The administrator's WSL Ubuntu environment is the temporary Ansible control
node. DOGMA may replace it once its hardware assessment is complete.

## Workflow

- One GitHub issue per branch. Branch names use `<issue#>-<short-slug>`.
- Never commit to `main`. Never merge. Open a pull request; the administrator
  reviews and merges it.
- Inspect the relevant issue and files, then explain proposed substantial
  changes before making them.
- Update affected documentation in the same branch when a change affects
  project behavior or design.
- Draft GitHub Wiki updates for review; follow the wiki rules in `AGENTS.md`.
- Do not create, close, or bulk-edit issues or milestones, change repository
  settings, or enable branch protection without approval.
- In `AGENT-LOG.md`, "What I checked" records only what the administrator
  explicitly confirms. Ask; never infer.

## Infrastructure Safety

- The administrator retains final approval over infrastructure changes,
  destructive operations, security-sensitive actions, and merges.
- Explicit approval is required for each action that changes a live system,
  including state-changing SSH commands, Ansible runs without check mode,
  firewall, switch, or Proxmox changes, VM or container creation or deletion,
  reboots, and package installation or upgrades.
- Read-only inspection of live systems must be proposed and approved before it
  is performed.
- Changes that can affect connectivity or management access (MELCHIOR, the
  SG2210P, host networking) require all of the following first:
  1. Verified current state.
  2. A confirmed configuration backup stored outside the repository.
  3. Confirmed console or out-of-band access.
  4. A written runbook with a rollback procedure.
  5. Explicit approval.
- Ansible check mode does not replace backups, rollback procedures, or human
  approval.
- Do not configure automatic upgrades on Proxmox hosts.
- Destructive operations (disk wipes, reinstalls, deletions, force pushes)
  always require explicit confirmation.
- Security testing targets only MAGI systems created for testing, from the
  PENTEST VLAN.

## Access and Secrets

The GitHub repository is **public**.

- For MAGI infrastructure administration (SSH to MAGI hosts and Ansible),
  use only the dedicated MAGI SSH key (`~/.ssh/magi_ed25519`), which is
  passphrase-protected and loaded through `ssh-agent`.
- The existing GitHub authentication setup may continue to be used for Git
  and `gh` operations.
- Never read, copy, print, or otherwise expose the contents of any private
  key, including the MAGI key and GitHub keys.
- The privileges of the automation account, including any sudo access,
  require a separate security review before implementation.
- Never commit credentials, tokens, private keys, password hashes, vault
  passwords, or OPNsense, switch, or Proxmox configuration exports.
- Be cautious with identifying details such as MAC addresses, serial numbers,
  and public IP addresses.
- Never print secrets to the terminal, logs, or documentation.

## Ansible

- Ansible content lives in the top-level `ansible/` directory; see the
  conventions in `AGENTS.md`.
- Inventory reflects `docs/network/ip-vlan-plan.md`.
- Run with `--check --diff` first and show the result before requesting
  approval to apply.
- Secret-bearing tasks and tasks that handle sensitive configuration content
  must set `diff: false` and `no_log: true`. Never show or record their diff
  or output.
- Prefer idempotent modules over `shell` or `command`. Keep roles small and
  documented.

## Research Hygiene

- Add sources to `paper/bib/references.bib` only after the administrator has
  reviewed them (see `notes/literature/README.md`).
- Report only reproduced and verified results.
- Do not commit intermediate LaTeX build files. The compiled `paper/paper.pdf`
  is committed for the final submission; rebuild it before committing so it
  matches the sources.
