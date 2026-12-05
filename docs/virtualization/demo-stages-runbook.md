# Runbook: Stages K, T, and W4 (Issue #22)

This runbook prepares the remaining live stages of the
[demo VMs plan](demo-vms-plan.md):

- **K:** the `kali` VM
- **T:** the `target` VM (Metasploitable 2)
- **W4:** MELCHIOR firewall logs forwarded to Wazuh

## Status

**Prepared, not executed.** Written by the AI agent on 2026-12-04 while the
administrator was away. Nothing in this document has been run. **Each stage
requires the administrator's explicit approval before it starts.** Version
numbers and checksums are confirmed at execution time.

## Common Rules

- One stage at a time. Before each stage, confirm that the
  [health checks](#pre-stage-health-check) pass.
- Take a Proxmox snapshot before installing software inside a VM.
- Never record credentials in the repository or in screenshots. Use the
  `read -rs` method for any secret typed at a shell (see the
  credential-handling lesson in the plan).
- Stop and report if any output differs from what this runbook expects.

## Pre-Stage Health Check

Read-only, run by the agent from WSL with approval:

- Ping MELCHIOR `10.10.10.1`, BALTHASAR `10.10.10.11`, and `wazuh`
  `10.10.20.20`: all reply.
- Ping `10.10.66.1`: no reply (F3 still blocks).
- In OPNsense, search System → Log Files → General for `watchdog`. There
  should be no entries after 2026-12-04 03:40 (administrator-observed).

---

## Stage K: `kali` VM (VMID 661)

### K1. Download and Verify the Installer ISO

The latest release was Kali **2026.3** at the time of writing (kali.org
release blog). Confirm the current release and file name on
<https://www.kali.org/get-kali/#kali-installer-images>. Use the
**Installer** image, 64-bit, not "Everything" and not "NetInstaller".

**Checksum, verified at execution time:**

1. The agent downloads `SHA256SUMS` and `SHA256SUMS.gpg` for the release
   from `https://cdimage.kali.org/kali-<version>/` to a new, empty scratch
   directory on WSL. This is read-only and needs approval.
2. The agent imports Kali's archive signing key from
   `https://archive.kali.org/archive-key.asc`. The administrator compares
   its fingerprint with the one published in Kali's documentation
   ("Downloading Kali Linux", verifying the ISO).
3. The agent runs `gpg --verify SHA256SUMS.gpg SHA256SUMS` and reports the
   line for `kali-linux-<version>-installer-amd64.iso`.

**Download to BALTHASAR** (administrator, Proxmox web interface):
local (balthasar) → ISO Images → **Download from URL**:

| Field | Value |
| --- | --- |
| URL | `https://cdimage.kali.org/kali-<version>/kali-linux-<version>-installer-amd64.iso` |
| Hash algorithm | SHA-256 |
| Checksum | The verified value from step 3 |

Expected result: the task ends in **TASK OK** after the checksum lines.
Afterwards the agent confirms the hash with a read-only `sha256sum` over SSH,
as was done for the Ubuntu ISO.

Space: about 4–5 GB on `local`. Estimated free space is about 59 GB: 67.7 GB
at 7% used before the Ubuntu ISO, minus 3.8 GB for that ISO. Check it in the
Proxmox storage summary before downloading.

### K2. Create VM 661

Create VM:

| Tab | Setting |
| --- | --- |
| General | VM ID **661**, name **kali** |
| OS | The Kali ISO; Linux 6.x/7.x kernel |
| System | Machine **q35**, SeaBIOS, VirtIO SCSI single, Qemu Agent ✅ |
| Disks | SCSI, **local-lvm**, **30** GiB, Discard ✅, IO thread ✅, SSD emulation ✅ |
| CPU | 1 socket, **2** cores, type **host** |
| Memory | **3072** MiB |
| Network | **vmbr0**, VLAN tag **66**, VirtIO, Firewall ❌ |
| Confirm | Start after created ❌. Send a screenshot of this tab before Finish. |

**Check before Finish:** `net0` shows `tag=66`. A missing tag would place
the VM in MGMT, the most trusted VLAN.

### K3. Install Kali (Proxmox Console)

| Installer step | Value |
| --- | --- |
| Boot menu | **Graphical install** |
| Network autoconfiguration | Fails or is skipped; choose **Configure network manually** |
| IP address | `10.10.66.10/24` |
| Gateway | `10.10.66.1` |
| Name server | `10.10.66.1`. It will not answer, because PENTEST has no pass rules, but the installer requires a value. |
| Hostname / domain | `kali` / blank |
| User | A generic full name; username and password chosen by the administrator and stored outside the repository |
| Partitioning | Guided, entire disk, all files in one partition |
| Software selection | Defaults (desktop and the default tool set from the ISO) |
| Network mirror | **No.** PENTEST has no Internet access by design. If the installer reports that it cannot reach a mirror, continue without one. |
| GRUB | Install to the primary drive (`/dev/sda`) |

Expected: installation completes from the ISO alone, then reboots to the
login screen.

**After installation:**

- Detach the ISO: Hardware → CD/DVD Drive → **Do not use any media**.
- Take a snapshot named `kali-clean`.
- From the Kali console: `ping -c 3 10.10.66.1` should **fail**, because
  PENTEST has no pass rules, not even to its gateway. This is part of
  scenario S4.

**Rollback:** stop VM 661, then More → Remove (purge its disks).

---

## Stage T: `target` VM, Metasploitable 2 (VMID 662)

Metasploitable 2 is intentionally vulnerable. **It must never be attached to
any VLAN other than 66.** Its default credentials are public. They are
documented by Rapid7 and are not recorded here.

### T1. Download

Official sources, as linked from Rapid7's Metasploitable 2 documentation:
<https://sourceforge.net/projects/metasploitable/files/Metasploitable2/>.
The file is `metasploitable-linux-2.0.0.zip`, 865.1 MB, dated 2019-08-19.

**Only a weak checksum is published.** Rapid7's page lists none, and
there is no signature. SourceForge publishes an MD5 for the file in the
project's file feed (`https://sourceforge.net/projects/metasploitable/rss?path=/`),
retrieved 2026-12-04:

```
abb0a95bd4422397ed235a7284e2ed7f  metasploitable-linux-2.0.0.zip
```

This MD5 detects a corrupted or truncated download. It does **not**
establish authenticity: it is unsigned, served by the same host as the file,
and MD5 is not collision-resistant. Mitigation: download only from the
official SourceForge project over HTTPS, check the MD5, record our own
SHA-256 so later use can be checked against it, and run the image only in
PENTEST, which has no route anywhere.

In the BALTHASAR shell (Proxmox web interface → balthasar → Shell, root):

```sh
mkdir -p /root/msf2 && cd /root/msf2 && \
wget -O metasploitable-linux-2.0.0.zip \
  'https://sourceforge.net/projects/metasploitable/files/Metasploitable2/metasploitable-linux-2.0.0.zip/download' && \
echo 'abb0a95bd4422397ed235a7284e2ed7f  metasploitable-linux-2.0.0.zip' | md5sum -c - && \
sha256sum metasploitable-linux-2.0.0.zip
```

Expected result: `metasploitable-linux-2.0.0.zip: OK`, followed by the
SHA-256. If `md5sum` reports `FAILED`, stop: do not extract or use the file.
Record the MD5 result and the printed SHA-256 in the results table. **Extract without
installing new packages:** Proxmox does not ship `unzip`, but Python 3 is
present.

```sh
cd /root/msf2 && python3 -m zipfile -e metasploitable-linux-2.0.0.zip . && find . -name '*.vmdk'
```

Expected: `Metasploitable2-Linux/Metasploitable.vmdk`.

### T2. Create VM 662 and Import the Disk

In the same shell:

```sh
qm create 662 --name target --memory 1024 --cores 1 --ostype l26 \
  --net0 e1000,bridge=vmbr0,tag=66 --vga std
qm disk import 662 /root/msf2/Metasploitable2-Linux/Metasploitable.vmdk local-lvm
qm config 662 | grep -E 'unused|net0'
```

Expected: `unused0: local-lvm:vm-662-disk-0` and
`net0: e1000=...,bridge=vmbr0,tag=66`. The MAC address will be shown; do not
record it. Then attach the disk as IDE and boot from it:

```sh
qm set 662 --ide0 local-lvm:vm-662-disk-0 --boot order=ide0
qm config 662
```

Send a screenshot of `qm config 662` before starting the VM. Check for:
`ide0` present, `net0` with **`tag=66`**, `memory: 1024`.

Settings follow the plan's [Metasploitable 2 VM Settings](demo-vms-plan.md#metasploitable-2-vm-settings):
an IDE disk and an E1000 network adapter, because the 2.6 kernel lacks
VirtIO drivers. The default machine type (i440fx) and the default CPU type
are used for best compatibility with the old 32-bit system.

### T3. First Boot and Static Address (Proxmox Console)

1. Start VM 662 and open its console. Log in with the documented default
   credentials.
2. Set the static address by editing the interface file:
   ```sh
   sudo nano /etc/network/interfaces
   ```
   Replace the `eth0` DHCP stanza with:
   ```
   auto eth0
   iface eth0 inet static
       address 10.10.66.20
       netmask 255.255.255.0
   ```
   No gateway: the target never needs to leave PENTEST.
3. Apply it with `sudo /etc/init.d/networking restart`, then check it with
   `ifconfig eth0`. Expected: `inet addr:10.10.66.20`.

**After setup:**

- From the Kali console: `ping -c 3 10.10.66.20` **succeeds**, because
  traffic within PENTEST passes through the bridge. This is the start of
  scenario S3.
- From WSL (agent): `ping 10.10.66.20` **fails** (F3).
- Delete the downloaded files: `rm -r /root/msf2`.
- Take a snapshot named `target-clean`.

**Rollback:** `qm stop 662 && qm destroy 662 --purge`, and `rm -r /root/msf2`.

---

## Stage W4: MELCHIOR Firewall Logs to Wazuh

Goal: blocked connections, especially from PENTEST, appear in Wazuh
(scenario S5). The firewall's own traffic is allowed out by OPNsense's
automatic rule "let out anything from firewall host itself", so **no
firewall rule change is needed**. This is a change to MELCHIOR's logging
settings and to the Wazuh server configuration, and a fresh MELCHIOR
configuration backup is taken first.

### W4a. Wazuh: Accept Syslog from MELCHIOR Only

Over SSH to `wazuh` (administrator), back up the configuration, then add a
`<remote>` block:

```sh
sudo cp /var/ossec/etc/ossec.conf /var/ossec/etc/ossec.conf.pre-w4
sudo nano /var/ossec/etc/ossec.conf
```

Add this inside `<ossec_config>`, next to the existing `<remote>` block for
agents (keep that one unchanged):

```xml
<remote>
  <connection>syslog</connection>
  <port>514</port>
  <protocol>udp</protocol>
  <allowed-ips>10.10.20.1</allowed-ips>
  <local_ip>10.10.20.20</local_ip>
</remote>
```

Then:

```sh
sudo /var/ossec/bin/wazuh-control restart   # or: sudo systemctl restart wazuh-manager
sudo ss -ulpn | grep ':514'
```

Expected: `wazuh-remoted` listening on `10.10.20.20:514` over UDP.
`allowed-ips` is MELCHIOR's INFRA address, because the firewall sends from
the interface facing the destination.

**Optional, for the fallback view:** set `<logall>yes</logall>` in the
`<global>` section so that raw received events are written to
`/var/ossec/logs/archives/archives.log`. Turn it off again after the
demonstration, because it uses disk space.

### W4b. OPNsense: Remote Logging Target

In OPNsense, go to System → Settings → Logging → **Remote**, add a
destination, and confirm the exact field names in the 26.7 interface:

| Field | Value |
| --- | --- |
| Enabled | ✅ |
| Transport | UDP(4) |
| Applications | Firewall (filter log) only, to keep the volume low |
| Levels | All, or at least informational and above |
| Hostname | `10.10.20.20` |
| Port | `514` |
| RFC 5424 | Off; the BSD format is more widely decoded |
| Description | `W4: firewall log to Wazuh` |

Save and apply.

### W4c. Verify

1. On `wazuh`: `sudo tcpdump -ni enp6s18 udp port 514 -c 5` shows packets
   from `10.10.20.1`. If `tcpdump` is not installed, use the archives log
   from W4a instead.
2. Generate a blocked event: from WSL, `ping -c 2 10.10.66.1` (blocked and
   logged by F3).
3. In Wazuh Threat Hunting, search for events with `location` or
   `predecoder.program_name: filterlog`, or check `archives.log`.

**Decoding:** Wazuh ships decoders for pfSense's `filterlog` format. Whether
they decode OPNsense's `filterlog` lines is an open question in the plan. If
the events arrive but are not decoded, use the plan's fallback: show the
raw events in Wazuh alongside OPNsense's live log. A custom decoder, tested
with `/var/ossec/bin/wazuh-logtest`, is optional follow-up work.

**Rollback:** disable or delete the remote target in OPNsense; on `wazuh`,
restore `ossec.conf.pre-w4` and restart the manager.

---

## Results (to be filled in during execution)

| Stage | Step | Result | Source |
| --- | --- | --- | --- |
| K | ISO version and verified SHA-256 | Kali 2026.3 installer, `db9cbed33edb45727d16911813c2434fcd1419585007884153be22a03b30ec2f`. `SHA256SUMS` signature good from key `827C 8569 F251 8CC6 77FE CA1A ED65 462E C8D5 E4C5`; Proxmox download ended "checksum verified … TASK OK"; `sha256sum` on BALTHASAR matches (2026-12-04) | Fingerprint compared with kali.org by administrator; signature and on-host hash agent-verified; TASK OK administrator-observed |
| K | VM 661 created (Confirm tab reviewed) | Confirm tab matched the runbook, including `net0: virtio,bridge=vmbr0,tag=66` with no firewall flag; ISO detached after installation (2026-12-04) | Administrator screenshot reviewed by agent |
| K | Installation; ping to `10.10.66.1` fails | Kali 2026.3 (Xfce, default tools) installed from the ISO; `eth0` `10.10.66.10/24`; `ping -c 3 10.10.66.1`: 0 of 3 received (2026-12-04) | Administrator-observed (screenshot) |
| T | Zip MD5 matches SourceForge; SHA-256 (self-recorded) | `md5sum -c`: OK; 865,084,584 bytes; SHA-256 `2ae8788e95273eee87bd379a250d86ec52f286fa7fe84773a3a8f6524085a1ff` (2026-12-04; first mirror timed out, downloaded from the `phoenixnap` mirror) | Administrator-observed; SHA-256 pasted by the administrator |
| T | VM 662 `qm config` reviewed | `ide0` 8G on local-lvm, `boot: order=ide0`, `net0` E1000 on vmbr0 with `tag=66`, `memory: 1024`, `cores: 1`, no unused disk (2026-12-04) | Administrator screenshot reviewed by agent |
| T | Static address; ping from Kali succeeds | `eth0` `10.10.66.20/24`, no gateway; from Kali `ping -c 3 10.10.66.20`: 3 of 3 received, about 0.4 ms, TTL 64. From WSL (MGMT) `ping -c 3 10.10.66.20`: 0 of 3 received; OPNsense Live View shows three ICMP entries from the MGMT workstation to `10.10.66.20`, action block, label "F3: Block MGMT to PENTEST", so the drop is attributed to F3 and not to the missing gateway. Live View also shows Kali's DNS queries to `10.10.66.1:53` blocked by "Default deny" on PENTEST (2026-12-04) | Kali and target: administrator-observed (screenshots); WSL ping: agent-verified; firewall log: administrator screenshot reviewed by agent |
| W4 | `remoted` listening on UDP 514 | Pre-change backups: MELCHIOR configuration (encrypted, stored outside the repository) and `ossec.conf.pre-w4`. `ufw` inactive. Syslog `<remote>` block added (UDP 514, allowed `10.10.20.1`); `wazuh-manager` active; `ss -ulpn` shows `wazuh-remoted` on `10.10.20.20:514` (2026-12-05) | Administrator-observed (screenshots) |
| W4 | Packets from `10.10.20.1` received | OPNsense remote destination: UDP(4), application `filter (filterlog)` only, `10.10.20.20:514`, RFC 5424 off, duplicates not suppressed. `tcpdump` on `wazuh`: 5 of 5 packets `10.10.20.1` → `10.10.20.20.514`, `SYSLOG local0.info`, 0 dropped (2026-12-05) | Administrator-observed (screenshots) |
| W4 | Filterlog events decoded (yes/no) | **Yes.** The built-in pfSense decoder and rules match OPNsense `filterlog` lines: rule 87702 (level 10, "Multiple pfSense firewall blocks events from same source") fired on Kali's blocked DNS queries (`10.10.66.10` → `10.10.66.1:53`). Single blocked packets do not raise an alert at the configured `log_alert_level` of 3; two WSL pings to `10.10.66.1` did not reach the 87702 threshold. Scenario S5 must therefore generate repeated blocks from one source. MELCHIOR logs local time (PST); Wazuh alerts use UTC (2026-12-05) | Administrator-observed (screenshots); interpretation by agent |
