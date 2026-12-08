<p align="center">
  <img src="assets/aurora/background.png" alt="Blue360 — Controles y audífonos Bluetooth para Xbox 360" width="840" />
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="assets/brand/blue360_lockup_horizontal.png" alt="Blue360" width="320" /><br /><strong>⬇️ Descargar la última versión (ZIP listo para consola)</strong></a>
</p>

<p align="center">
  <a href="https://github.com/sebastian09781/Blue360/releases/latest"><img src="https://img.shields.io/github/v/release/sebastian09781/Blue360?label=Descargar&style=flat-square&labelColor=30363d&color=4b6a88" alt="Descargar Blue360" /></a>
  <img src="https://img.shields.io/badge/Xbox%20360-RGH%20%C2%B7%20JTAG%20%C2%B7%20ABadAvatar-5d7a45?style=flat-square&labelColor=30363d" alt="Xbox 360 RGH JTAG ABadAvatar" />
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/Licencia-MIT%20%C2%B7%20no%20comercial-57606a?style=flat-square&labelColor=30363d" alt="Licencia" /></a>
</p>

<p align="center">
  <strong>Español</strong> · <a href="README.en.md">English</a>
</p>

# Blue360

**Blue360** es un plugin y una app para **Xbox 360** con homebrew (**RGH**, **JTAG** o **ABadAvatar**) que te permite usar **controles Bluetooth** (Xbox One/Series, PS3, PS4, PS5, Switch Pro), **controles USB** (hasta **4 jugadores**) y **audífonos o parlantes Bluetooth** directamente en la consola, con un simple adaptador Bluetooth USB.

