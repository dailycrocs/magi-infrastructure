# Automation Account Security Review — BALTHASAR

This document is the security review required by `CLAUDE.md` before the MAGI
automation account and its SSH key are created. It covers the account's
privileges, including privilege escalation, on BALTHASAR.

Tracked in GitHub Issue #19.

## Status

**Approved by the administrator on 2026-12-03. Interim model implemented on
2026-12-03** (see [Implementation Record](#implementation-record)).

## Purpose

Ansible, run from the administrator workstation (WSL), needs a non-root
account on BALTHASAR that it can reach with the dedicated `magi_ed25519` key.
The account must allow read-only inspection without any privilege, and must
not allow changes as root without a deliberate action by the administrator.

## Constraints

- BALTHASAR has no Internet access until MAGI's uplink is connected
  (Phase C), so no packages can be installed from repositories.
- Proxmox VE does not install `sudo` by default. On BALTHASAR, `sudo` is not
  installed, no `magi-ansible` account exists, `sshd` sets
  `PasswordAuthentication yes`, `PubkeyAuthentication yes`, and
  `PermitRootLogin yes`, and Python 3.13.5 is present (administrator-observed,
  2026-12-03).
- Root password SSH authentication is currently enabled (Proxmox default) and
  is the administrator's interim access method. Proxmox uses root SSH for
  clustering features, so root SSH settings are not changed in this review.
- Agents use only the `magi_ed25519` key for MAGI SSH access. The account and
  key are bootstrapped by the administrator, not by an agent.

## Threats Considered

| Threat | Mitigation |
| --- | --- |
| Theft of the private key from the workstation | Passphrase-protected key, loaded through `ssh-agent`; the key is accepted only from the MGMT subnet; the account alone cannot become root |
| Password guessing against the account over SSH | The account has no usable password (locked), so password authentication cannot succeed for it |
| Misuse of the account to pivot (tunnels, forwarding) | `authorized_keys` options disable port, agent, and X11 forwarding |
| Unattended root changes by automation or an agent | Root access requires the root password, typed by the administrator for each run (`--ask-become-pass`); it is never stored |
| Ansible check mode assumed to be read-only | Each module and task is reviewed individually; check mode is not treated as a guarantee |
| Proxmox web interface access through the account | The account is a Linux (PAM) user only; it is not granted any Proxmox VE role |
| Undetected use of the account | SSH logins and `su` use are recorded in the system journal, for later collection by MAGI monitoring |

## Privilege Escalation Options

| Option | Description | Assessment |
| --- | --- | --- |
| A. No escalation | Account can only run unprivileged commands | Safe, but many inspection tasks and every configuration change need root |
| B. Passwordless `sudo` (`NOPASSWD: ALL`) | Ansible becomes root without prompting | **Rejected.** Key theft equals root, and it permits unattended root changes |
| C. `sudo` with a command allowlist | `sudo` limited to specific commands | **Rejected for Ansible.** Ansible escalates through a generic shell (`/bin/sh -c ...`), so an allowlist either breaks Ansible or must allow a shell, which is equivalent to option B |
| D. `sudo` requiring the account's password | Ansible prompts for the account's `sudo` password | Good long-term option. Requires the `sudo` package (not installable until the uplink exists) and gives the account a password, which then needs a per-user SSH rule to stay key-only |
| E. `su` with the root password | Ansible's `become_method: su`; the administrator types the root password for each privileged run | **Recommended for now.** Needs no package or SSH configuration change; the account itself holds no privilege; every root action requires the administrator |

## Recommendation

**Interim (now):** option A plus E.

- Account name: `magi-ansible` (proposed).
- Created with a home directory and `/bin/bash`, and **no password**
  (locked), so it can log in only with the key.
- Not added to any group that grants privilege (`sudo`, `adm`, `root`).
- `~/.ssh/authorized_keys` contains only the `magi_ed25519` public key, with:
  `from="10.10.10.0/24",no-port-forwarding,no-agent-forwarding,no-X11-forwarding`.
  The source restriction applies because WSL traffic leaves the workstation
  from its MGMT address.
- Read-only Ansible tasks run without escalation.
- Tasks that need root use `become_method: su` with `--ask-become-pass`. The
  root password is entered by the administrator for each run and is never
  stored in the repository, a vault, or an agent's environment.

**Later (after the uplink, separate approval):** move to option D: install
`sudo`, give the account a `sudo` password, and add an `sshd` rule keeping the
account key-only. Revisit restricting root SSH to key-only at the same time.

## Key Handling

- The administrator generates the key on the workstation in their own
  terminal, so the passphrase is never visible to an agent:
  `ssh-keygen -t ed25519 -a 100 -f ~/.ssh/magi_ed25519 -C "magi-automation"`.
- The private key never leaves the workstation and is never read, copied, or
  printed by an agent. Only the `.pub` file is used.
- The key is loaded into `ssh-agent` for each working session.
- BALTHASAR's host key is pinned in `known_hosts` using the fingerprint that
  was already compared against the Proxmox shell (Issue #19, step 5c).

## Rollback

Run by the administrator at the Proxmox shell:

- Revoke the key immediately: delete `/home/magi-ansible/.ssh/authorized_keys`.
- Remove the account: `userdel -r magi-ansible`.

Neither action affects root, the web interface, or other access.

## Approval

| Decision | Status |
| --- | --- |
| Interim model (A + E) | Approved by the administrator, 2026-12-03 |
| Account name `magi-ansible` | Approved by the administrator, 2026-12-03 |
| `authorized_keys` restrictions | Approved by the administrator, 2026-12-03 |
| Root access and root SSH settings | Unchanged, per administrator instruction (2026-12-03) |
| Later move to option D | Deferred; separate approval |

## Implementation Record

All steps were approved by the administrator before they were performed.

| Step | Action | Performed by | Result | State |
| --- | --- | --- | --- | --- |
| 1 | Checked for `sudo`, an existing account, `sshd` settings, and Python (read-only) | Administrator, Proxmox shell | See [Constraints](#constraints) | Administrator-observed |
| 2 | Generated the passphrase-protected `~/.ssh/magi_ed25519` key and loaded it into `ssh-agent` for 4 hours on a fixed socket | Administrator, own WSL terminal | Key generated and loaded. Public key fingerprint `SHA256:ivUNTP/thx//hqumdhnci1/uLMaxcQ7EO/hQ0jMUSnM` (ED25519); the agent lists the same fingerprint. Only the `.pub` file was read by the agent. | Administrator-observed; fingerprint agent-verified |
| 3 | Created `magi-ansible` (no password, no additional groups) and installed the public key with the approved `authorized_keys` restrictions | Administrator, Proxmox shell | Account created; password locked; `.ssh` and `authorized_keys` permissions set; installed key fingerprint matches | Administrator-observed |
| 4 | Pinned BALTHASAR's ED25519 host key in the workstation's `~/.ssh/known_hosts`, after confirming that a fresh scan matched the fingerprint verified in Issue #19, step 5c | Agent | Host key added; fingerprint matched | Agent-verified |
| 5 | Read-only login test: `ssh -i ~/.ssh/magi_ed25519.pub -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes -o PasswordAuthentication=no magi-ansible@10.10.10.11 'id; hostname -f; uname -r'` | Agent | Login succeeded with the MAGI key only. `uid=1000(magi-ansible) gid=1000(magi-ansible) groups=1000(magi-ansible)`; hostname `balthasar.magi.home.arpa`; kernel `7.0.14-30-pve` | Agent-verified |

Root access and root SSH settings were not changed. The `authorized_keys`
restrictions (source subnet and disabled forwarding) were not individually
tested.
