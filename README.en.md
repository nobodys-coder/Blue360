<p align="center">
  <img src="assets/aurora/background.png" alt="Blue360 — Bluetooth controllers & headphones for Xbox 360" width="840" />
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="assets/brand/blue360_lockup_horizontal.png" alt="Blue360" width="320" /><br /><strong>⬇️ Download the latest version (console-ready ZIP)</strong></a>
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="https://img.shields.io/github/v/release/sebastian09781/Blue360?label=Download&style=flat-square&labelColor=30363d&color=4b6a88" alt="Download Blue360" /></a>
  <img src="https://img.shields.io/badge/Xbox%20360-RGH%20%C2%B7%20JTAG%20%C2%B7%20ABadAvatar-5d7a45?style=flat-square&labelColor=30363d" alt="Xbox 360 RGH JTAG ABadAvatar" />
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/License-MIT%20%C2%B7%20non--commercial-57606a?style=flat-square&labelColor=30363d" alt="License" /></a>
</p>

<p align="center">
  <a href="README.md">Español</a> · <strong>English</strong>
</p>

# Blue360

**Blue360** is a free, open-source plugin and companion app for homebrew **Xbox 360** consoles (**RGH**, **JTAG**, and **ABadAvatar**). Plug in a USB Bluetooth adapter to use **Bluetooth controllers** (up to 4 players), **wired USB controllers**, and **Bluetooth headphones or speakers** in any game and dashboard.

> Blue360 was built on **[BT360 by Tupapa2712](https://github.com/Tupapa2712/bt360)** as its base and is now an independent project (see **[Team](#team)**). Filenames (`bt360.xex`, `bt360_theme.cfg`, etc.) keep their original names so existing `launch.ini` configs and pairings continue working.

> [!WARNING]
> **Blue360 is in beta.** It may have bugs and, in rare cases, freeze the console. Known case: **unplugging the Bluetooth adapter while a controller is connected freezes the console** (older versions do it too); turn your controllers off before unplugging it.
> It is provided **"as is", without warranty of any kind** (see [LICENSE](LICENSE.md)): you install and use it **at your own risk**, and the authors are not liable for any damage, data loss, or problems with your console or account. Blue360 is an independent project, **not affiliated with Microsoft** or any controller maker.

## Quick Install

1. Download the latest `Blue360_vX.Y.zip` from **[Releases](https://github.com/sebastian09781/Blue360/releases/latest)**.
2. Copy `bt360.xex` to `Hdd1:\bt360.xex` and add it to `Hdd1:\launch.ini`:
   ```ini
   [Plugins]
   plugin1 = Hdd:\bt360.xex
   ```
3. Copy `Apps\Blue360\default.xex` to `Hdd1:\Apps\Blue360\default.xex`.
4. Reboot your console, plug in a USB Bluetooth adapter (e.g. **CSR8510 A10**), and launch **Blue360**.

## Daily Controls

- **Volume in any game:** press the **Xbox Guide** button and move the **right stick up/down**.
- **Mute / Unmute:** open the **Xbox Guide** and **press the right stick (R3)**.
- **Power off Bluetooth pad:** hold the **Guide / PS button for 2.5 seconds**.
- **PS3 DualShock 3 pairing:** plug in via USB cable for 2–3 seconds first, unplug, then press **PS**.
- **Logs (`Hdd1:\bt360.log`):** turn off Bluetooth headphones before copying the log over FTP.

## Team

- **Juan Sebastian Rodríguez Casas ([sebastian09781](https://github.com/sebastian09781))** — creator and maintainer of **Blue360**.
- **[Tupapa2712](https://github.com/Tupapa2712)** — author of **[BT360](https://github.com/Tupapa2712/bt360)**, the base Blue360 was built on.

## Licensing & Credits

See **[LICENSE.md](LICENSE.md)** and **[README.md](README.md#cr%C3%A9ditos-y-licencias)**: Blue360's own code is licensed under **MIT**; **BlueKitchen BTstack** (`third_party/btstack/LICENSE`) is free **for non-commercial use only**; the code taken from `Tupapa2712/bt360` has no license file and stays under its author's terms.
