# Investigación de la Guía Xbox (Dashboard 17559) para Blue360

Documento de referencia técnica para añadir una entrada **«Blue360»** en la Guía Xbox (dashboard/kernel **17559**) que abra un panel con el diseño de la pestaña **Multimedia** nativa (lista superior + barra inferior de 6 controles: reproducir/pausa, anterior, detener, siguiente, aleatorio y volumen).

- **Rama / entorno de trabajo:** `06_Proyectos\bt360-music-proto` (`proto/music-player`).
- **XDK verificado localmente:** Microsoft Xbox 360 SDK `2.0.21256.0` en `C:\Program Files (x86)\Microsoft Xbox 360 SDK`.
- **Estado de acceso a consola durante esta investigación:** la consola configurada en Xbox 360 Neighborhood (`192.168.10.15`) no respondió (sin respuesta a ping, FTP puerto 21 cerrado/timeout y `xbdir` sin conexión) y no existe un volcado local de `Flash:\hud.xex` / `huduiskin.xex` de 17559 en el equipo. Por ello, todo dato que requiera inspeccionar directamente el binario/XZP de 17559 se marca explícitamente como **sin confirmar**, acompañado del procedimiento exacto para extraerlo cuando la consola esté encendida.

---

## 1. Dónde están las escenas XUI de la Guía en 17559 y cómo leerlas con el XDK

### 1.1 Ubicación en la consola (dashboard 17559)

En Xbox 360 (kernel/dashboard 17559), la Guía Xbox no vive como archivos `.xui` sueltos en el disco duro del usuario, sino en la **partición Flash (NAND)** del sistema, empaquetada dentro de módulos `.xex` como recursos `.xzp` (Xbox Zipped Package) que contienen escenas compiladas en formato binario `.xur`:

