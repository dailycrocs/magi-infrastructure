# Candidate Sources for the MAGI Paper (Pending Review)

**Status: candidates only.** These sources were identified by the AI agent on
2026-12-04 from web searches. Citation details were checked against publisher
or catalogue pages where noted, but **no source has been read or reviewed by
the administrator yet.** Following [`README.md`](README.md), a source is added
to `paper/bib/references.bib` only after the administrator has opened it,
reviewed it, and confirmed its citation details.

For each source: open it, decide whether to use it, and mark the
**Administrator review** line. Sources that are kept should get their own
note in this directory using the suggested format in `README.md`.

## Proposed Use in the Paper

| Paper section | Sources |
| --- | --- |
| Background: network segmentation and firewalls | S1, S6, S7, S8 |
| Background: virtualization security | S5 |
| Background: logging and SIEM | S2, S3, S11, S12 |
| Background: security testing | S4 |
| Related work: cyber ranges and testbeds | S9, S10 |
| Related work: open-source SIEM evaluations | S12, S11 |
| Method (product facts) | V1–V7 |

## Administrator Review (2026-12-05)

The administrator reviewed the shortlisted sources on 2026-12-05 and decided
that all eight should be used. The checkboxes below could not be ticked in
the administrator's viewer, so the decision is recorded here. Citation
details were then confirmed against Crossref and added to
`paper/bib/references.bib`: S1, S2, S4, S5, S9, S10, S11, and S12. The
deferred sources (S3, S6, S7, S8) are not used: on 2026-12-05 the
administrator agreed to omit them because of the page budget.

## Review Shortlist (Proposed 2026-12-04)

The Related Work chapter has a budget of about two pages, so the following
eight sources are proposed for review first, in priority order. Each has an
open copy or a free NIST page, so each can be reviewed in about 10–15
minutes.

| Priority | Source | Planned use in Related Work |
| --- | --- | --- |
| 1 | S9 Yamin et al. (2020) | Cyber ranges: taxonomy; few papers define evaluation methods |
| 2 | S10 Ukwandu et al. (2020) | Cyber ranges: types and scope; MAGI as a small, single-administrator range |
| 3 | S12 Manzoor et al. (2024) | Open-source SIEM at small scale; closest to the choice of Wazuh |
| 4 | S11 González-Granadillo et al. (2021) | SIEM functions and trends |
| 5 | S1 NIST SP 800-41r1 | Default-deny firewall policy and segmentation |
| 6 | S5 NIST SP 800-125 | Separating the hypervisor's management interface from VM networks |
| 7 | S4 NIST SP 800-115 | Safe, isolated security testing |
| 8 | S2 NIST SP 800-92 | Centralized log management |

Deferred, to be cited only if space allows: S3 (draft only), S6 (Discussion
contrast), S7, and S8. Vendor documentation (V1–V7) supports product facts in
the Method chapter and does not need full review notes.

## Standards and Government Guidance

### S1. NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy

- Authors: Karen Scarfone, Paul Hoffman
- Year: 2009 (September)
- Publisher: National Institute of Standards and Technology
- DOI: 10.6028/NIST.SP.800-41r1
- URL: https://csrc.nist.gov/pubs/sp/800/41/r1/final
- Relevance: Firewall types, policy design, and default-deny rule sets. Supports MAGI's default-deny inter-VLAN policy and rule ordering.
- Note: An older publication, but still the current NIST firewall guide.
- Administrator review: ☐ use ☐ reject

### S2. NIST SP 800-92, Guide to Computer Security Log Management

- Authors: Karen Kent, Murugiah Souppaya (confirmed on the NIST CSRC page, 2026-12-04)
- Year: 2006 (September)
- DOI: 10.6028/NIST.SP.800-92
- URL: https://csrc.nist.gov/pubs/sp/800/92/final
- Relevance: Centralized log collection and analysis. Supports the SIEM design and the forwarding of firewall logs.
- Administrator review: ☐ use ☐ reject

### S3. NIST SP 800-92 Rev. 1 (Initial Public Draft), Cybersecurity Log Management Planning Guide

- Year: 2023 (October 11), **draft**
- DOI: 10.6028/NIST.SP.800-92r1.ipd
- URL: https://csrc.nist.gov/pubs/sp/800/92/r1/ipd
- Relevance: Modern log management planning. If cited, it must be identified as a draft. No final version was found on 2026-12-04.
- Administrator review: ☐ use ☐ reject

### S4. NIST SP 800-115, Technical Guide to Information Security Testing and Assessment

- Authors: Karen Scarfone, Murugiah Souppaya, Amanda Cody, Angela Orebaugh
- Year: 2008 (September)
- DOI: 10.6028/NIST.SP.800-115
- URL: https://csrc.nist.gov/pubs/sp/800/115/final
- Relevance: Planning and performing security tests safely. Supports the isolated PENTEST design and the scenario-based evaluation.
- Administrator review: ☐ use ☐ reject

### S5. NIST SP 800-125, Guide to Security for Full Virtualization Technologies

- Authors: Karen Scarfone, Murugiah Souppaya, Paul Hoffman (author order varies between NIST pages)
- Year: 2011 (January)
- DOI: 10.6028/NIST.SP.800-125
- URL: https://csrc.nist.gov/pubs/sp/800/125/final
- Relevance: Hypervisor security, VM isolation, and virtual networking. Supports the separation of the hypervisor's management interface from VM networks and the VLAN tagging of VMs.
- Administrator review: ☐ use ☐ reject

### S6. NIST SP 800-207, Zero Trust Architecture

