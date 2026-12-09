<p align="center">
  <img src="assets/aurora/background.png" alt="Blue360 — Bluetooth controllers, headphones & MP3 music for Xbox 360" width="840" />
</p>

<p align="center">
  <img src="assets/brand/blue360_lockup_horizontal.png" alt="Blue360" width="320" />
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="https://img.shields.io/badge/DOWNLOAD_LATEST_RELEASE-CONSOLE--READY_ZIP-107c10?style=for-the-badge&logo=xbox&logoColor=white" alt="Download latest Blue360 release" /></a>
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="https://img.shields.io/github/v/release/sebastian09781/Blue360?label=Version&style=flat-square&labelColor=30363d&color=4b6a88" alt="Latest release" /></a>
  <a href="https://github.com/sebastian09781/Blue360/releases"><img src="https://img.shields.io/github/downloads/sebastian09781/Blue360/total?label=Total%20Downloads&style=flat-square&labelColor=30363d&color=107c10" alt="Total downloads" /></a>
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="https://img.shields.io/github/downloads/sebastian09781/Blue360/latest/total?label=Latest%20Downloads&style=flat-square&labelColor=30363d&color=2b7a78" alt="Latest release downloads" /></a>
  <a href="https://github.com/sebastian09781/Blue360/stargazers"><img src="https://img.shields.io/github/stars/sebastian09781/Blue360?label=Stars&style=flat-square&labelColor=30363d&color=d99a00" alt="GitHub stars" /></a>
  <img src="https://img.shields.io/badge/Xbox%20360-RGH%20%C2%B7%20JTAG%20%C2%B7%20ABadAvatar-5d7a45?style=flat-square&labelColor=30363d" alt="Xbox 360 RGH JTAG ABadAvatar" />
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/License-MIT%20%C2%B7%20non--commercial-57606a?style=flat-square&labelColor=30363d" alt="License" /></a>
</p>

<p align="center">
  <a href="README.md">Español</a> · <strong>English</strong>
</p>

# Blue360 — Bluetooth Controllers, Headphones & Background Music for Xbox 360

Use **modern wireless controllers** (Xbox One/Series, PS3, PS4, PS5, Switch Pro, or wired USB up to **4 players**), listen to game audio on **Bluetooth headphones or speakers**, and play **your own MP3 music in the background** — all controlled right from the **Xbox Guide**.

Just plug in an affordable USB Bluetooth adapter (like **CSR8510 A10**) and **Blue360 installs the plugin for you automatically**.

> [!WARNING]
> **Blue360 is in beta.** Known issue: **do not unplug the USB Bluetooth adapter while a controller is connected** (turn off your controller first). Provided *"as is"* without warranty ([LICENSE](LICENSE.md)), not affiliated with Microsoft.

## 3-Step Auto-Install (No `launch.ini` Editing Needed)

1. **Download & copy:** grab `Blue360_vX.Y.zip` from **[Releases](https://github.com/sebastian09781/Blue360/releases/latest)** and copy `Apps\Blue360\` to **`Hdd1:\Apps\Blue360\`** on your console.
2. **Open Blue360 & press `A — Install`:** the app copies the plugin to `Hdd1:\bt360.xex`, updates `launch.ini` automatically (keeping `launch.ini.bak`), and disables conflicting patches.
3. **Reboot & follow the Welcome Guide:** the built-in 3-step wizard checks your USB Bluetooth adapter and lets you pick your MP3 folder visually.

## Screenshots

| Xbox Guide · Multimedia Blue360 | MP3 Music Player |
| :---: | :---: |
| ![Xbox Guide Multimedia Blue360](docs/screenshots/06_guia_multimedia.png) | ![MP3 Music Player](docs/screenshots/08_musica.png) |

<details>
<summary><strong>📸 View more screenshots (Guide Volume, Folder Browser, Welcome Guide & Manager)</strong></summary>

| Guide Volume | Folder Browser | Welcome Guide |
| :---: | :---: | :---: |
| ![Guide Volume](docs/screenshots/07_guia_volumen.png) | ![Folder Browser](docs/screenshots/09_explorador_carpetas.png) | ![Welcome Guide](docs/screenshots/10_bienvenida.png) |

| Main Menu | Bluetooth Devices | Wireless Audio |
| :---: | :---: | :---: |
| ![Main Menu](docs/screenshots/01_menu.png) | ![Devices](docs/screenshots/02_dispositivos.png) | ![Audio](docs/screenshots/03_audio.png) |

</details>

## Daily Controls

- **Xbox Guide → Multimedia Blue360 (dashboard 17559):** 1-click connect/disconnect for your top 2 Bluetooth devices, **Pair device** without leaving your game, **Open Blue360**, and full MP3 bar controls + independent Music / Game volume.
- **Guide shortcuts:** **Right stick ↑/↓** = headset volume (**LT + stick** = game audio, **RT + stick** = music); short **R3** click = pause/resume music; hold **R3 (0.7 s)** = mute/unmute.
- **Power off Bluetooth pad:** hold **Guide / PS for 2.5 s**.
- **PS3 DualShock 3:** connect via USB for 2–3 seconds once, unplug, then press **PS**.

## Licensing & Credits

See **[LICENSE.md](LICENSE.md)** and **[README.md](README.md#cr%C3%A9ditos-y-licencias)**: Blue360's own code is **MIT**; **BlueKitchen BTstack** (`third_party/btstack/LICENSE`) is free **for non-commercial use only**; **minimp3** is **CC0**.