| Archivo en consola | Ubicación | Contenido / rol | Estado |
|---|---|---|---|
| `hud.xex` | `Flash:\hud.xex` (NAND) | Ejecutable principal del HUD / Guía Xbox. Embebe recursos `.xzp` (referidos en la escena como `hud.xzp` o sección de recurso embebida) con las escenas `.xur` de la Guía. | Ubicación en `Flash:` confirmada en documentación pública; nombre exacto del recurso `.xzp` interno en 17559: **sin confirmar** (requiere volcado directo). |
| `huduiskin.xex` | `Flash:\huduiskin.xex` (NAND) | Recursos visuales / skin del HUD y notificaciones (p. ej. `notify.xur`, visuales de controles del HUD). | Confirmado en documentación pública; lista exacta de `.xur`/visuales en 17559: **sin confirmar**. |
| `xam.xex` | `Flash:\xam.xex` (NAND) | Módulo XAM que exporta el motor XUI y contiene recursos compartidos (`shrdres.xzp`). | Confirmado en documentación pública; contenido exacto en 17559: **sin confirmar**. |
| `Guide.*.xex` | `Flash:\` (NAND) | Submódulos específicos de páginas de la Guía (p. ej. `Guide.Friends.xex`, `Guide.ChatAndMessenger.xex`, etc.). | Confirmado en documentación pública; lista completa en 17559: **sin confirmar**. |

**Cómo leerlos desde la consola (solo lectura, fuera del repositorio):**
1. Con la consola encendida, copiar `Flash:\hud.xex` y `Flash:\huduiskin.xex` a una carpeta **fuera del repositorio** (p. ej. `C:\Temp\dash17559\`) usando:
   - **Xbox 360 Neighborhood** (explorador de Windows o `xbcp.exe /X:192.168.10.15 xFlash:\hud.xex C:\Temp\dash17559\`), o
   - **FTP de Aurora** (descarga en solo lectura desde `Flash/`).
2. No incluir nunca archivos extraídos de Microsoft dentro del repositorio ni publicarlos.

### 1.2 Cómo extraer y leer las escenas con las herramientas del XDK (`bin\win32`)

Herramientas XUI verificadas en `C:\Program Files (x86)\Microsoft Xbox 360 SDK\bin\win32` (versión `2.0.21256.0`):

- `xuipkg.exe` — *Microsoft(R) Xbox XUI Packaging Utility*
- `XuiTool.exe` — *Xbox UI Authoring Tool* (editor gráfico WYSIWYG)
- `xui2resx.exe` — *Microsoft(R) Xbox Xui-to-Resx Converter*
- Herramientas auxiliares presentes en la misma carpeta: `xui2bin.exe` (`.xui` → `.xur`), `resx2xui.exe` (`.resx` → `.xui`), `xuiver.exe` (actualiza versión de `.xui`).

**Flujo completo de inspección paso a paso:**

1. **Extraer el `.xzp` embebido en `hud.xex` / `huduiskin.xex`:**
   `xuipkg.exe` opera sobre archivos `.xzp`, no sobre `.xex`. Primero se vuelcan los recursos embebidos del `.xex` con **XexTool** (herramienta externa al XDK):
   ```powershell
   xextool -d C:\Temp\dash17559\hud_res C:\Temp\dash17559\hud.xex
   ```
   Esto extrae el/los contenedores `.xzp` internos en la carpeta destino.

2. **Listar y desempaquetar el `.xzp` con `xuipkg.exe`:**
   Opciones verificadas directamente ejecutando `xuipkg.exe /?`:
   ```powershell
   # Ver el índice de archivos dentro del .xzp (nombres de .xur, texturas, tablas de cadenas)
   & "C:\Program Files (x86)\Microsoft Xbox 360 SDK\bin\win32\xuipkg.exe" /V C:\Temp\dash17559\hud_res\hud.xzp

   # Desempaquetar el contenido del .xzp al directorio actual (o desde una subcarpeta vacía)
   & "C:\Program Files (x86)\Microsoft Xbox 360 SDK\bin\win32\xuipkg.exe" /U C:\Temp\dash17559\hud_res\hud.xzp
   ```
   Otras opciones relevantes de `xuipkg.exe`: `/O archive` (crear), `/A archive` (añadir), `/R` (recursivo), `/E filename` (archivo XML de extensiones de clases personalizadas), `/NOCONVERT` (evita autoconversión de `.xui`/`.resx`).

3. **Convertir `.xur` (binario) a `.xui` (XML legible) e inspeccionar el árbol con `XuiTool.exe`:**
   - Abrir `C:\Program Files (x86)\Microsoft Xbox 360 SDK\bin\win32\XuiTool.exe`.
   - `File > Open` → abrir el `.xur` extraído.
   - En el árbol de objetos de `XuiTool.exe` se inspeccionan `Id`, clase XUI, `Visual`, posición (`Position`), dimensiones (`Width`/`Height`) y propiedades de navegación (`NavUp`, `NavDown`, `NavLeft`, `NavRight`).
   - `File > Save As` → guardar con extensión **`.xui`** para obtener el XML plano y buscar/leer todos los controles en un editor de texto.
   - **Nota sobre compatibilidad (`sin confirmar`):** `XuiTool.exe` 2.0.21256.0 puede mostrar avisos o rechazar `.xur` del sistema 17559 si usan clases HUD personalizadas no registradas en un XML de extensión (`/E`) o versiones de formato binario `.xur` distintas. Si ocurre, la alternativa usada en la comunidad es desempaquetar con *XZP Tool v2* y convertir `.xur` → `.xui` con *XUIHelper* / *XuiWorkshop*, o inspeccionar el árbol en vivo desde un plugin (ver §2.4).

4. **Extraer cadenas localizables con `xui2resx.exe`:**
   Opciones verificadas directamente ejecutando `xui2resx.exe /?`:
   ```powershell
   & "C:\Program Files (x86)\Microsoft Xbox 360 SDK\bin\win32\xui2resx.exe" [/R] [/E ext.xml] [/L Class\Prop] entrada.xui salida.resx
   ```
   **Importante:** `xui2resx.exe` toma **archivos fuente XML `.xui`** (no `.xur` binarios) y genera archivos `.resx` de localización. Por tanto, solo se usa *después* de convertir `.xur` → `.xui`.

---

## 2. El árbol de la Guía Xbox (dashboard 17559)

### 2.1 Pestañas y escenas principales

Según las capturas de referencia (`guia_multimedia_nativa.png` y la captura de la pestaña de perfil con Aurora) y la documentación pública sobre kernel 17559:

| Orden (izq. → der.) | Pestaña / Pantalla | Archivo de escena `.xur` | Notas y estado |
|---|---|---|---|
| Contenedor raíz | Guía Xbox (marco principal) | `GuideMain.xur` | **Confirmado** en documentación pública de 17559 (`sergiolimasks/xbox360-guia-item-com-reserva`) y `docs/MUSICA.md`. Contiene el `HUDScene` raíz con propiedad `OpenType`, usado como origen para `XuiSceneNavigateForward`. |
| Pestaña 1 | **Juegos y aplicaciones** | **sin confirmar** | Visible a la izquierda del perfil en ambas capturas. |
| Pestaña 2 (Inicio / Perfil) | **`<Perfil>`** (donde Aurora inyecta *Aurora Home*, *System Link*, *File Browser* y la barra de temperaturas) | Contiene `HomeTabSigned` (cuando hay sesión iniciada) | El patrón de subcadena `HomeTabSigned` en el `szScenePath` pasado a `XuiSceneCreate` está **confirmado** en kernel 17559 (`sergiolimasks`). El nombre exacto completo del `.xur` (p. ej. `HomeTabSignedIn.xur`) y la variante sin sesión iniciada están **sin confirmar**. |
| Pestaña 3 | **Multimedia** | **sin confirmar** | En discusiones públicas se mencionan nombres como `MediaTab` / `GuideMedia` / `Media.xur`, pero el nombre exacto del `.xur` en 17559 está **sin confirmar** sin volcar `hud.xex` o registrar `XuiSceneCreate`. |
| Pestaña 4 | **Configuración** | Pestaña principal: **sin confirmar**<br>Subpágina *Preferencias*: `Options.xur` | `Options.xur` (Configuración › Preferencias) está **confirmado** en kernel 17559 (`sergiolimasks`). |

### 2.2 Controles de la pestaña de Perfil / Inicio (donde Aurora inserta «Aurora Home»)

En la captura de referencia de la pestaña de perfil se observan 4 botones de lista (*Aurora Home*, *System Link* [deshabilitado], *File Browser*, *Abrir la bandeja*) más el panel inferior de temperaturas (*Processor*, *Graphics*, *Memory*, *Chassis*).

Lo confirmado sobre los botones de lista en pestañas de la Guía en 17559:
- **Clase XUI:** `XuiButton` (`XUI_CLASS_BUTTON`, `L"XuiButton"` en `xuielement.h`).
- **Visual nativo por defecto:** `XuiButtonGuide` (confirmado en `sergiolimasks` como visual por defecto en 17559; la práctica recomendada es leer la propiedad `Visual` de un botón hermano existente en la pestaña para heredar automáticamente el tema activo).
- **Geometría observada en 17559:** ancho ~`323` px (rango típico `200–400`), alto ~`28` px (rango típico `20–40`).
- **Propiedades clave de cada fila:** `Id`, `Text`, `Visual`, `Show` (BOOL), `NavUp`, `NavDown`, `Width`, `Height`, `Position`.
- **IDs exactos** de los controles nativos de la pestaña Inicio (p. ej. *Abrir la bandeja*) y de los controles inyectados por Aurora: **sin confirmar** (Aurora es de código cerrado y no se ha volcado `hud.xex`).

### 2.3 Controles de la pestaña «Multimedia» (según `guia_multimedia_nativa.png`)

En la captura de referencia `guia_multimedia_nativa.png` se distinguen tres bloques verticales dentro de la pestaña Multimedia:

#### Bloque 1: Lista superior (4 botones + 1 espacio libre debajo)

| Posición | Texto visible (ES) | ID XUI | Clase XUI | Visual | Estado |
|---|---|---|---|---|---|
| 1 | `Reproductor video` | **sin confirmar** | `XuiButton` *(probable, sin confirmar en `.xur`)* | **sin confirmar** *(prob. `XuiButtonGuide` o variante)* | Texto y posición confirmados en captura; ID/clase/visual sin confirmar. |
| 2 | `Reproductor música` | **sin confirmar** | `XuiButton` *(probable, sin confirmar en `.xur`)* | **sin confirmar** | Texto y posición confirmados en captura; ID/clase/visual sin confirmar. |
| 3 | `Visualizador de imágenes` | **sin confirmar** | `XuiButton` *(probable, sin confirmar en `.xur`)* | **sin confirmar** | Texto y posición confirmados en captura; ID/clase/visual sin confirmar. |
| 4 | `Windows Media Center` | `btnMCX` | `XuiButton` *(probable, sin confirmar en `.xur`)* | **sin confirmar** | ID `btnMCX` confirmado en `docs/MUSICA.md` (y usado por plugins en 17559); clase y visual exactos en `.xur` sin confirmar. |
| 5 (hueco) | *(espacio vacío entre lista y separador)* | — | — | — | Visible en la captura (~1 fila libre debajo de `Windows Media Center`). |

#### Bloque 2: Selector de música

| Texto visible (ES) | ID XUI | Clase XUI | Visual | Estado |
|---|---|---|---|---|
| `Seleccionar música` | **sin confirmar** | **sin confirmar** *(prob. `XuiButton`)* | **sin confirmar** | Visible en la captura sobre la barra de controles. |

#### Bloque 3: Barra inferior de reproducción (6 botones, de izquierda a derecha)

| # | Icono / función visible | ID XUI | Clase XUI | Visual | Estado |
|---|---|---|---|---|---|
| 1 | Reproducir / Pausa (`▶`) | **sin confirmar** | **sin confirmar** *(prob. `XuiButton`)* | **sin confirmar** | Visible en captura (deshabilitado cuando no hay música). |
| 2 | Pista anterior (`\|◀`) | **sin confirmar** | **sin confirmar** | **sin confirmar** | Visible en captura. |
| 3 | Detener (`■`) | **sin confirmar** | **sin confirmar** | **sin confirmar** | Visible en captura. |
| 4 | Pista siguiente (`▶\|`) | **sin confirmar** | **sin confirmar** | **sin confirmar** | Visible en captura. |
| 5 | Aleatorio / Shuffle (`🔀`) | **sin confirmar** | **sin confirmar** *(prob. `XuiButton` o `XuiCheckbox`)* | **sin confirmar** | Visible en captura (habilitado en la captura). |
| 6 | Volumen (`🔊`) | **sin confirmar** | **sin confirmar** | **sin confirmar** | Visible en captura (habilitado en la captura). |

### 2.4 Cómo confirmar en 5 minutos los IDs, clases y visuales faltantes

Cuando la consola esté disponible, existen dos vías limpias (ambas recomendadas; la segunda confirma además qué inyecta Aurora en tiempo de ejecución):

1. **Vía estática (offline):** copiar `Flash:\hud.xex` y `Flash:\huduiskin.xex` por Neighborhood o FTP de Aurora a una carpeta fuera del repo → `xextool -d` → `xuipkg.exe /U` → abrir los `.xur` en `XuiTool.exe` y guardar como `.xui`.
2. **Vía dinámica (en la consola):** en un build de diagnóstico temporal del plugin, registrar en el hook de `XuiSceneCreate` el `szScenePath` de cada escena creada al abrir la Guía y recorrer sus hijos recursivamente con `XuiElementGetFirstChild` (ord. `0x32B`) / `XuiElementGetNext` (ord. `0x330`), volcando al log `XuiElementGetId` (`0x32E`), el nombre de clase (`XuiGetObjectClass` + `XuiGetClass`), la propiedad `Visual`, `Position`, `Width`, `Height` y `Show`.

---

## 3. Notificaciones de pulsación (`XM_NOTIFY` / `XN_PRESS`) y firmas exactas de `xam`

Toda la información de esta sección fue verificada directamente en las cabeceras del XDK `2.0.21256.0` (`C:\Program Files (x86)\Microsoft Xbox 360 SDK\include\xbox\`) y los ordinales de `xam.xex` fueron contrastados con la tabla pública de Xenia (`src/xenia/kernel/xam/xam_table.inc`).

### 3.1 Cómo se entera la Guía de que se pulsó un botón (`XM_NOTIFY` / `XN_PRESS`)

1. Cuando el usuario pulsa **A** sobre un botón (`XuiButton`), el control procesa la entrada y envía una notificación **`XM_NOTIFY`** (`#define XM_NOTIFY 14`, `xuimessage.h:130`) hacia arriba por la cadena de ancestros (**bubbling** mediante `XuiBubbleMessage`, comenzando en el padre del botón).
2. El mensaje llega encapsulado en un `XUIMessage` (`xuibase.h:44-51`):
   ```c
   typedef struct XUIMessage
   {
       DWORD cbSize;
       DWORD dwMessage;   // XM_NOTIFY (14)
       BOOL bHandled;     // Poner a TRUE para consumir el evento y que no siga subiendo
       size_t cbData;     // sizeof(XUINotify)
       void *pvData;      // Puntero a XUINotify
   } XUIMessage;
   ```
