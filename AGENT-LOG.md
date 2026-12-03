# MAGI Agent Log

This file records substantial work completed with the assistance of an
AI or coding agent and the verification performed before that work was accepted.

Coding agents should follow the logging requirements defined in
[`AGENTS.md`](AGENTS.md).

An entry should only be added when the work meets the substantial-contribution
criteria defined in `AGENTS.md`.

Routine Git operations, minor edits, navigation, and other insignificant agent
activity are not recorded here.

| Date | Issue | What the agent did | What I checked |
|------|-------|--------------------|----------------|
| 2026-10-03 | #7 Create preliminary IP and VLAN plan | Proposed and documented the preliminary VLAN IDs, IPv4 subnets, gateways, system placement, SG2210P port plan, default inter-VLAN trust rules, and deferred decisions in `docs/network/ip-vlan-plan.md`; updated `docs/hardware/initial-architecture.md` to reference the plan. | Reviewed the VLAN IDs and subnet assignments, system placement, SG2210P port assignments, Proxmox native/tagged VLAN design, inter-VLAN trust rules, and deferred decisions. Documentation/design review only; not tested on hardware. |
| 2026-11-27 | #14 Finalize and install firewall platform on MELCHIOR | Researched current pfSense and OPNsense releases, including the pfSense 26.10 CE/Plus merge, and documented the requirements, comparison, assessment, and recorded OPNsense decision in `docs/network/firewall-platform.md`; wrote the MELCHIOR pre-wipe checklist, OPNsense installation steps, initial management access steps, and router-on-a-stick next steps in `docs/network/melchior-opnsense-install.md`; updated `docs/network/ip-vlan-plan.md`, `docs/hardware/inventory.md`, `docs/hardware/initial-architecture.md`, and `README.md` for the OPNsense decision, network documentation links, current milestone, and repository structure. | Reviewed the pfSense and OPNsense comparison and assessment and selected OPNsense; reviewed the pre-wipe checklist, the installation and initial access steps, and the README and documentation updates. Documentation/design review only; the checklist and installation have not yet been performed on MELCHIOR. |
| 2026-12-02 | #16 Add CLAUDE.md and agent wiki/Ansible conventions | Performed a read-only assessment of the repository, branches, issues, milestones, and wiki; created `CLAUDE.md` (imports `AGENTS.md`; adds configuration-state tracking, system status, BALTHASAR storage decision, infrastructure safety gates, secrets handling, Ansible and research conventions); added pull-request, GitHub Wiki, and Ansible conventions to `AGENTS.md`; extended `.gitignore` for secrets, device configuration exports, and Ansible runtime files; documented Monitoring, Automation, Governance, and Isolation as project objectives in `README.md`. After review, applied corrections: marked the BALTHASAR storage decision as planned rather than implemented, limited the dedicated `magi_ed25519` key to infrastructure administration while permitting existing GitHub authentication, and required suppressed diff/log output for secret-bearing Ansible tasks in `AGENTS.md` and `CLAUDE.md`. | Reviewed all five changed files in PR #17 (`CLAUDE.md`, `AGENTS.md`, `.gitignore`, `README.md`, `AGENT-LOG.md`) with assistance from ChatGPT, covering the project instructions, GitHub workflow, infrastructure safety requirements, secret-handling rules, project objectives, and configuration-state accuracy. Requested the corrections listed and approved changing "Work only on the current branch" to "Work only on the branch for the current issue." Documentation and code-diff review only; no live infrastructure testing was performed. |
