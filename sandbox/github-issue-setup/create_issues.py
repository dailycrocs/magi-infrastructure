#!/usr/bin/env python3
"""Create MAGI milestones and issues with gh. Run with --dry-run to preview."""
import subprocess, sys, json

REPO = "dailycrocs/magi-infrastructure"
DRY = "--dry-run" in sys.argv

NEW_MILESTONE = (
    "Evaluation & Final Research",
    "Repeat key tests, collect final results, document limitations, analyze "
    "findings, and complete the research paper and project demonstration.",
)

ISSUES = {
"Core Network & Firewall": [
("Configure SG2210P management, VLANs, and port plan",
"""Configure the TP-Link Omada SG2210P as the MAGI Layer 2 switch.

Tasks:
- Record the switch firmware version and update if required.
- Create VLANs 10, 20, 30, 66, 100, and 999.
- Assign the switch management address `10.10.10.2` on VLAN 10 only.
- Configure ports 1–8 and SFP 1–2 as documented in the switch port plan.
- Disable SFP 1–2 and assign unused ports to PARKING VLAN 999.
- Enable PoE+ only on the ports for ADAM and LILITH.
- Confirm the PoE budget against the SG2210P datasheet.
- Back up the switch configuration outside the repository.
- Document the final switch configuration.

Reference: docs/network/ip-vlan-plan.md"""),
("Migrate MELCHIOR to the router-on-a-stick VLAN trunk",
"""Move MELCHIOR from the temporary untagged LAN used during installation to
the router-on-a-stick design.

Tasks:
- Decide the ISP gateway mode (bridge/passthrough or double NAT).
- Document the migration order before making changes, including a temporary
  VLAN 10 access port and console fallback to avoid lockout.
- Create VLAN interfaces on `em0` for VLANs 10, 20, 30, 66, and 100.
- Assign VLAN 100 as WAN and VLAN 10 as MGMT.
- Leave the parent `em0` interface unassigned.
- Connect MELCHIOR to SG2210P port 1 and the ISP gateway to port 2.
- Confirm management access and Internet access from MGMT.
- Apply pending OPNsense firmware updates once WAN is working.

Reference: docs/network/ip-vlan-plan.md,
docs/network/melchior-opnsense-install.md"""),
("Configure per-VLAN DHCP, DNS, and NTP on MELCHIOR",
"""Provide the per-VLAN services defined in the IP and VLAN plan.

Tasks:
- Configure DHCP pools for each active VLAN as documented.
- Hand out ADAM as primary and LILITH as secondary DNS where applicable.
- Configure PENTEST to receive DHCP and DNS from MELCHIOR only.
- Configure NTP on MELCHIOR for internal VLANs.
- Configure static DHCP mappings where useful.
- Document the final service configuration.

Pi-hole may not be deployed yet; temporary use of MELCHIOR's resolver should
be documented.

Reference: docs/network/ip-vlan-plan.md"""),
("Implement default-deny inter-VLAN firewall rules",
"""Implement the inter-VLAN trust model on OPNsense.

Tasks:
- Implement the inter-VLAN matrix with default deny between VLANs.
- Restrict the OPNsense web interface and SSH to MGMT.
- Allow non-MGMT VLANs to reach MELCHIOR only for DHCP, DNS, and NTP.
- Add the disabled-by-default PENTEST Internet rule.
- Block inbound traffic from WAN-TRANSIT.
- Remove any temporary broad MGMT allow rules used during setup.
- Back up the configuration outside the repository.
- Document the implemented rules and any differences from the plan.

Reference: docs/network/ip-vlan-plan.md"""),
("Test inter-VLAN connectivity and isolation",
"""Verify that the implemented segmentation matches the design.

Tasks:
- Write a test plan with purpose, expected result, and procedure for each
  test.
- Test permitted flows (for example CLIENTS to DNS, MGMT to admin services).
- Test blocked flows (for example PENTEST to any other VLAN, INFRA to MGMT).
- Test that the PENTEST Internet rule is off by default.
- Record observed results with evidence (command output or screenshots).
- Document and fix any differences between expected and observed results.

Reference: docs/network/ip-vlan-plan.md, notes/methodology-plan.md"""),
("Establish OPNsense update and configuration backup procedure",
"""Define how MELCHIOR is kept updated and recoverable.

Tasks:
- Document the update procedure for minor and major OPNsense releases.
- Document where configuration backups are stored, outside the repository.
- Decide how often backups are taken.
- Test restoring a configuration backup.
- Document recovery steps if MELCHIOR fails."""),
("Design and configure secure remote administration",
"""Resolve the deferred remote administration and jump-host design.

Tasks:
- Decide the VPN technology (WireGuard or OpenVPN) and VPN subnet.
- Decide which VLANs VPN users may reach.
- Decide whether an administrator workstation or jump host is used for MGMT.
- Configure the VPN on OPNsense.
- Add the required WAN-TRANSIT inbound rule for the VPN only.
- Test remote access and confirm restricted VLANs remain unreachable.
- Update docs/network/ip-vlan-plan.md.

Reference: docs/network/ip-vlan-plan.md"""),
],
"Virtualization & Infrastructure Services": [
("Install Proxmox VE on BALTHASAR and CASPER",
"""Install the virtualization hosts.

Tasks:
- Install Proxmox VE on BALTHASAR and CASPER.
- Assign management addresses 10.10.10.11 and 10.10.10.12 on MGMT.
- Decide whether to form a cluster, including whether DOGMA acts as a
  QDevice for quorum.
- Configure package repositories and apply updates.
- Secure administrative access to the Proxmox web interface.
- Update the hardware inventory.

Reference: docs/hardware/inventory.md, docs/network/ip-vlan-plan.md"""),
("Configure VLAN-aware Proxmox networking",
"""Configure VM networking on BALTHASAR and CASPER.

Tasks:
- Configure a VLAN-aware bridge (for example vmbr0) on each host.
- Keep VLAN 10 untagged for host management.
- Confirm VMs can be placed in INFRA and PENTEST by VLAN tag.
- Confirm untagged VM interfaces are not used.
- Document the host network configuration.

Reference: docs/network/ip-vlan-plan.md"""),
("Decide internal DNS domain, Pi-hole upstream resolver, and NTP source",
"""Resolve the deferred DNS and time decisions.

Tasks:
- Decide the internal DNS domain (for example magi.home.arpa).
- Decide the Pi-hole upstream resolver (MELCHIOR or public resolver).
- Decide whether to use DNSSEC or DNS-over-TLS.
- Decide the NTP source.
- Update docs/network/ip-vlan-plan.md.

Reference: docs/network/ip-vlan-plan.md"""),
("Deploy primary and secondary Pi-hole on ADAM and LILITH",
"""Deploy DNS filtering for MAGI.

Tasks:
- Install the operating system on ADAM and LILITH.
- Assign 10.10.20.11 and 10.10.20.12 on INFRA.
- Install and configure Pi-hole on both nodes.
- Configure the upstream resolver chosen in the DNS decision issue.
- Keep configuration consistent between primary and secondary.
- Update DHCP to hand out ADAM and LILITH as DNS servers.
- Test DNS resolution and filtering from each permitted VLAN.
- Confirm PENTEST cannot query ADAM or LILITH."""),
("Set up DOGMA as the management and monitoring node",
"""Prepare DOGMA for its management and monitoring role.

Tasks:
- Install and harden the operating system.
- Assign 10.10.10.13 on MGMT.
- Configure SSH key-based administration.
- Install the base monitoring tools to be used for SNMP and health checks.
- Install os-net-snmp on OPNsense and confirm DOGMA can poll MELCHIOR.
- Document DOGMA's configuration.

Reference: docs/hardware/inventory.md"""),
("Evaluate and deploy directory services",
"""Decide whether MAGI needs directory services and deploy them if so.

Tasks:
- Decide whether directory services are needed (for example Active Directory
  or Samba AD) and what they will be used for.
- If needed, deploy the directory services VM in INFRA.
- Decide how directory DNS integrates with Pi-hole.
- Update firewall rules only for the services required.
- Document the decision and configuration."""),
("Define and implement MAGI backup strategy",
"""Protect MAGI systems and configurations.

Tasks:
- Decide what is backed up (VMs, Proxmox hosts, OPNsense, switch, Pi-hole).
- Decide the backup target and retention.
- Configure Proxmox VM backups.
- Test restoring at least one VM.
- Confirm no backups or secrets are stored in the repository.
- Document the backup and restore procedure."""),
],
"Security Monitoring & SIEM": [
("Compare SIEM platforms and select one for MAGI",
"""Select the SIEM platform.

Tasks:
- Compare candidate platforms (for example Wazuh, Security Onion, Elastic).
- Consider resource requirements on CASPER or BALTHASAR.
- Consider support for OPNsense, Linux, Proxmox, and Pi-hole logs.
- Consider the effort required for one administrator.
- Document the decision."""),
("Deploy the SIEM in INFRA",
"""Deploy the selected SIEM platform.

Tasks:
- Create the SIEM VM in INFRA with the required resources.
- Install and configure the SIEM.
- Restrict access to the SIEM interface to MGMT.
- Add firewall rules for log and agent traffic on the required ports only.
- Document the deployment."""),
("Forward OPNsense logs and enable Suricata",
"""Connect MELCHIOR to centralized monitoring.

Tasks:
- Configure remote syslog from OPNsense to the SIEM.
- Enable Suricata in IDS mode on the appropriate interfaces.
- Decide whether IPS mode will be used.
- Confirm firewall and Suricata events appear in the SIEM.
- Document the configuration."""),
("Enroll MAGI systems as monitored endpoints",
"""Collect logs from MAGI systems.

Tasks:
- Enroll BALTHASAR, CASPER, DOGMA, ADAM, LILITH, and infrastructure VMs.
- Confirm each system's events appear in the SIEM.
- Document which systems are monitored and how."""),
("Generate controlled events and verify detection",
"""Confirm that the SIEM detects relevant activity.

Tasks:
- Define controlled test events with expected alerts.
- Generate the events (for example failed logins, blocked inter-VLAN traffic).
- Compare expected and observed alerts.
- Record results with evidence.
- Document detection gaps and tuning changes.

Reference: notes/methodology-plan.md"""),
],
"Pentesting, Detection & Automation": [
("Build the isolated PENTEST environment on CASPER",
"""Create the isolated security testing environment.

Tasks:
- Deploy a Kali Linux VM in PENTEST.
- Deploy intentionally vulnerable target VMs in PENTEST.
- Confirm PENTEST is isolated from all other VLANs.
- Confirm the PENTEST Internet rule is off except during tool updates.
- Document the environment.

All testing is limited to systems created for testing inside MAGI."""),
("Define repeatable security test cases",
"""Create the security tests used to evaluate MAGI.

Tasks:
- Define each test's purpose, procedure, and expected detection.
- Cover reconnaissance, exploitation, and segmentation-bypass attempts.
- Make tests repeatable from documented steps.

Reference: notes/methodology-plan.md"""),
("Run security tests and validate detections",
"""Evaluate MAGI's detection capability.

Tasks:
- Run each defined test case.
- Record expected and observed detections.
- Collect evidence (alerts, logs, screenshots).
- Document detection gaps and any tuning applied."""),
("Create health-check and service monitoring scripts",
"""Automate routine monitoring from DOGMA.

Tasks:
- Write scripts to check system availability and key services.
- Store reusable scripts in scripts/.
- Schedule the checks.
- Test that unavailable systems or services are identified.
- Document the scripts."""),
("Configure alert notifications",
"""Notify the administrator of important events.

Tasks:
- Choose a notification method.
- Send notifications for health-check failures and selected SIEM alerts.
- Avoid storing notification credentials in the repository.
- Test notifications."""),
("Automate selected administrative tasks",
"""Reduce routine administrative work.

Tasks:
- Identify tasks that are safe to automate (for example configuration backups
  and reports).
- Implement and schedule the automation.
- Keep important security actions under administrator control.
- Test and document each automated task."""),
],
"Evaluation & Final Research": [
("Repeat key tests and collect final results",
"""Collect the final project results.

Tasks:
- Repeat the segmentation, detection, and automation tests.
- Confirm results are reproducible from the documented configuration.
- Organize evidence for the research paper.

Reference: notes/methodology-plan.md"""),
("Document limitations and remaining decisions",
"""Record what MAGI does not yet do.

Tasks:
- Document project limitations.
- Document deferred decisions that remain open.
- Document possible future work, such as GEHIRN and the AI VLAN."""),
("Write the MAGI research paper",
"""Complete the research paper in paper/.

Tasks:
- Write the introduction, related work, method, results, discussion, and
  conclusions chapters.
- Complete the bibliography.
- Report only verified results.
- Disclose agent-assisted work as required."""),
("Prepare the MAGI project demonstration",
"""Prepare the final demonstration.

Tasks:
- Decide what will be demonstrated.
- Prepare a demonstration script.
- Rehearse the demonstration."""),
],
}


def gh(*args):
    if DRY:
        print("gh", *args[:4], "...")
        return ""
    return subprocess.run(["gh", *args], check=True, capture_output=True,
                          text=True).stdout


existing = json.loads(gh("api", f"repos/{REPO}/milestones?state=all") or "[]")
names = {m["title"] for m in existing}
if NEW_MILESTONE[0] not in names:
    gh("api", f"repos/{REPO}/milestones", "-f", f"title={NEW_MILESTONE[0]}",
       "-f", f"description={NEW_MILESTONE[1]}")

for milestone, issues in ISSUES.items():
    for title, body in issues:
        out = gh("issue", "create", "-R", REPO, "-t", title, "-b", body,
                 "-m", milestone)
        print(out.strip() or f"[{milestone}] {title}")

for m in existing:
    if m["title"] == "Scope, Research, Architecture" and m["open_issues"] == 0:
        gh("api", "-X", "PATCH", f"repos/{REPO}/milestones/{m['number']}",
           "-f", "state=closed")
        print("Closed milestone: Scope, Research, Architecture")