3. `pMessage->pvData` apunta a `XUINotify` (`xuimessage.h:758-764`):
   ```c
   struct XUINotify
   {
       DWORD dwNotify;      // XN_PRESS (1) o XN_PRESSING (7)
       HXUIOBJ hObjSource;  // Handle del botón que originó la pulsación
       size_t cbData;       // Tamaño de los datos extra (sizeof(XUINotifyPress))
       void *pvData;        // Puntero a XUINotifyPress (o XUINotifyPressing)
   };
   ```
4. Códigos de notificación relevantes (`xuimessage.h:736-742`):
   - `#define XN_PRESS 1` — `// bubble starting at parent` (pulsación completada). Datos extra en `XUINotifyPress` (`xuimessage.h:816-819`):
     ```c
     struct XUINotifyPress
     {
         BYTE UserIndex;
     };
     ```
   - `#define XN_PRESSING 7` — `// bubble starting at parent` (antes/durante la pulsación; permite cancelar con `bSkipPress`). Datos extra en `XUINotifyPressing` (`xuimessage.h:828-833`):
     ```c
     struct XUINotifyPressing
     {
         BOOL bInPress;   // FALSE cuando la pulsación aún no ha ocurrido y puede omitirse
         BOOL bSkipPress; // Solo modificable cuando !bInPress
         BYTE UserIndex;
     };
     ```
