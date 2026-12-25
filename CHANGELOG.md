# Changelog

## 1.1.0 (December 2026)

- New **Copy to a shared folder** button on the System Image page, so getting an image off the server no longer needs a terminal. The copy is checked, and only the user you choose can open it.
- New command: `raspi5-omv-image copy IMAGE FOLDER USER`.
- New two-page quick guide, written for beginners. The long guide is now the detailed reference.
- The plugin can be installed with one command, which also checks the download. It ends with `INSTALLED` when it worked.
- The whole process, from install to starting a restored disk, has been tested with this version on a real Raspberry Pi 5.

## 1.0.1 (December 2026)

- `raspi5-omv-health` reads the wear of SSDs that only report the life they have left, and says "life used unknown" when a disk reports no wear at all.
- Guide: steps for Raspberry Pi Imager 2, copying an image to a Windows computer, monitoring a new disk after a restore, and what to do if the restored Pi doesn't start.
- A full recovery onto a new SSD has now been tested on a real Raspberry Pi 5, with the version these tools are based on.
- The PDF guide has a copy button for every command.
- The plugin can be built on Windows and Mac as well as Linux.

## 1.0.0 (December 2026)

First public release.

- `raspi5-omv-image`: create, check, list and restore whole-disk system images, or turn a copy into a new server.
- `raspi5-omv-health`: on-demand disk and service check.
- openmediavault 8 plugin with a **System > System Image** page.
- Step-by-step user guide in HTML and PDF.
