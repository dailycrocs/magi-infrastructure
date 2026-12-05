# Experiment: Read-Only Ansible Health Check

**Status: first run passed on 2026-12-05.** Prepared by the AI agent on
2026-12-04 for the Automation objective (Issue #22 demonstration) and run in
check mode with administrator approval; see the results at the end.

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

1. Install Ansible on the control node (WSL). On 2026-12-05 the
   administrator installed Ubuntu 22.04's package with
   `sudo apt install ansible-core` (ansible-core 2.12.0, Python 3.10.12);
   `pip` and `venv` are not available on this WSL installation.
2. Load the MAGI key:
   `ssh-agent -a ~/.ssh/magi-agent.sock`, then
   `SSH_AUTH_SOCK=~/.ssh/magi-agent.sock ssh-add ~/.ssh/magi_ed25519`
   (in the administrator's own terminal)
3. From this directory:
   ```sh
   SSH_AUTH_SOCK=~/.ssh/magi-agent.sock ansible-playbook healthcheck.yml --check --diff
   ```
4. Expected: every assertion reports success, and no task reports
   `changed`.

Note: if every host in the first play fails an assertion, Ansible stops
before the BALTHASAR play. Fix the reported problem and run it again.

## What the Experiment Demonstrated

### Run 1: 2026-12-05, 10:04:54 UTC (02:04 PST), agent-verified

Command (from this directory, approved by the administrator):
`SSH_AUTH_SOCK=~/.ssh/magi-agent.sock ansible-playbook healthcheck.yml --check --diff`

| Check | Result |
| --- | --- |
| Reachability | MELCHIOR, SG2210P, BALTHASAR, `wazuh`: all OK |
| Isolation | `10.10.66.1`: no reply, so F3 holds |
| Web interfaces | OPNsense 200, Proxmox 200, Wazuh dashboard 302 (redirect to login) |
| BALTHASAR services | `pveproxy`, `pvedaemon`, `pve-cluster`, `pvestatd`, `sshd`, `chrony`, `wazuh-agent`: all `active` |
| Failed units | None |
| Root file system | 26.9% used (limit 85%) |
| Host facts | Debian 13, kernel `7.0.14-32-pve`, up 1 day 3:10 |
| Recap | `balthasar` ok=7, `localhost` ok=6; **changed=0**, unreachable=0, failed=0 on both |
| Run time | 13.7 s wall clock |

**Defect found and fixed before the successful run:** `ansible.cfg` contained
`log_path =` with an empty value, intended to mean "no log file". Ansible
2.12 interprets it as the current directory and aborts at start-up
(`IsADirectoryError`) before connecting to any host. The line was removed;
logging is off by default.

### Run 2: 2026-12-05, 12:31:19 UTC (04:31 PST), agent-verified

Same command, after the hardware was moved to the rack and powered back on
(Issue #25). BALTHASAR had been up for about 2 minutes.

| Check | Result |
| --- | --- |
| `localhost` checks (reachability, F3 isolation, web interfaces) | All assertions passed (ok=6, failed=0); individual status codes were not captured in this run's output |
| BALTHASAR services | `pveproxy`, `pvedaemon`, `pve-cluster`, `pvestatd`, `sshd`, `chrony`, `wazuh-agent`: all `active` |
| Failed units | None |
| Root file system | 26.9% used (unchanged) |
| Host facts | Debian 13, kernel `7.0.14-32-pve` (unchanged), up 2 min |
| Recap | `balthasar` ok=7, `localhost` ok=6; **changed=0**, unreachable=0, failed=0 on both |
| Run time | Not measured |

**Comparison with run 1:** identical results; the rack move changed nothing
the health check observes.
