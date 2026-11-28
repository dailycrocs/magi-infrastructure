# GitHub Issue Setup

## What Is Being Tested

A one-time script that creates the planned MAGI GitHub issues for each
project milestone using the GitHub CLI (`gh`).

The script:

- Creates the **Evaluation & Final Research** milestone if it does not exist.
- Creates 29 issues across the Core Network & Firewall, Virtualization &
  Infrastructure Services, Security Monitoring & SIEM, Pentesting, Detection &
  Automation, and Evaluation & Final Research milestones.
- Closes the **Scope, Research, Architecture** milestone if it has no open
  issues.

## Why It Is Relevant to MAGI

Project work is tracked through GitHub milestones and issues, as described in
[`notes/methodology-plan.md`](../../notes/methodology-plan.md). The script
creates the planned issue backlog for the remaining project phases in one step.

## How to Reproduce

Requirements: Python 3 and `gh`, logged in with `gh auth login`.

Preview without making changes:

```
python3 create_issues.py --dry-run
```

Create the milestone and issues:

```
python3 create_issues.py
```

Run it only once. The milestone step is skipped if the milestone exists, but
issues are not checked for duplicates.

No credentials are stored in the script. `gh` keeps its login token outside
the repository.

## What It Demonstrated

Not yet run against GitHub. A dry run confirmed that all 29 issues are
generated.
