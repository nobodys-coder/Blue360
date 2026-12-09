# Reproductor de música en Blue360: investigación y prototipo

Rama `proto/music-player` (worktree `06_Proyectos/bt360-music-proto`, desde v3.3.1). Fecha: 2026-12-07.
**Estado:** compila (plugin y Manager, `/W4 /WX`). **No se ha probado en la consola.**

## 1. Recomendación

Usar el **reproductor de música de la propia consola (XMP)** en lugar de escribir uno.

- El plugin escanea la carpeta (MP3/WMA, con subcarpetas) y entrega las canciones a `XMPCreateTitlePlaylist`. El XDK trae esa API en `xmp.lib`/`xmp.h`, y acepta `XMP_SONGFORMAT_MP3` y `XMP_SONGFORMAT_WMA`.
- La consola decodifica y mezcla la música en su salida. Blue360 ya captura esa mezcla final (MEC, `bt360_audio.c`) y la envía a los audífonos, así que no hace falta otra ruta de audio.
- Con `XMP_CREATETITLEPLAYLISTFLAG_PERMANENT` la lista "Blue360" aparece en la Guía. `xmp.h` lo dice así: "show up in the HUD and be accessible to the user". Así se aprovechan los controles nativos de la Guía (pausa, saltar, aleatorio, volumen de la música), si la consola los ofrece para esta lista.
- Blue360 añade atajos con la Guía abierta, del mismo tipo que los de volumen que ya existen. No inyecta nada en la interfaz de la Guía.