5. En clases C++ que usan los mapas de mensajes de `xuiapp.h` (`xuiapp.h:2413-2436`), las macros `XUI_ON_XM_NOTIFY`, `XUI_ON_XM_NOTIFY_PRESS` y `XUI_ON_XM_NOTIFY_PRESS_EX` comprueban exactamente:
   - `pMessage->dwMessage == XM_NOTIFY`
   - `((XUINotify *)pMessage->pvData)->dwNotify == XN_PRESS`
   - Identifican el botón comparando `pNotify->hObjSource` (o consultando `XuiElementGetId(pNotify->hObjSource, &id)`).
   - Para interceptar el clic sin que la escena nativa ejecute su acción original, el manejador marca `pMessage->bHandled = TRUE` y devuelve `S_OK`.

**Dos formas de recibir el evento desde un plugin:**
- **Clase propia registrada con `XuiRegisterClass`** (`ObjectProc` del panel padre que contiene el botón): recibe directamente `XM_NOTIFY` / `XN_PRESS` cuando se pulsa su hijo, sin necesidad de enganchar `XuiSendMessage` globalmente.
- **Hook a `XuiSendMessage` (ord. `0x35F`) o filtro con `XuiSetMessageFilter` (ord. `0x3A6`):** intercepta todos los mensajes XUI (útil cuando se reutiliza un botón nativo como `btnMCX`, aunque `XuiSetMessageFilter` solo admite un filtro global a la vez y puede pisar o ser pisado por otro plugin si no se encadena el puntero devuelto).

