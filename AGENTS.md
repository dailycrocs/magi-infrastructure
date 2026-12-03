# Instructions for Coding Agents

These instructions apply to AI and coding agents working on the
MAGI Infrastructure project.

- Work only on the branch for the current issue.
- Never commit directly to `main`.
- One GitHub issue should correspond to one branch. Name branches
  `<issue-number>-<short-slug>`.
- Make one commit per meaningful change.
- Do not batch unrelated changes into one commit.
- Do not merge until the user confirms the work has been reviewed.
- Ask the user what was personally verified before adding `Checked:` statements.
- Never invent verification results.
- Experimental scripts belong in `sandbox/`.
- Reusable MAGI scripts belong in `scripts/`.
- Do not commit credentials, tokens, passwords, private keys, or other secrets.
- Keep documentation updated when a change affects project behavior or design.
- Before making substantial changes, inspect the relevant existing files and
  explain the proposed changes to the user.

## Pull Requests

- All changes reach `main` through a GitHub pull request.
- Each pull request references its issue and summarizes what changed, what
  was verified, and any open items.
- Agents may open pull requests but must never merge them. The user reviews
  and merges.
- Do not enable branch protection, change repository settings, or perform
  bulk issue or milestone changes without the user's approval.

## GitHub Wiki

The GitHub Wiki is a separate Git repository, cloned locally as
`../magi-infrastructure.wiki`.

- Run `git status` in the wiki repository before pulling, merging, or
  editing. Never discard, overwrite, or stash existing wiki work without the
  user's approval.
- Synchronize only by fast-forward when the working tree is clean.
- Page purposes:
  - `Home` — project summary and current milestone.
  - `Log` — dated project progress and decisions.
  - `Design` — design decisions, reasoning, and rejected alternatives.
  - `Results` — verified measurements and test results only.
  - `Reading` — reviewed research sources only.
  - `Appendix` — side research and experiments.
- Update the wiki when merged work changes the project's design, status, or
  results.
- Show wiki changes to the user for review before committing and pushing
  them.

## Ansible

Ansible is the preferred method for reproducible MAGI configuration.

- Ansible content lives in the top-level `ansible/` directory.
- Inventory is derived from `docs/network/ip-vlan-plan.md` and
  `docs/hardware/inventory.md`.
- Secrets are stored with `ansible-vault` or outside the repository. Never
  commit plaintext secrets or vault passwords.
- Run playbooks with `--check --diff` first and present the result before
  applying.
- Suppress diff and log output for secret-bearing tasks and sensitive
  configuration content by setting `diff: false` and `no_log: true` on those
  tasks. Never present or record such output in reviews, logs, or
  documentation.
- Apply changes to live systems only with the user's explicit approval.
  Check mode does not replace configuration backups, rollback procedures, or
  human approval.
- Prefer idempotent modules over `shell` and `command` tasks.
- Do not configure automatic upgrades on Proxmox hosts.
- New Ansible approaches or tools are tested in `sandbox/` first and promoted
  to `ansible/` through a separate issue.

## Agent Logging

`AGENT-LOG.md` records substantial work performed with the assistance of an
AI or coding agent.

Agents should update `AGENT-LOG.md` when they make a substantial contribution
to the MAGI project, such as:

- Creating or significantly modifying scripts or code.
- Implementing a project feature or service.
- Performing substantial configuration or automation work.
- Creating or significantly changing technical project artifacts.
- Assisting with testing, troubleshooting, or validation that materially
  affects the project.

Do not add an `AGENT-LOG.md` entry for routine tasks such as:

- Git commands or branch management.
- Navigating the repository.
- Minor wording or formatting changes.
- Small documentation corrections.
- Read-only research or repository inspection.

Each substantial entry should describe:

- The GitHub issue or task being worked on.
- What the agent contributed.
- Which files or components were changed.
- What the user personally reviewed, tested, or verified.

Never claim that the user tested or verified something unless the user
explicitly confirms that verification.