Freestyle Dash 2 hizo exactamente esto desde una aplicación (escanear `game:\Music\` y llamar a `XMPCreateTitlePlaylist` con MP3). Eso confirma la ruta. Su código es GPL y **no** se copió.

## 2. Proyectos existentes y licencias

| Proyecto | Qué hace | Licencia | ¿Reutilizable en Blue360 (MIT)? |
|---|---|---|---|
| Freestyle Dash 2 ([repo](https://github.com/XboxUnity/freestyledash), `Freestyle/Scenes/Media/Music/ScnMusic.cpp`) | Escanea una carpeta y reproduce MP3 con XMP (title playlist) | GPL-3.0 ([LICENSE.md](https://github.com/XboxUnity/freestyledash/blob/master/LICENSE.md)) | No. Solo sirve como referencia del patrón de la API. |
| TimeoutTim/usb-audio-x360 ([repo](https://github.com/TimeoutTim/usb-audio-x360)) | Plugin de audio USB. Añade una fila en Guía → Media (hooks XUI). No reproduce archivos. | GPL-3.0 | No. Copiar código obligaría a pasar Blue360 a GPL. |
| Tupapa2712/bt360 (`src/bt360_guide_ui.c`) | Menú de audio en la Guía: desvía `XuiSceneCreate` (xam 855) y `XuiSendMessage` (863), reetiqueta el botón `btnMCX` (Media Center) y abre `XamShowMessageBoxUI` (714) como menú | **Sin licencia** (todos los derechos reservados) | No. Solo se estudió la técnica; no se usó ninguna línea. |
| sergiolimasks/xbox360-guia-item-com-reserva ([README](https://github.com/sergiolimasks/xbox360-guia-item-com-reserva/blob/main/README.md)) | Guía para añadir un ítem a la Guía, con tabla de ordinales y un archivo de bandera contra bucles de crash | Sin archivo de licencia ("pode usar e adaptar") | Mejor no copiar; útil como referencia técnica |
| Xenia ([xmp_app.cc](https://github.com/xenia-canary/xenia-canary/blob/canary_experimental/src/xenia/kernel/xam/apps/xmp_app.cc)) | Emulación del servicio XMP (no reproduce audio) | BSD-3-Clause | Sí, con aviso. No hace falta: solo se usó como referencia (IDs de mensaje, estructuras). |
| XBMC-360 ([repo](https://github.com/brentdc-nz/XBMC-360)) | Reproductor completo (libmad/FLAC, XAudio2) | GPL (XBMC4Xbox, libmad) | No |
| XMPlayer (Ced2911) | MPlayer sobre LibXenon (no corre junto al kernel de Microsoft) | GPL-2.0 | No |
| Aurora, XeXMenu | Sin código fuente publicado | — | No |
| Plugin de DashLaunch que reproduzca música | No se encontró ninguno | — | — |

Decodificadores, por si algún día hace falta decodificar en el plugin (sección 6, plan C):
- minimp3: CC0
- dr_mp3 / dr_flac: Unlicense o MIT-0
- stb_vorbis: MIT o dominio público
- libhelix: RPSL, copyleft. **Evitar.**

**Créditos:** el prototipo no contiene código de terceros (solo la API del XDK, que Blue360 ya usa), así que no hace falta añadir créditos.

## 3. Cómo se engancha la Guía

**Blue360 hoy** (`src/bt360_xinput.c`) no toca la interfaz de la Guía:
- `XamIsUIActive` (xam 748) dice si la Guía está abierta.
- El hook de `XInputdReadState` lee el stick derecho y su clic, y los borra para que ni la Guía ni el juego los vean.
- Los avisos salen como toasts con `XNotifyQueueUI` (656).

Es estable porque no depende de cómo esté dibujada la Guía.

**Inyectar menús de verdad (XUI)** se hace desviando `XuiSceneCreate`/`XuiSendMessage` y buscando elementos por ID (`GuideMain`, `btnMCX`). Lo hacen Tupapa (reemplaza el botón de Media Center) y usb-audio-x360 (añade una fila).

Riesgos:
- Los ordinales y las escenas son los del dashboard 17559. Otro dashboard o una actualización de hud.xex lo rompe.
- Varios plugins compiten por el mismo espacio de la Guía.
- Un fallo dentro de hud.xex cuelga la consola.

Si más adelante se quiere un menú, lo más seguro es `XamShowMessageBoxUI` (una ventana con hasta 3 botones, sin tocar escenas), abierto con un atajo. Habría que escribirlo desde cero, sin copiar a Tupapa.

## 4. El reproductor nativo de la consola

- **Formatos:** WMA y MP3 desde el disco duro o USB. AAC necesita la actualización multimedia y sin DRM. No admite FLAC/APE. Fuentes: [1](https://jakeludington.com/2010/02/21/what_format_do/), [2](https://techsolutions.support.com/how-to/how-to-play-music-on-an-xbox-360-10554).
- **Orígenes:** CD, la biblioteca del disco duro (música ripeada, que se navega por álbum/artista/género, [KB 906500](https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/906/500.HTM)) y dispositivos portátiles/USB.
- **Lo que falta:** no hay vista de carpetas del disco duro. Una carpeta cualquiera como `Hdd1:\Music` no es visible para el reproductor nativo (no confirmado con una página oficial). Ese es el hueco que llena este prototipo.
- **Controles en la Guía:** reproducir/pausa, saltar, aleatorio/repetir y volumen de la música. El conjunto exacto no está verificado.
- **Juegos:** mientras suena la música del usuario, la música del juego se calla. Un juego puede recuperar el control temporalmente con `XMPOverrideBackgroundMusic`.
- **¿Puede un plugin manejarlo?** Las funciones `XMP*` no son exportaciones de xam. Están en `xmp.lib` y envían mensajes a la app 0xFA de XAM (`XMsgInProcessCall`, xam 500). Por eso el plugin puede enlazar `xmp.lib` y llamarlas. Hay dos puntos que **solo una prueba en la consola resuelve**:
  1. `xmp.lib` siempre se identifica como cliente "juego". Según Xenia (emulador, no confirmado en hardware), XAM rechaza esos comandos si el juego no tiene el control de la reproducción.
  2. Xenia borra las listas de un título cuando ese título termina. Si la consola hace lo mismo, la música se corta al cambiar de juego y hay que volver a empezarla (stick derecho → en la Guía).
- **¿Su audio llega a los audífonos Bluetooth?** Debería, porque la captura MEC toma la mezcla final del render de la consola, donde XMP mezcla la música. No se ha probado.

## 5. El prototipo

**Plugin (`src/bt360_music.c`, nuevo)**
- Un hilo propio: las llamadas a XMP son síncronas y no deben frenar el hilo de BTstack/A2DP.
- Lee la carpeta de `Hdd1:\bt360_music.cfg` (texto; por defecto `Hdd1:\Music`).
- Traduce `Hdd1:`/`Usb0-2:` a la ruta de dispositivo y crea el enlace `Bt360Mus:` en `\System??` y en `\??`.
- Recorre hasta 3 niveles de subcarpetas, con un máximo de 200 canciones.
- Crea la lista "Blue360" (PERMANENT) y la reproduce. Muestra un toast con el título de la canción.

**Atajos con la Guía abierta** (`src/bt360_xinput.c`):

| Gesto | Acción |
|---|---|
| Stick derecho → | Siguiente canción (si no suena nada, empieza la carpeta) |
| Stick derecho ← | Canción anterior |
| Clic corto del stick derecho | Pausa / reanudar (al soltar; si no suena nada, empieza la carpeta) |
| Mantener el clic del stick derecho 0,7 s | Silenciar / quitar silencio. Aviso corto «Audio silenciado» / «Audio activado», sin barra de volumen |

Desde el 2026-12-08 no hay aviso al cambiar de canción, pausar o reanudar: el panel de la Guía muestra el estado. Siguen los avisos de error, de carpeta vacía, de aleatorio y de los volúmenes LT/RT.
| Stick derecho ↑/↓ | Volumen, sin cambios |

**IPC:** nuevo ordinal 27 `Bt360Ipc_MusicCommand(cmd)`. Comandos `BT360_MUSIC_PLAY/NEXT/PREV/PAUSE/SHUFFLE` en `bt360_ipc.h`.

**Manager:** Audio → fila "Música de una carpeta" (muestra la carpeta).
- A: reproducir
- X: elegir la carpeta con el teclado virtual
- Y: aleatorio

Los textos están en `lang.h` (es/en/pt). Los atajos de la Guía están en el panel derecho.

**Toasts del plugin:** en `bt360_lang.c` (es/en/pt).

**Atajos tomados a propósito (shortcut):**
- Tope fijo de 200 canciones en búferes estáticos.
- Sin orden alfabético: se usa el orden del sistema de archivos.
- Sin leer etiquetas ID3: el título es el nombre del archivo.
- Una lista PERMANENT no se puede borrar. Si cambias de carpeta dentro del mismo título, la lista anterior queda en la Guía hasta salir del título.
- No reanuda solo después de cambiar de juego.

## 6. Plan de prueba en consola (pendiente)

Antes de empezar, guarda una copia del plugin y del Manager que están instalados (v3.3.1 beta).

1. Instala `build\bt360.xex` y `build\bt360_manager.xex` de la rama (como `default.xex`) por el procedimiento habitual (FTP con Aurora abierto).
2. Copia 3 o 4 MP3 a `Hdd1:\Music`.
3. En el Manager, ve a Audio → Música de una carpeta → **A**. Esperado: toast "Sonando: …" y música en la TV o en los audífonos. En `Hdd1:\bt360.log`, anota las líneas `MUSIC:` con los códigos de `XMPCreateTitlePlaylist`/`XMPPlayTitlePlaylist`.
4. Abre la Guía → Media. ¿Aparece "Blue360" o la canción actual? ¿Funcionan los controles nativos (pausa, saltar, aleatorio, volumen)?
5. Con la Guía abierta: stick derecho → y ←, clic corto (pausa), clic largo (silencio). En el Manager: **Y** (aleatorio).
6. Sal del Manager a Aurora. ¿Sigue sonando? Lanza un juego, abre la Guía y mueve el stick derecho →. ¿Suena dentro del juego y llega a los audífonos Bluetooth?
7. Con **X**, cambia la carpeta a `Usb0:\Music` y repite el paso 3.

**Si el paso 3 falla:** el log dice dónde.
- `FindFirstFile fallo`: el enlace `Bt360Mus:` no se resuelve en el proceso del sistema.
- Error en `XMPCreateTitlePlaylist`/`XMPPlayTitlePlaylist`: XAM rechaza al cliente "juego".
- Todo da 0 pero no suena: la ruta `Bt360Mus:\…` no le sirve a XMP.

**Plan B:** llamar a las variantes `XMP*Ex` de `xmp.lib` (C++, con cliente HUD = 1) desde un archivo C++ pequeño.

**Plan C:** decodificar con minimp3 (CC0) en el plugin y mezclar en el PCM del A2DP. Sonaría solo en los audífonos, sin depender de XMP ni del título activo, pero es mucho más código.

## 7. Resultado de la prueba y siguiente paso (2026-12-08)

**Resultado:** el prototipo XMP suena, pero la música se corta al salir del Manager. Era lo esperado: la consola borra la lista de un título cuando ese título se cierra. Con XMP tampoco hay volúmenes separados, porque la música entra en la mezcla de la consola junto con el juego, y Blue360 captura esa mezcla ya hecha.

**Cómo lo hace Aurora:** los botones que Aurora pone en la Guía vienen de su plugin HUD, que es de código cerrado y modifica las pantallas XUI de la Guía. Es la misma técnica de la sección 3, así que Blue360 también puede hacerlo. Hay dos condiciones:
- La implementación tiene que ser propia (clean-room): Tupapa no tiene licencia y usb-audio-x360 es GPL.
- Depende del dashboard 17559. Si se equivoca un nombre de escena, se cuelga la Guía.

Fuentes: [ConsoleMods: Aurora](https://consolemods.org/wiki/Xbox_360:Aurora), [se7ensins: Aurora temps](https://www.se7ensins.com/forums/threads/aurora-temps.1332961/post-10605296).

**Propuesta: plan C, con nuestro propio decodificador en el plugin.**
1. Un hilo del plugin lee el MP3 por bloques, lo decodifica con minimp3 a PCM y, si hace falta, lo convierte de 44,1 a 48 kHz. El resultado va a un búfer circular.
2. `bt360_audio.c` mezcla ese PCM antes del SBC, en el mismo punto donde ya mezcla las voces del sintetizador. Cada fuente tiene su ganancia: juego = captura MEC, música = PCM decodificado.
3. El plugin no se descarga al cambiar de título, así que la música sigue sonando en Aurora, en el dashboard y en los juegos.
4. Desde la Guía (fase 1, sin inyección):
   - Palanca derecha ↑/↓: volumen de la música.
   - LB/RB + palanca: volumen del juego.
   - Un aviso muestra "Música 65% · Juego 80%".
5. Fase 2, opcional: un botón "Blue360" inyectado en la Guía que abre un `XamShowMessageBoxUI` con 3 botones (Pausa / Siguiente / Volumen…).
6. En el Manager, la sección "Música" pasa a ser propia, con el diseño C del lienzo (pantalla completa oscura), que el usuario eligió el 2026-12-08. La opción sale de Audio.

**Por qué la pantalla no mostraba la canción en la primera prueba:** el plugin se subió pero la consola no se reinició, así que seguía cargado el plugin viejo, que no tiene el ordinal 28. El log lo confirma: no hubo arranque nuevo después de instalar.

## 8. Plan C hecho (2026-12-08, instalado, falta probar en consola)

El usuario pidió solo esto: "que suene al cerrar la app". Lo de la Guía (puntos 4 y 5 del plan) queda para después.

- `src/bt360_music.c` ya no usa XMP:
  - Lee la carpeta del cfg y busca los `.mp3` (hasta 3 niveles de subcarpetas, máximo 200 canciones).
  - Abre cada archivo por su ruta de dispositivo y salta la etiqueta ID3v2.
  - Decodifica con minimp3 (`third_party/minimp3`, CC0, compilado como C++ igual que BTstack).
  - Pasa el audio a la frecuencia del A2DP (44,1 o 48 kHz) con interpolación lineal y lo deja en un búfer de unos 0,35 s.
  - El hilo es de sistema y está en el hilo de hardware 4, con prioridad normal; el worker BT tiene prioridad más alta y lo interrumpe cuando hace falta.
- `fill_pcm_frame` mezcla la música (`BtMusic_Mix`) por encima del juego. Lo hace también cuando la captura está apagada, pero no durante el tono de prueba.
  - Ganancia = volumen de los audífonos × volumen de la música, con la misma curva. La música arranca al 80 %.
- Comandos:
  - Reproducir: vuelve a leer la carpeta.
  - Siguiente.
  - Anterior: pasados 3 s, reinicia la canción.
  - Pausa: es inmediata, porque deja de mezclar.
  - Aleatorio.
  - Volumen ±5.
  - Al terminar una canción pasa a la siguiente y, al final de la lista, vuelve a empezar.
- Estado para el Manager (ordinal 28): título = nombre del archivo, artista = carpeta, posición, tiempo transcurrido (por muestras mezcladas), duración estimada (tamaño ÷ bitrate) y barras con el nivel de la música.
- El log anota cada canción con su frecuencia, canales y bitrate (`MUSIC: <título> | 44100 Hz, ...`).
- Se quitaron `xmp.lib` y el medidor de la captura MEC.

**Límites:**
- Solo suena en los audífonos Bluetooth. Sin audífonos conectados, la canción queda "sonando" pero en pausa de hecho.
- Solo MP3.
- El cambio de canción y el título van unos 0,35 s por delante de lo que se oye.
- En VBR, la duración es una estimación.
- Falta medir cuánta CPU gasta minimp3 en el Xenon. Decodifica en escalar, sin SIMD.
- El volumen de la música no se guarda: vuelve a 80 % al reiniciar.

**Prueba en consola (2026-12-08):** la música sigue sonando al salir del Manager. ✔

## 9. Volumen del juego aparte (2026-12-08, compilado, falta instalar)

- Comandos 8/9 (`BT360_MUSIC_GAME_VOL_UP/DOWN`) y el campo `gameVol` al final del estado del ordinal 28.
- `fill_pcm_frame` aplica al audio de la consola (captura MEC) la ganancia de los audífonos × la del juego, con la misma curva. La música usa audífonos × música. Al 100 % no cambia nada respecto a antes.
- En la Guía, con el aviso "Música X % · Juego Y %" al soltar la palanca:
  - LT mantenido + palanca derecha ↑/↓ = juego.
  - RT mantenido + palanca derecha ↑/↓ = música.
  - Sin gatillo, la palanca sigue controlando el volumen de los audífonos.
- En el Manager (pantalla Música):
  - Izq/Der = música, Arr/Abj = juego.
  - Los dos niveles aparecen a la izquierda, uno encima del otro, con la pista de la Guía debajo de los botones.
- Los volúmenes de música y juego no se guardan: vuelven a 80 % y 100 % al reiniciar.
- Una fila propia en la Guía, al estilo Aurora, queda como tarea aparte. Ver la tarjeta "Fila Blue360 en la Guía Xbox".

## 10. La Guía: de la fila en Inicio a «Multimedia Blue360» (2026-12-08)

Código: `src/bt360_guide.c`. Es clean-room: sale de los headers y la documentación del XDK, de los ordinales de Xenia (verificados línea por línea) y de los datos públicos de `docs/GUIA_INVESTIGACION.md`.

- **Enganche.** `XuiSceneCreate` (xam 855) se engancha 1,5 s después de arrancar. Primero llama al original y nunca cambia su resultado.
- **Lo que se probó y se retiró.** Primero hubo una fila «Música Blue360» bajo la última fila de Inicio (o en Configuración › Preferencias) que abría un panel propio con el diseño de Multimedia. Se quitó: ahora todo va en la pestaña Multimedia de la Guía (10.1).
- **Anti-bucle de arranque.** Antes de la primera inyección se escribe `Hdd1:\bt360_guia.flag`, y el plugin lo borra a los 10 s.
  - Si al arrancar el archivo sigue ahí, la Guía no se toca. Hay que borrar el archivo para reintentar.
  - `Hdd1:\bt360_singuia.flag` apaga todo lo de la Guía a mano.
- **Diagnóstico en `bt360.log` (líneas `GUIA`):**
  - Cada escena creada.
  - Las bases de las escenas, las rutas de los íconos y si la flecha abajo llega a nuestra fila.
  - Una vez por arranque, el mapa entero de la Guía (desde `GuideMainScene`: id, clase, `Visual`, texto, posición, tamaño, visible) en `Hdd1:\bt360_guia_mapa.txt`. Va a un archivo propio porque el log no se escribe al disco mientras los audífonos reciben audio.

**Primera prueba en la consola (2026-12-08, 17559), con la fila y el panel:**
- La fila salía en Inicio, en 0,84 (323x28). Las escenas de la Guía se crean cada vez que se abre.
- `XM_GET_BOUNDS` da 0x0 al inyectar; las propiedades `Width`/`Height` sí sirven.
- Ancestros de la pestaña: `HomeTabSignedIn` (0,1) → `Tab2` `HomeTabHostScene` (285,135) → `Tabscene` `XuiTabScene` → `HUDScene` `GuideMainScene` (852x480, con `OpenType`).
- `XuiSceneNavigateForward` desde `HUDScene` da S_OK, pero el hud trata el panel como subpágina: pliega las pestañas laterales, deja una franja clara a la izquierda y, al volver con B, la Guía queda en blanco.
- La fuente de la Guía no tiene ►◄■▌♪↔: salen como cuadros o «...». Por eso los textos son ASCII.

### 10.1 «Multimedia Blue360» (2026-12-08, compilado, sin probar en consola)

El mapa de la Guía (`Hdd1:\bt360_guia_mapa.txt`) mostró:
- La Guía tiene 4 pestañas fijas dentro de `Tabscene` (`XuiTabScene`): `Tab1` `GamesTabScene`, `Tab2` `HomeTabHostScene`, `Tab3` `MediaTabScene` y `Tab4` `SettingsTabScene`. Las franjas laterales son `Blade3`…`Blade8` y `Blade_Center`.
- Los títulos son `XuiText` sueltos dentro de `Tabscene`: `txt_Media` y `txt_MediaSel` (el de la pestaña seleccionada).
- Multimedia (`Tab3`, 293x210): 4 filas (`btnVideoLibrary` y = 1, `btnMusicLibrary` 29, `btnPictureLibrary` 57, `btnMCX` 85, de 323x28), un hueco libre en y = 113, y `scnMusic` (y = 144) → `sceneMiniMediaPlayer` (`MiniMediaPlayer.xur`). Este último contiene `btnPlaylist` («Seleccionar música») y `sceneControlsContainer`, con `btnPlay`, `btnPrev`, `btnStop`, `btnNext`, `btnPlaybackMode` y `btnVolume` (50x28, visual `xuiButtonImageCenteredMusic`).
- Orden de creación al abrir la Guía: `SettingsTabSignedIn`, `MiniMediaPlayer`, `HomeTabSignedIn`, `GamesTabSignedIn` y al final `GuideMain.xur`, que vuelve con el árbol completo.

Cómo funciona (siempre, haya o no música cargada):
- Al volver `GuideMain.xur`, el plugin crea sus botones como hijos de `Tab3`, al lado de las filas nativas. Los `NavUp`/`NavDown` se resuelven entre hermanos: la primera versión los ponía dentro del reproductor y la flecha abajo nunca llegaba a la barra.
- Debajo de «Windows Media Center», en el hueco libre, va «Reproductor Blue360». Con A escribe `Hdd1:\bt360_abrir_musica.flag` y lanza la app (`XamLoaderLaunchTitle`, xam 420) desde `Hdd1:\Apps\Blue360\default.xex` o `Hdd1:\Apps\BT360\default.xex`. La app borra el archivo al arrancar y abre directo en Música.
- `btnPlaylist` y los 6 botones de la barra quedan ocultos, y los propios ocupan su lugar con el mismo visual. La fila muestra la canción, o «Reproducir mi música» si no hay nada sonando (A = reproducir/pausa). El título pasa a «Multimedia Blue360», y se vuelve a poner si la Guía lo cambia.
- Navegación: Media Center → Reproductor Blue360 → canción → barra. Izq/Der recorren la barra en anillo.
- Cada ícono se copia del botón nativo con `XM_GET_SOURCE_IMAGE` / `XM_SET_SOURCE_IMAGE` (2017/2018). Las rutas relativas (`mediaPlay.png`, `ico_32x_last.png`…) se resuelven contra la carpeta de su escena. Si `MiniMediaPlayer.xur` y `GuideMain.xur` cargan de carpetas distintas, se les antepone la del reproductor. El log anota ambas bases.
- El botón del parlante muestra dos filas de volumen (música / juego) en lugar de las 4 filas nativas. Izq/Der ajustan; A o B vuelven.
- Los botones de Multimedia ya no manejan el reproductor nativo de Xbox: la barra es la de Blue360.
- El botón de play muestra siempre el ícono que tenía el nativo: todavía no se conoce la ruta del ícono de pausa.

**Primera prueba de «Multimedia Blue360» (2026-12-08, captura `image19.bmp` + `bt360.log`):**
- Funcionaron el título «Multimedia Blue360», la fila «Reproductor Blue360» (abajo desde Media Center llega y abre el Manager en Música), la fila de canción («|| Epic Future Bass») y la barra de 6 botones.
- **Bug de íconos:** 5 de los 6 íconos salían vacíos (solo se veía `sharedres://ico_32x_shuffle.png`). El log mostró que `MiniMediaPlayer.xur` recibe `szBasePath = "section://@0,hud#GuideMain.xur"` y `scene_base()` no recortaba tras `#`, generando rutas inválidas (`section://@0,hud#GuideMain.xurmediaPlay.png`, etc.).
- **Corrección (instalada `C6F2525D9508`):**
  - `scene_base()` recorta siempre tras el último `/`, `\` o `#` (dejando `section://@0,hud#`).
  - Primer disparo del timer bajado de 250 ms a 30 ms para que los botones aparezcan de inmediato al abrir la Guía, y mantenimiento pasado a 500 ms.
  - `media_tick()` reasegura visibilidad de los botones propios y `labels_load()` pasa a ejecutarse una vez en `media_set()`.
  - `map_guide()` (40 KB síncronos en el hilo de la Guía) queda desactivado por defecto salvo que exista `Hdd1:\bt360_guia_mapa.flag`.

**Propuesta 3 en «Multimedia Blue360» (2026-12-08):**
- `Tab3` pasa a ser un centro de accesos rápidos de Blue360 con **5 filas superiores dinámicas** (`B360R0..B360R4`, visual `XuiButtonGuide`) y **11 íconos PNG 20×20 embebidos** en `src/bt360_guide_icons.h` (2,5 KB totales, cargados en `mainImage` vía `memory://<addr>,<size>` y verificados en el log con `XuiCreateTextureBrush` ord. 907 / `XuiDestroyBrush` ord. 908):
  - **Portada (`GV_MAIN`):** hasta 3 dispositivos Bluetooth guardados (conectados primero; texto limpio sin prefijos ni puntos, con porcentaje de batería si está conectado; ícono verde = conectado / gris = desconectado; **A** conecta o desconecta al instante), «Buscar y emparejar nuevo» y «Mas opciones y Manager».
  - **Subvistas *inline* dentro de `Tab3`** (**B** vuelve sin cerrar el juego ni romper pestañas):
    - `GV_PAIR`: escaneo Bluetooth de 30 s en vivo; **A** en un descubierto detiene el escaneo y conecta.
    - `GV_MORE`: «Todos los dispositivos» (`GV_DEVICES`, paginado con Izq/Der), «Silenciar / Activar sonido audifonos», «Abrir Manager en Musica» (`XamLoaderLaunchTitle`), «Apps nativas de Xbox» (`GV_NATIVE`, muestra las 4 filas originales de Xbox + «Volver»).
    - `GV_VOL` (desde el parlante de la barra): volumen de música, volumen de juego, silenciar audífonos y volver.
- Fila de canción (`B360MNow`): espacio exclusivo de solo lectura para mostrar el título limpio de la canción (vacío cuando no hay música, sin «Reproducir mi música» ni disparar reproducción con A); la navegación salta directo entre la última fila superior y la barra de 6 botones.
- **Opción B con íconos (2026-12-08):** portada simplificada a 4 filas (igual que el Multimedia original de Xbox, dejando el 5.º hueco libre) con íconos 20×20 a la derecha: hasta 2 dispositivos guardados a 1 clic, «Emparejar dispositivo» (escaneo 30 s *inline*) y «Abrir Blue360». La fila inferior queda exclusiva de solo lectura para mostrar el título de la canción (vacía si no suena nada) y la navegación salta directo entre la última fila superior y la barra de 6 botones.
- **Prueba `A755F7A6E008`:** navegación, conexión de audífonos a 1 clic, reproducción y diseño aprobados; pero «Abrir Blue360» no lanzó `default.xex` (`XamLoaderLaunchTitle` ord. 420 con ruta NT desde el hilo XUI fue ignorado). **Corrección:** cambiado a `XamLoaderLaunchTitleEx` (xam 421) con `szMountPath` explícito (`\Device\Harddisk0\Partition1\Apps\BT360`), ejecutado desde `BtGuide_TickPassive()` fuera del hilo XUI.
- **Pulido final (2026-12-08):**
  - «Abrir Blue360» en la Guía ahora cierra la Guía limpiamente (`XuiBubbleMessage` ord. 802 con `VK_PAD_B` desde `Tab3`, espera 120 ms y lanza `XamLoaderLaunchTitleEx`) y borra `bt360_abrir_musica.flag` para abrir el Manager en su pantalla principal.
  - En el Manager (`manager/main.c`), **X (Carpeta)** abre un **explorador visual de carpetas** (`Hdd1:` / `Usb0–2:`, conteo de MP3, navegación con A/B y selección con A o X) en lugar del teclado virtual.
  - Panel de bienvenida (`manager/lang.h`, `manager/main.c`): añadido Paso 3 interactivo opcional (`WIZ_MUSIC`, tras detectar el adaptador) para elegir la carpeta de música con el explorador visual o pulsar B para omitir, en ES/EN/PT.
  - Opciones del Manager (`OI_GUIDE_MENU`): nuevo interruptor «Menú en la Guía Xbox» (crea o borra `Hdd1:\bt360_singuia.flag` y limpia `Hdd1:\bt360_guia.flag` al activar, aplica al reiniciar).
  - Versión subida a **`3.4.0`** (`manager/updater.h`, `manager/lang.h`), capturas `06..10` en `docs/screenshots/`, `README.md` y `README.en.md` renovados con badges en vivo y galería compacta.