### 3.2 Firmas exactas de las 6 exportaciones de `xam.xex`

*(Nota: en el XDK, las declaraciones de `XuiSendMessage`, `XuiSetMessageFilter` y `XuiRegisterClass` están en `xuibase.h`, incluido indirectamente por `xuielement.h` y `xuiapp.h`; `XuiSceneCreate`, `XuiElementGetChildById` y `XuiElementAddChild` están en `xuielement.h`. Todas se resuelven en tiempo de ejecución desde `xam.xex` por ordinal mediante `XexGetProcedureAddress`.)*

| Función | Ordinal `xam.xex` (hex / dec) | Cabecera XDK y línea | Firma exacta |
|---|---|---|---|
| `XuiElementAddChild` | `0x328` / `808` | `xuielement.h:475` | `HRESULT APIENTRY XuiElementAddChild(HXUIOBJ hObj, HXUIOBJ hChild);` |
| `XuiElementGetChildById` | `0x32A` / `810` | `xuielement.h:497` | `HRESULT APIENTRY XuiElementGetChildById(HXUIOBJ hObj, LPCWSTR szId, HXUIOBJ *phChild);` |
| `XuiRegisterClass` | `0x34A` / `842` | `xuibase.h:565` | `HRESULT APIENTRY XuiRegisterClass(const XUIClass *pClass, HXUICLASS *phClass);` |
| `XuiSceneCreate` | `0x357` / `855` | `xuielement.h:1826` | `HRESULT APIENTRY XuiSceneCreate(LPCWSTR szBasePath, LPCWSTR szScenePath, void* pvInitData, HXUIOBJ* phScene);` |
| `XuiSendMessage` | `0x35F` / `863` | `xuibase.h:580` | `HRESULT APIENTRY XuiSendMessage(HXUIOBJ hObj, XUIMessage *pMessage);` |
| `XuiSetMessageFilter` | `0x3A6` / `934` | `xuibase.h:584` | `PFN_MESSAGE_FILTER APIENTRY XuiSetMessageFilter(PFN_MESSAGE_FILTER pfnFilter);` |