> Blue360 tomó como base **[BT360 de Tupapa2712](https://github.com/Tupapa2712/bt360)** y hoy es un proyecto independiente mantenido por **Juan Sebastian Rodríguez Casas** ([sebastian09781](https://github.com/sebastian09781)). Todos los archivos del plugin conservan internamente el nombre `bt360*` para no romper tu `launch.ini` ni tus dispositivos ya guardados.

> [!WARNING]
> **Blue360 está en beta.** Puede tener fallos y, en casos raros, congelar la consola. El caso conocido: **quitar el adaptador Bluetooth con un control conectado congela la consola** (pasa también en versiones anteriores); apaga los controles antes de sacarlo.
> Se ofrece **"tal cual", sin garantía de ningún tipo** (ver [LICENSE](LICENSE.md)): lo instalas y usas **bajo tu propia responsabilidad**, y los autores no responden por daños, pérdida de datos ni problemas con tu consola o tu cuenta. Blue360 es un proyecto independiente, **sin relación con Microsoft** ni con los fabricantes de los controles.

---

## Qué necesitas

- Una consola **Xbox 360** con **RGH / JTAG** o **ABadAvatar**, con **DashLaunch** y **Aurora** (o XeXMenu).
- Un **adaptador USB Bluetooth** (el más probado es el **CSR8510 A10** Bluetooth 4.0).
- Un control o unos audífonos/parlantes Bluetooth (o controles USB por cable).

---

## Instalación fácil (recomendada)

1. **Descarga** el archivo `Blue360_vX.Y.zip` más reciente desde **[Releases](https://github.com/sebastian09781/Blue360/releases/latest)** y descomprímelo en tu PC.
2. **Copia la carpeta `Apps\Blue360\`** a **`Hdd1:\Apps\Blue360\`** en tu consola (por USB o FTP).
3. **Abre Blue360** desde **Aurora** o **XeXMenu**. Te dirá *"Blue360 todavía no está instalado"*: pulsa **A — Instalar**.
   La app copia el plugin al disco duro, lo agrega a `launch.ini` y desactiva UsbdSecPatch / hiddriver360 si los tenías. Tu `launch.ini` anterior queda guardado como `launch.ini.bak`.
4. **Reinicia la consola**, conecta tu adaptador Bluetooth USB y listo.

## Instalación manual (opcional)

1. **Copia `bt360.xex`** a la raíz del disco duro interno de tu consola: **`Hdd1:\bt360.xex`**.
2. **Abre `Hdd1:\launch.ini`** (desde Aurora, DashLaunch o FTP) y agrega el plugin en una ranura libre dentro de `[Plugins]`:
   ```ini
   [Plugins]
   plugin1 = Hdd:\bt360.xex
   ```
   > **Importante:** no cargues **UsbdSecPatch** ni **hiddriver360** junto con Blue360. Ya vienen incluidos dentro del plugin, y tenerlos dos veces puede congelar la consola al conectar controles USB. Quítalos de `launch.ini`.
3. **Copia la carpeta `Apps\Blue360\`** (que contiene `default.xex`) dentro de **`Hdd1:\Apps\Blue360\`**.
4. **Reinicia la consola**, conecta tu adaptador Bluetooth USB y abre **Blue360** desde **Aurora** o **XeXMenu**.

---

## Cómo conectar tus dispositivos

### Controles Bluetooth
1. En **Blue360**, entra en **Dispositivos Bluetooth** y presiona **`X` (Buscar)**.
2. Pon tu control en **modo emparejamiento** (el LED parpadea rápido) mientras dura la búsqueda.
3. Cuando aparezca en la lista, selecciónalo con **`A` (Conectar)**.
   - **Caso especial — Control original de PS3 (DualShock 3):** conéctalo primero por **cable USB** a la Xbox 360 durante 2 o 3 segundos para vincular su dirección, desconecta el cable y presiona el botón **PS**.

### Audífonos o parlantes Bluetooth
1. Pon tus audífonos en modo emparejamiento.
2. En **Blue360 → Dispositivos Bluetooth**, presiona **`X` (Buscar)**, selecciónalos y pulsa **`A` (Conectar)**.
3. Una vez vinculados, el sonido de tus juegos y menús saldrá directo por Bluetooth (y puedes elegir en **Opciones → Audífonos al encender** cuáles conectar primero al iniciar).

---

## Uso diario

- **Subir o bajar el volumen en cualquier juego:** abre la **Guía Xbox** (botón central) y mueve la **palanca derecha arriba o abajo** (oirás un tono corto por cada paso).
- **Silenciar / quitar silencio (Mute):** abre la **Guía Xbox** y **presiona la palanca derecha (R3)**.
- **Apagar un control Bluetooth:** mantén presionado el botón **Guía / PS durante 2.5 segundos**.
- **Probar botones y asignar mapeos:** entra en **Probador de control** (dibujo interactivo en vivo) o **Asignación de botones** para reconfigurar botones paso a paso.
- **Idioma y sonidos del menú:** en **Opciones → Idioma** puedes cambiar entre **Español**, **English** y **Português** (se guarda en `Hdd1:\bt360_theme.cfg`).

---

## Capturas de pantalla

| Menú principal | Dispositivos Bluetooth |
| :---: | :---: |
| ![Menú principal](docs/screenshots/01_menu.png) | ![Dispositivos Bluetooth](docs/screenshots/02_dispositivos.png) |

| Audio inalámbrico | Probador de control |
| :---: | :---: |
| ![Audio inalámbrico](docs/screenshots/03_audio.png) | ![Probador de control](docs/screenshots/04_probador.png) |

<p align="center">
  <img src="docs/screenshots/05_opciones.png" alt="Opciones y créditos de Blue360" width="680" />
</p>

---

## Carátula y arte para Aurora

Incluye arte personalizado estilo Xbox 360 listo para el lanzador **Aurora** en [`assets/aurora/`](assets/aurora/):

| Carátula completa (`1600×1067`) | Fondo de menú (`1280×720`) |
| :---: | :---: |
| ![Carátula Blue360](assets/aurora/cover_full_en.png) | ![Fondo Blue360](assets/aurora/background.png) |

<p align="center">
  <img src="assets/aurora/banner.png" alt="Banner Blue360" width="420" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/aurora/icon.png" alt="Ícono Blue360" width="105" />
</p>

---

## Problemas comunes (FAQ)

- **El control o los audífonos no aparecen al buscar:**
  Asegúrate de que no estén ya conectados al teléfono u otro aparato y vuelve a ponerlos en modo emparejamiento justo antes de pulsar **`X` (Buscar)**. Arriba a la derecha debe decir **"Bluetooth listo"**; si dice **"Sin adaptador Bluetooth"**, prueba otro puerto USB.
- **Los audífonos no se reconectan solos:**
  Revisa en **Opciones → Reconectar audífonos solos** que esté en **Sí**, y en **Audífonos al encender** elige tus audífonos principales o déjalo en **Automático**.
- **El adaptador USB se desconecta o falla bajo carga:**
  Algunos clones económicos del chip **CSR8510 A10** se cuelgan si se satura el bus USB. Apaga los controles, desconecta y reconecta el adaptador, o prueba uno original CSR8510 A10. **No lo saques con un control conectado:** la consola se congela.
- **¿Cómo enviar el archivo de registro (`log`) para reportar un fallo?**
  Copia **`Hdd1:\bt360.log`** por FTP y adjúntalo en [Issues](https://github.com/sebastian09781/Blue360/issues).  
  **Importante:** el log no se escribe en disco mientras está sonando audio Bluetooth; apaga o desconecta primero los audífonos antes de descargarlo.

---

## Hardware probado

- **Consola:** Xbox 360 Slim RGH (`2.0.17559.0` con DashLaunch y Aurora).
- **Adaptador USB Bluetooth:** CSR8510 A10 (Bluetooth 4.0).
- **Controles:** Xbox Wireless Controller (Bluetooth LE), PS3 DualShock 3 original (Bluetooth y USB), GameSir (USB y dongle 2.4 GHz). *(DualShock 4, DualSense y Switch Pro están soportados en código; tus reportes en Issues son bienvenidos).*
- **Audio:** Samsung Galaxy Buds Live y audífonos/parlantes Bluetooth genéricos.

---

## Compilar desde el código fuente

Requiere **Microsoft Xbox 360 SDK (XEDK)** en Windows (y Python 3 con `pillow`, `numpy`, `segno` y `pymupdf` solo si regeneras assets de interfaz):

```bat
build.bat                      :: Compila el plugin  -> build\bt360.xex
manager\build_manager.bat      :: Compila el Manager -> build\bt360_manager.xex
```

---

## Créditos y licencias

- **Juan Sebastian Rodríguez Casas ([sebastian09781](https://github.com/sebastian09781))** — creador y mantenedor de **Blue360**.
- **[Tupapa2712 — BT360](https://github.com/Tupapa2712/bt360)** — proyecto que Blue360 tomó como base.
- **[BlueKitchen BTstack](https://github.com/bluekitchen/btstack)** — pila Bluetooth (`third_party/btstack/LICENSE`). Gratuita **únicamente para uso personal y no comercial**.
- **Bluedroid SBC** — códec de audio Bluetooth A2DP.
- **[lieff — minimp3](https://github.com/lieff/minimp3)** — decodificador MP3 del reproductor de música (dominio público, CC0).
- **BlueRetro** — referencia de parámetros de enlace CSR8510.
- **[InvoxiPlayGames — UsbdSecPatch](https://github.com/InvoxiPlayGames/UsbdSecPatch)** — investigación USB en Xbox 360.
- **[EinTim23 — hiddriver360](https://github.com/EinTim23/hiddriver360)** y **JoaoCarlosPereira/xbox360-bluetooth** — investigación de drivers HID/XInput.
- **Trinculo54/XB360_DASH** — referencia de diseño de menú de Configuración.
- **[Selawik](https://github.com/microsoft/Selawik)** (SIL OFL 1.1), **Material Design Icons** y **Simple Icons** — tipografía e íconos.
- **Dibujo del control de Xbox 360:** **Grumbel** ([Open Clip Art](https://openclipart.org/), dominio público **CC0**, `tools/icons/xbox360_gamepad_cc0.svg`).

Consulta **[LICENSE.md](LICENSE.md)** para el detalle completo de licencias (el código propio de Blue360 se publica bajo licencia **MIT**; el código tomado de BT360 de Tupapa2712 conserva sus términos originales y BTstack requiere licencia comercial si se usa con fines comerciales).

*Xbox y Xbox 360 son marcas registradas de Microsoft Corporation. Este proyecto no está afiliado ni respaldado por Microsoft.*
