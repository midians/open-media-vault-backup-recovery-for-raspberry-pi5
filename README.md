# Open Media Vault Backup & Recovery for Raspberry Pi5

Back up the whole system disk of an [openmediavault](https://www.openmediavault.org) server on a **Raspberry Pi 5** while it keeps running, and restore it to a new disk when the old one fails.

![The System Image page in openmediavault](docs/images/plugin-page.jpg)

*Names, addresses, disk details and IDs in all screenshots have been replaced with generic ones.*

- **Tested for real.** Version 1.1.0 was installed from this page on a real Raspberry Pi 5, made a backup, and the Pi then started from that backup on a different SSD. [See exactly what was tested](#what-has-been-tested).
- **One bootable file.** The operating system, OMV settings, users, plugins and Plex libraries are saved in one compressed image. Plex is optional and keeps running.
- **No Linux skills needed.** After one pasted command to install it, backing up is done with buttons.
- **Restore from any computer.** Write the image with Raspberry Pi Imager on Windows, Mac or Linux, then boot. It fits smaller disks and grows to fill larger ones.
- **Checked images.** Every image is inspected when it is made, and can be checked again at any time.
- **Build a second server.** One small text file gives the copy its own name, SSH keys and network identity.
- **Disk health checks.** One command or click gives a plain result: *ALL GOOD*, *OK, with warnings* or *PROBLEM FOUND*.

## Start here: the quick guide

**[Open the quick guide (PDF)](docs/quick-guide.pdf)**. Two pages, in plain language: side 1 is backing up, side 2 is recovering. Print it and keep it with your server.

New to all this? That's who it's written for. If a step doesn't make sense, open an Issue and say so. That's a problem with the guide, not with you.

| Document | Best for |
|---|---|
| Quick guide: [PDF](docs/quick-guide.pdf), [HTML](docs/quick-guide.html) | Everyone. Everything most people need. |
| Detailed reference: [PDF](docs/user-guide.pdf), [HTML](docs/user-guide.html) | Screenshots, troubleshooting, building a second server, and disk health checks. |

GitHub shows the code of HTML files, so download them and open them in your browser.

## Will it work for me?

You need a **Raspberry Pi 5** running **openmediavault 8**, and a separate data disk in OMV with free space of about 2.5 times what your system disk uses. It does not work on PCs, other boards or older Raspberry Pi models.

<details><summary>Exact requirements</summary>

- Raspberry Pi 5. A Raspberry Pi 500 or Compute Module 5 is accepted, but untested.
- openmediavault 8 on Raspberry Pi OS Lite 64-bit (Debian 13).
- The standard Raspberry Pi OS disk layout: MBR partition table, boot partition at `/boot/firmware`, `ext4` system partition.
- A separate data disk mounted in OMV, with free space of about 2.5 times the space used on the system disk.
- Packages, which the installer adds if they are missing: `rsync`, `zstd`, `dosfstools`, `e2fsprogs`, `fdisk`, `util-linux`, `python3`, `smartmontools`.

</details>

## In short

1. **Install it.** Paste this into a terminal on the server:

   ```bash
   U=https://github.com/midians/open-media-vault-backup-recovery-for-raspberry-pi5/raw/main/dist; P=openmediavault-raspi5-whole-disk-backup-and-recovery-tool_1.1.0_all.deb; cd "$(mktemp -d)" && chmod 755 . && wget -nv "$U/$P" "$U/SHA256SUMS" && sha256sum -c SHA256SUMS && sudo apt install -y "./$P" && echo INSTALLED
   ```

   It worked if the last line says `INSTALLED`.

2. **Back up.** Reload OMV with Ctrl+F5 and open **System > System Image**. Click **Create image** (the camera).
3. **Keep a copy elsewhere.** Click the image, then **Copy to a shared folder**. From your computer, copy both files to a USB drive.
4. **If the system disk fails,** write the image to a spare disk with Raspberry Pi Imager, swap the disks, and start the Pi. Never start it with both disks connected.

> **Warning:** an image contains your server's passwords and keys. Never upload it to a public place.

## Commands

Everything also works from a terminal:

| Command | What it does |
|---|---|
| `sudo raspi5-omv-image create` | Makes an image on the data disk with the most free space, and keeps the newest 3 |
| `sudo raspi5-omv-image list` | Lists saved images |
| `sudo raspi5-omv-image verify IMAGE` | Checks an image without writing any disk |
| `sudo raspi5-omv-image copy IMAGE FOLDER USER` | Copies an image to a shared folder, readable only by that user |
| `sudo raspi5-omv-image restore IMAGE /dev/sdX` | **Erases** a spare disk and writes the image to it, after you type its serial number |
| `sudo raspi5-omv-health` | Shows the status of every disk and key service |
| `sudo raspi5-omv-health short` | Runs a quick self-test on every disk first |
| `sudo raspi5-omv-health long` | Runs a full test of every disk first |

## What has been tested

The tools were developed on a Raspberry Pi 5 with Debian 13, openmediavault 8.9.4 and Plex. Version 1.1.0 is a generalized copy of what ran there, plus the copy button. Its full recovery test used openmediavault 8.9.5.

| Test | Original version, on the Pi 5 | Public version 1.1.0 |
|---|---|---|
| Install with the one-line command from this page | Not in that version | Passed, on the Pi 5 |
| Make and check an image while the server runs | Passed | Passed, on the Pi 5 |
| Plugin page: list, create, check | Passed | Passed, on the Pi 5 |
| Disk health check | Passed | Passed, on the Pi 5, from the page and the terminal |
| Copy an image to a shared folder, then open it from Windows | Not in that version | Passed, on the Pi 5: a 16 GB copy, read back over the network, was identical |
| Refusing disks in use, partitions, or a wrong serial | Passed | Passed, in simulation |
| Restore to a larger disk, compared byte for byte | Passed | Same code |
| Raspberry Pi Imager writes and verifies an image | Passed | Passed: written and verified on a USB SSD from Windows |
| New-server mode | Passed, in simulation | Passed, in simulation |
| **Booting a restored disk in a real Pi 5** | **Passed**, on a new SSD of a different make | **Passed**: software, services, shares and network ports matched, and OMV login and Plex playback worked |

All of this was done on one server, so yours may differ. Try a restore once with a spare disk before you rely on it. Reports of what worked, or didn't, are welcome in Issues. Please remove serial numbers, addresses and names first.

## What's in this repository

| Path | Contents |
|---|---|
| [`dist/`](dist) | The ready-to-install plugin and its checksum |
| [`docs/`](docs) | Quick guide and detailed reference (HTML and PDF), with pictures and source |
| [`tools/`](tools) | The two command-line tools, which also work without the plugin |
| [`plugin/`](plugin) | The plugin's source and build script |

To rebuild the plugin, run `python3 plugin/build-plugin.py`. To rebuild the detailed reference, run `python3 docs/src/build-guide.py`. For the quick guide, edit its HTML and run `python3 docs/src/build_pdf.py docs/quick-guide.html`. The PDFs also need a Chrome-type browser and PdfCraft.

## License and disclaimer

Released under the [MIT License](LICENSE). Everything here is provided **"as is", without warranty of any kind**, and you use it at your own risk. Read the [disclaimer](DISCLAIMER.md) before you start.

This is an independent community project, not made or endorsed by the openmediavault project, Raspberry Pi Ltd, Plex or Tailscale.