#### Tipos auxiliares requeridos (`xuibase.h:471-493`)

```c
typedef HRESULT (APIENTRY *PFN_OBJECT_PROC)(HXUIOBJ hObj, XUIMessage *pMessage, void *pvThis);
typedef HRESULT (APIENTRY *PFN_CREATEINST)(HXUIOBJ hObj, void **ppvObj);
typedef HRESULT (APIENTRY *PFN_DESTROYINST)(void *pvObj);
typedef HRESULT (APIENTRY *PFN_MESSAGE_FILTER)(HXUIOBJ hObj, XUIMessage *pMessage);

struct XUIObjectMethods
{
    PFN_OBJECT_PROC ObjectProc;
    PFN_CREATEINST  CreateInstance;
    PFN_DESTROYINST DestroyInstance;
};

struct XUIClass
{
    DWORD cbSize;
    LPCWSTR szClassName;
    LPCWSTR szBaseClassName;
    LPCWSTR szClassDetails;
    XUIObjectMethods Methods;
    const XUIElementPropDef *pPropDefs;
    DWORD dwPropDefCount;
    BOOL bExtensionClass;
};
```

#### Exportaciones auxiliares de `xam.xex` útiles para insertar filas y navegar escenas (verificadas en `xam_table.inc`)

| Función | Ordinal `xam.xex` (hex / dec) | Uso habitual |
|---|---|---|
| `XuiBubbleMessage` | `0x322` / `802` | Propagar notificaciones hacia los padres |
| `XuiCreateObject` | `0x325` / `805` | Instanciar un `XuiButton` o clase propia registrada |
| `XuiDestroyObject` | `0x326` / `806` | Limpiar objetos si falla la inserción |
| `XuiElementGetFirstChild` | `0x32B` / `811` | Recorrer hijos de una pestaña |
| `XuiElementGetId` | `0x32E` / `814` | Leer el `Id` (`LPCWSTR`) de un elemento |
| `XuiElementGetNext` | `0x330` / `816` | Avanzar al hermano siguiente |
| `XuiElementGetParent` | `0x331` / `817` | Subir al ancestro (`HUDScene` con `OpenType`) |
| `XuiSceneNavigateForward` | `0x35A` / `858` | Abrir una escena/panel propio encima de la Guía |
| `XuiBroadcastMessage` | `0x377` / `887` | Enviar `XM_SKIN_CHANGED` tras crear controles |
| `XuiControlGetVisual` | `0x395` / `917` | Verificar que el visual aplicado cargó correctamente |
| `XuiControlGetNavigation` | `0x396` / `918` | Verificar que `NavUp`/`NavDown` resolvieron al control esperado |