- Authors: Scott Rose, Oliver Borchert, Stu Mitchell, Sean Connelly
- Year: 2020 (August)
- DOI: 10.6028/NIST.SP.800-207
- URL: https://csrc.nist.gov/pubs/sp/800/207/final
- Relevance: Contrast between perimeter segmentation and zero trust. Useful for the Discussion (MAGI uses segmentation and is not zero trust; least-privilege MGMT rules are future work).
- Administrator review: ☐ use ☐ reject

### S7. CIS Critical Security Controls, Version 8.1

- Author: Center for Internet Security
- Year: 2024 (August)
- URL: https://www.cisecurity.org/controls
- Relevance: Control 8 (Audit Log Management), Control 12 (Network Infrastructure Management), and Control 13 (Network Monitoring and Defense). Maps MAGI's controls to a recognized framework.
- Administrator review: ☐ use ☐ reject

### S8. IEEE Std 802.1Q-2022, Bridges and Bridged Networks

- Author: IEEE
- Year: 2022 (approved 21 September 2022; published 22 December 2022)
- DOI: not confirmed; check IEEE Xplore
- Relevance: The VLAN tagging standard behind the router-on-a-stick trunk.
- Note: A paywalled standard. Citing it for the definition of VLAN tagging is normal practice, even without reading the full 2,163 pages.
- Administrator review: ☐ use ☐ reject

## Peer-Reviewed Literature

### S9. Cyber ranges and security testbeds: Scenarios, functions, tools and architecture

- Authors: Muhammad Mudassar Yamin, Basel Katt, Vasileios Gkioulos
- Year: 2020
- Journal: Computers & Security, vol. 88, article 101636
- DOI: 10.1016/j.cose.2019.101636
- Open copy: http://hdl.handle.net/11250/2636931 (NTNU accepted manuscript)
- Relevance: A systematic review of 100 cyber range and testbed papers, with a taxonomy. Positions MAGI as a small-scale, single-administrator range. The review notes that only 8 papers described evaluation techniques, which supports MAGI's emphasis on defined evaluation scenarios.
- Administrator review: ☐ use ☐ reject

### S10. A Review of Cyber-Ranges and Test-Beds: Current and Future Trends

- Authors: Elochukwu Ukwandu, Mohamed Amine Ben Farah, Hanan Hindy, et al. (10 authors)
- Year: 2020 (December)
- Journal: Sensors, vol. 20, no. 24, article 7148
- DOI: 10.3390/s20247148
- Open access: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7764257/
- Relevance: A taxonomy of cyber ranges by type, technology, and training scope. Supports the Related Work comparison.
- Administrator review: ☐ use ☐ reject

### S11. Security Information and Event Management (SIEM): Analysis, Trends, and Usage in Critical Infrastructures

- Authors: Gustavo González-Granadillo, Susana González-Zarzosa, Rodrigo Diaz
- Year: 2021 (July)
- Journal: Sensors, vol. 21, no. 14, article 4759
- DOI: 10.3390/s21144759
- Open access: https://www.mdpi.com/1424-8220/21/14/4759
- Relevance: SIEM functions, products, and trends. Background for the Monitoring objective.
- Administrator review: ☐ use ☐ reject

### S12. Cybersecurity on a budget: Evaluating security and performance of open-source SIEM solutions for SMEs

- Authors: Jawad Manzoor, Abdul Waleed, Abdul Fareed Jamali, Ammar Masood (confirmed in Crossref, 2026-12-05)
- Year: 2024
- Journal: PLoS ONE, vol. 19, no. 3, article e0301183 (PMID 38547149)
- Open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC10977669/
- DOI: 10.1371/journal.pone.0301183 (confirmed in PubMed, 2026-12-04)
- Relevance: An evaluation of open-source SIEMs for small organizations, including performance (events per second). Closest to MAGI's choice of Wazuh at small scale.
- Administrator review: ☐ use ☐ reject

## Vendor Documentation (for Product Facts in the Method Chapter)

These support factual statements such as versions, requirements, and
installation procedures. They are cited as online documentation, with the
access date.

| # | Source | URL | Used for |
| --- | --- | --- | --- |
| V1 | Wazuh documentation, Quickstart (4.14) | https://documentation.wazuh.com/current/quickstart.html | Supported OS, hardware requirements, installation assistant |
| V2 | OPNsense documentation | https://docs.opnsense.org/ | VLANs, firewall rules, logging |
| V3 | Proxmox VE Administration Guide | https://pve.proxmox.com/pve-docs/ | VLAN-aware bridge, storage, VM settings |
| V4 | Ansible documentation | https://docs.ansible.com/ | Check mode, privilege escalation (`become`) |
| V5 | Rapid7, Metasploitable 2 | https://docs.rapid7.com/metasploit/metasploitable-2/ | Target VM description |
| V6 | Kali Linux documentation | https://www.kali.org/docs/ | Attacker VM, image verification |
| V7 | Netgate, "pfSense at 20" announcement | (URL recorded in `docs/network/firewall-platform.md` research) | pfSense 26.10 edition change, used in the platform comparison |

## Searched but Not Recommended Yet

- Peer-reviewed papers that evaluate Wazuh specifically: the results were
  mostly regional journals, theses, and blog write-ups of uncertain review
  status. If one is wanted, search IEEE Xplore or the ACM Digital Library.
- Peer-reviewed papers on cybersecurity home labs for education: the results
  were capstones and practitioner guides. An optional follow-up search in
  ACM *Transactions on Computing Education* or *IEEE Transactions on
  Education*.
