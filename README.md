# Open Media Vault Backup & Recovery for Raspberry Pi5

Back up the whole system disk of an [openmediavault](https://www.openmediavault.org) server on a **Raspberry Pi 5** while it keeps running, and restore it to a new disk when the old one fails.

![The System Image page in openmediavault](docs/images/plugin-page.jpg)

*Names, addresses, disk details and IDs in all screenshots have been replaced with generic ones.*

- **One bootable file.** The operating system, OMV settings, users, plugins and Plex libraries are saved in one compressed image. Plex is optional and keeps running.
- **Restore from any computer.** Write the image with Raspberry Pi Imager on Windows, Mac or Linux, then boot. It fits smaller disks and grows to fill larger ones.
- **Checked images.** Every image is inspected when it is made, and can be checked again at any time.
- **Build a second server.** One small text file gives the copy its own name, SSH keys and network identity.
- **Disk health checks.** One command or click gives a plain result: *ALL GOOD*, *OK, with warnings* or *PROBLEM FOUND*.

## User guide

The full step-by-step guide covers installing, backing up, restoring and troubleshooting, with numbered screenshots and examples of normal and problem output.

| Version | Best for |
|---|---|
| [PDF](docs/user-guide.pdf) | Reading on GitHub, or printing. In most PDF viewers, a copy icon opens each command ready to copy. |
| [HTML](docs/user-guide.html) | Copying commands with one click. GitHub shows the file's code, so use the download button there, then open the file in your browser. |

## Requirements

> **This is for the Raspberry Pi version of openmediavault only.** It does not make images of PCs, other boards or older Raspberry Pi models.

- Raspberry Pi 5. A Raspberry Pi 500 or Compute Module 5 is accepted, but untested.
- openmediavault 8 on Raspberry Pi OS Lite 64-bit (Debian 13).
- The standard Raspberry Pi OS disk layout: MBR partition table, boot partition at `/boot/firmware`, `ext4` system partition.
- A separate data disk mounted in OMV, with free space of about 2.5 times the space used on the system disk.
- Packages, which the installer adds if they are missing: `rsync`, `zstd`, `dosfstools`, `e2fsprogs`, `fdisk`, `util-linux`, `python3`, `smartmontools`.

## Quick start

**1. Install the plugin.** Run these on the server:

```bash
cd /tmp && wget https://github.com/midians/open-media-vault-backup-recovery-for-raspberry-pi5/raw/main/dist/openmediavault-raspi5-whole-disk-backup-and-recovery-tool_1.0.1_all.deb
```

```bash
sudo apt install /tmp/openmediavault-raspi5-whole-disk-backup-and-recovery-tool_1.0.1_all.deb
```

**2. Make an image.** Reload OMV with Ctrl+F5, log in, and open **System > System Image > Create image**. Or use a terminal:

```bash
sudo raspi5-omv-image create
```

**3. Copy the image and its `.info` file to another computer.** The [guide](docs/user-guide.pdf) shows how, in section 7.

**4. If the system disk ever fails,** write the image to a spare disk with Raspberry Pi Imager. Choose **Use custom**, and skip any customisation settings. Swap the disk in and boot. Never boot with the old and new disks both connected. Afterwards, switch on monitoring for the new disk (guide, section 8).

> **Warning:** an image contains your server's passwords and keys. Never upload it to a public place.

## Commands

| Command | What it does |
|---|---|
| `sudo raspi5-omv-image create` | Makes an image on the data disk with the most free space, and keeps the newest 3 |
| `sudo raspi5-omv-image list` | Lists saved images |
| `sudo raspi5-omv-image verify IMAGE` | Checks an image without writing any disk |
| `sudo raspi5-omv-image restore IMAGE /dev/sdX` | **Erases** a spare disk and writes the image to it, after you type its serial number |
| `sudo raspi5-omv-health` | Shows the status of every disk and key service |
| `sudo raspi5-omv-health short` | Runs a quick self-test on every disk first |
| `sudo raspi5-omv-health long` | Runs a full test of every disk first |

## What has been tested

The tools were developed on a Raspberry Pi 5 with Debian 13, openmediavault 8.9.4 and Plex. Version 1.0.1 is a generalized copy of what ran there.

| Test | Original version, on the Pi 5 | Public version 1.0.1 |
|---|---|---|
| Make and check an image while the server runs | Passed | **Not yet repeated on a Pi** |
| Plugin page: list, create, check, health check | Passed | **Not yet repeated on a Pi**; package builds, code checked |
| Refusing disks in use, partitions, or a wrong serial | Passed | Passed, in simulation |
| Restore to a larger disk, compared byte for byte | Passed | Same code |
| Raspberry Pi Imager writes and verifies an image | Passed | Same file format |
| New-server mode | Passed, in simulation | Passed, in simulation |
| **Booting a restored disk in a real Pi 5** | **Passed**, on a new SSD of a different make | **Not yet repeated on a Pi** |

Try a restore once with a spare disk before you rely on it. Reports of what worked, or didn't, are welcome in Issues. Please remove serial numbers, addresses and names first.

## What's in this repository

| Path | Contents |
|---|---|
| [`dist/`](dist) | The ready-to-install plugin and its checksum |
| [`docs/`](docs) | User guide (HTML and PDF), its pictures and its source |
| [`tools/`](tools) | The two command-line tools, which also work without the plugin |
| [`plugin/`](plugin) | The plugin's source and build script |

To rebuild the plugin, run `python3 plugin/build-plugin.py`. To rebuild the guide, run `python3 docs/src/build-guide.py`; the PDF also needs a Chrome-type browser and PdfCraft.

## License and disclaimer

Released under the [MIT License](LICENSE). Everything here is provided **"as is", without warranty of any kind**, and you use it at your own risk. Read the [disclaimer](DISCLAIMER.md) before you start.

This is an independent community project, not made or endorsed by the openmediavault project, Raspberry Pi Ltd, Plex or Tailscale.