---

## 4. Explicaciones públicas de cómo Aurora y otros plugins añaden filas a la Guía en 17559

### 4.1 Cómo lo hace Aurora («Aurora Home», «System Link», «File Browser»)

- **Código cerrado:** Aurora (equipo Phoenix) no tiene código fuente público, por lo que sus detalles internos exactos (qué ordinales exactos desvía o cómo inserta sus controles) están **sin confirmar** a nivel de código fuente.
- **Arquitectura públicamente conocida:**
  - Aurora carga un plugin residente en memoria (**`Nova.xex`**, sucesor del antiguo Freestyle Plugin) que permanece activo en segundo plano durante los juegos y proporciona las funciones integradas en la Guía (entradas en la pestaña Inicio, barra de temperaturas, System Link, WebUI, capturas).
  - Por su parte, **DashLaunch** (`launch.ini`, clave `default = Hdd1:\Aurora\Aurora.xex`) se encarga de que la acción de volver al inicio del dashboard regrese a Aurora.
  - En la captura de la pestaña Inicio se aprecia que Aurora ocupa los 3 primeros puestos (*Aurora Home*, *System Link*, *File Browser*) dejando *Abrir la bandeja* debajo y el panel de temperaturas en la parte inferior.

### 4.2 Patrón documentado públicamente para añadir filas en 17559 sin romper otros plugins

La explicación pública más detallada y específica para **kernel 17559** es la guía del repositorio **`sergiolimasks/xbox360-guia-item-com-reserva`** (extraída del plugin `cor360` y probada junto a `xbGuard` y otros plugins en 17559):

1. **Hook a `XuiSceneCreate` (ord. `0x357` / 855):**
   - Se instala pronto tras el arranque (~10 s, antes de que el usuario abra la Guía por primera vez, ya que la Guía se crea una vez y permanece residente).
   - Siempre se llama primero a la `XuiSceneCreate` original y se devuelve su `HRESULT` sin alterarlo; si la inserción falla, se deshace todo para no colgar `hud.xex`.
   - Para convivir con otros plugins que también desvían `XuiSceneCreate` (p. ej. `xbGuard`, `radio360`), se encadena al trampolín y se evita pisar un parcheo concurrente (vaciando caché de instrucciones con `__dcbst` / `KeFlushCacheRange` / `__isync`).
