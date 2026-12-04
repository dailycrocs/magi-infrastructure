# Experiment: Read-Only Ansible Health Check

**Status: written, not yet run.** Prepared by the AI agent on 2026-12-04 for
the Automation objective (Issue #22 demonstration). It has not been executed
against any MAGI system. Ansible is not yet installed on the control node.

## What Is Being Tested

Whether a small Ansible playbook can check MAGI's health from the
administrator workstation **without changing anything**:

| Check | From | Pass condition |
| --- | --- | --- |
| Reachability | Control node (MGMT) | MELCHIOR, the switch, BALTHASAR, and `wazuh` reply to ping |
| Isolation | Control node (MGMT) | MELCHIOR's PENTEST address `10.10.66.1` does **not** reply (rule F3) |
| Web interfaces | Control node | OPNsense, Proxmox, and the Wazuh dashboard answer HTTPS (status code only, no login) |
| Services | BALTHASAR, as `magi-ansible` | `pveproxy`, `pvedaemon`, `pve-cluster`, `pvestatd`, `sshd`, `chrony`, `wazuh-agent` are `active` |
| Failed units | BALTHASAR | `systemctl --failed` is empty |
| Disk | BALTHASAR | Root file system below 85% used |

## Why It Is Relevant

This is the Automation objective in its safest form: it replaces a manual
round of pings and web-interface checks with one repeatable command, and it
also re-tests an isolation control (F3) every time it runs.

## Safety Review

Per `AGENTS.md`, each task was reviewed individually, and check mode is not
treated as a guarantee:

- Only these modules are used: `command` (with read-only commands: `ping`,
  `systemctl is-active`, `systemctl --failed`, `uptime`), `uri` (HTTP GET),
  `set_fact`, `debug`, and `assert`, plus fact gathering.
- No `become`: everything runs as the unprivileged `magi-ansible` account,
  which cannot change system state.
- No secrets are used or printed. Web checks do not log in.
- `command` tasks set `changed_when: false`, and `check_mode: false` so that
  they actually run (read-only) under `--check`. Without that, Ansible would
  skip them in check mode and report nothing.

## How to Reproduce

Each step requires administrator approval.

1. Install Ansible on the control node (WSL), for example
   `pipx install ansible-core`. This is a package installation on the
   workstation.
2. Load the MAGI key:
   `SSH_AUTH_SOCK=~/.ssh/agent/magi.sock ssh-add -t 4h ~/.ssh/magi_ed25519`
3. From this directory:
   ```sh
   SSH_AUTH_SOCK=~/.ssh/agent/magi.sock ansible-playbook healthcheck.yml --check --diff
   ```
4. Expected: every assertion reports success, and no task reports
   `changed`.

Note: if every host in the first play fails an assertion, Ansible stops
before the BALTHASAR play. Fix the reported problem and run it again.

## What the Experiment Demonstrated

To be filled in after the first approved run. Record the result, the run
time, and whether any task reported `changed`, which would be a defect.