2. **Detección de escena y reserva (*fallback*):**
   - Se inspecciona el nombre base de `szScenePath` (tras `/`, `\` o `#`): p. ej. `HomeTabSigned` (pestaña Inicio) o `Options.xur` (Configuración › Preferencias). Para Blue360, además o en su lugar, se puede apuntar a la escena de la pestaña Multimedia una vez confirmado su nombre de `.xur`.
   - En lugar de asumir un número fijo de filas, se recorren los hijos visibles de la pestaña para localizar el último botón visible (`LastShown`) y el límite superior del primer elemento inferior (`FreeLimit`, como la barra de temperaturas o el separador), comprobando si cabe una fila más (~28 px).
3. **Creación del ítem con aspecto nativo:**
   - Se registra una clase propia con `XuiRegisterClass` (`szBaseClassName = XUI_CLASS_SCENE`, con `CreateInstance`, `DestroyInstance` y `ObjectProc`).
   - Se instancia un panel de esa clase (`XuiCreateObject`) y dentro se añade un `XuiButton` (`XuiElementAddChild`).
   - Se copia la propiedad `Visual` del último botón nativo de la pestaña (o `XuiButtonGuide` como respaldo) para que adopte automáticamente el tema visual de la Guía.
4. **Enlace de navegación del mando y recolocación dinámica:**
   - Se actualiza `NavDown` del botón inmediatamente superior para que apunte al nuevo botón (`NombrePanel\NombreBoton`) y `NavUp` del nuevo botón hacia el superior (`..\IdSuperior`), validando con `XuiControlGetNavigation` y restaurando el `NavDown` original si falla.
   - Se usa un `XM_TIMER` periódico (p. ej. 500 ms) porque la Guía muestra u oculta botones dinámicamente (al iniciar/cerrar sesión o cargar otros plugins), recolocando u ocultando la fila según el espacio disponible.
5. **Abrir un panel propio sobre la Guía:**
   - Al recibir `XM_NOTIFY` con `XN_PRESS` en `ObjectProc`, se sube por la cadena de padres (`XuiElementGetParent`) hasta el ancestro que posee la propiedad `OpenType` (en la pestaña Inicio es el `HUDScene` de `GuideMain.xur`; en Preferencias es la propia página) y se llama a `XuiSceneNavigateForward` (ord. `0x35A` / 858) para navegar hacia una escena XUI propia (que puede replicar el diseño de la pestaña Multimedia con lista + barra de 6 botones).
6. **Salvaguarda anti-bootloop:**
   - Antes de inyectar en la Guía por primera vez en el arranque, se escribe un archivo bandera (p. ej. `GUIA.FLAG`) y se borra tras ~10 s de funcionamiento estable. Si en el siguiente arranque el archivo sigue ahí, el plugin asume que un cuelgue ocurrió durante la inyección y desactiva el hook hasta intervención manual.

### 4.3 Otros enfoques públicos observados en la comunidad

- **Reetiquetado de botón existente (`btnMCX`):** interceptar `XuiSceneCreate` y `XuiSendMessage`, localizar `btnMCX` con `XuiElementGetChildById`, cambiar su texto y capturar su `XM_NOTIFY` / `XN_PRESS` (técnica descrita en `docs/MUSICA.md` como la usada por `Tupapa2712/bt360`, proyecto sin licencia del cual no debe copiarse código). Es más simple que enlazar `NavUp`/`NavDown`, pero reemplaza una entrada nativa (Windows Media Center) y no añade una fila nueva.
- **Inserción de fila en la pestaña Media:** técnica usada por `TimeoutTim/usb-audio-x360` (licencia GPL-3.0; no copiar código a Blue360).
- **Hook a `XuiRegisterClass` (Se7enSins):** enfoque clásico documentado en foros donde el plugin intercepta `XuiRegisterClass` para registrar una subclase propia sobre `GuideMain` (con `XUI_ON_XM_INIT` y `XUI_ON_XM_NOTIFY_PRESS`) y manejar botones añadidos a la escena.

### 4.4 Enlaces de referencia pública

- **Guía paso a paso de inserción de ítems en la Guía en kernel 17559 (técnica de `cor360`):**
  https://github.com/sergiolimasks/xbox360-guia-item-com-reserva/blob/main/README.md
- **Tabla pública de ordinales de `xam.xex` (Xenia Canary, BSD-3-Clause):**
  https://github.com/xenia-canary/xenia-canary/blob/canary_experimental/src/xenia/kernel/xam/xam_table.inc
- **Foros de la escena Xbox 360 (tutoriales de XUI, `hud.xex`, Aurora y plugins):**
  - Se7enSins (Xbox 360 Modding Tutorials): https://www.se7ensins.com/forums/forums/xbox-360-modding-tutorials.43/
  - RealModScene (hogar oficial de Aurora / Phoenix): https://www.realmodscene.com/
