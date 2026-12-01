# Convierte a Claude en tu editor de vídeo

**Claude Code convierte tus grabaciones en bruto en un vídeo de YouTube editado
y en reels con subtítulos, gráficos y tu marca.**

Un sistema para editar vídeo hablado **con Claude Code como copiloto**: de la
carpeta de brutos al vídeo largo 16:9 con motion graphics y música, y de ahí
a reels 9:16 con hook, subtítulos y portada. Con tu marca.

Tú grabas y decides. Claude analiza el material, propone, monta, dibuja los
gráficos, verifica cada render y te pregunta en cada punto que es tuyo: qué
tomas quedan, qué va en cada tramo, qué título lleva la portada.

> **Optimizada para grabar con iPhone y editar en Mac.** Las tomas del iPhone
> en HDR (HLG / Dolby Vision) se pasan a color normal con la conversión del
> propio macOS, la misma que al exportar, así que el vídeo sale con el color
> que ves en tu Mac. También funciona con otras cámaras y en Windows o Linux.

## Instalar en un paso

1. **Crea una carpeta vacía en el Escritorio**, por ejemplo `edicion`. Ahí
   se instala todo.
2. **Ábrela en una terminal o en VS Code** (en VS Code: *Archivo → Abrir
   carpeta…* y luego *Terminal → Nueva terminal*; en Windows también vale clic
   derecho dentro de la carpeta → *Abrir en Terminal*).
3. **Abre Claude Code ahí** (escribe `claude`, o la extensión de VS Code con
   la carpeta abierta) y pega:

```
Instala este repo siguiendo su INSTALAR.md: https://github.com/beailabs/edicion-con-ia
```

Claude detecta tu ordenador, descarga el repo **en esa carpeta**, lo instala y
te pregunta por tu marca. Para usarlo después, abre Claude Code siempre en
esa misma carpeta. **Sin contraseñas ni permisos de administrador**: Python, ffmpeg y
Node se instalan dentro de la carpeta del repo, y para desinstalarlo basta con
borrarla. Las instrucciones que sigue Claude están en [`INSTALAR.md`](INSTALAR.md).

Solo necesitas tener [Claude Code](https://claude.com/claude-code) (en Windows,
con Git for Windows, que es lo que pide su instalador).

## El flujo

| | Paso | Comando | Qué sale |
|---|---|---|---|
| 0 | **Marca y proceso** (una vez) | `/empezar` | empieza por cómo se llama tu marca y de qué va; si ya tienes brand book, logo, colores o tipografía, los usa; si no, la crea contigo. Todo queda en `marca/` y `config/` |
| 1 | **Análisis y categorización** | `/clasificar <carpeta>` | `CLASIFICACION.md`: qué se queda, qué es duda, qué sobra, en qué orden, avisos de privacidad |
| 2 | **Montaje con el editor de tomas** | `/montar <video>` | un editor local en el navegador para elegir tomas, cambiar planos y recortar; mp4 por bloque, sin silencios y sin cortes encima de la voz |
| 3 | **Motion graphics, efectos y música** | `/editar <video> <bloque>` | propuesta tramo a tramo → gráficos con tu marca (HyperFrames + GSAP), efectos en cada golpe, música con ducking |
| 4 | **Pasar a reel** | `/reel <video>` | reels 9:16 con la cara centrada, hook, subtítulos, términos y esquemas |
| 5 | **Portada** | `/portada <reel>` | portada 1080×1920 con el título dentro del recorte 3:4 del perfil |

**Puedes empezar por cualquier paso**: pídele un reel, unos gráficos o una
portada con lo que tengas, aunque no hayas pasado por los anteriores. Si el
material no encaja, Claude te pregunta qué quieres hacer (proyecto nuevo,
añadirlo a uno que ya tienes…) en vez de decirte que no se puede. Cada paso se
para donde hay una decisión tuya. Nada se publica ni se sube a ninguna red: el
repo deja los ficheros listos.

## Requisitos

- **Mac con iPhone es la combinación para la que está optimizada.** También
  funciona en Windows y Linux (y Windows con WSL), y con otras cámaras.
- [Claude Code](https://claude.com/claude-code). Nada más: lo demás se instala
  dentro de la carpeta del repo (Python 3.12 con uv si no tienes, ffmpeg y
  Node estáticos dentro de `.venv`).
- Unos **3 GB libres**: el modelo de Whisper (~1,5 GB, en `~/.cache/huggingface`),
  ffmpeg y Node (~300 MB) y el navegador de HyperFrames (en `~/.cache/hyperframes`).
- Todo el sistema trabaja a **30 fps**.
- Color de los vídeos HDR del móvil (iPhone): en Mac los convierte el propio
  macOS, como al exportar, una vez por toma (copia en `cache/sdr/`, que puedes
  borrar cuando acabes el vídeo); `zscale` en Windows y Linux.
- En WSL, guarda los vídeos dentro de Linux (`~/videos`), no en `/mnt/c`.

## Instalación a mano

Si prefieres no pedírselo a Claude: descarga el repo (o **Use this template**
en GitHub) en una carpeta tuya, por ejemplo en el Escritorio, entra en ella y ejecuta `./setup.sh` (Mac, Linux, Git Bash)
o `py herramientas\instalar.py` (PowerShell). Sin Python, instala antes
[uv](https://docs.astral.sh/uv/) (no pide administrador). Después abre Claude
Code en la carpeta y escribe **`/empezar`**.

Para desinstalar: borra la carpeta (y, si quieres el espacio,
`~/.cache/huggingface` y `~/.cache/hyperframes`).

## Cómo está organizado

```
CLAUDE.md          instrucciones para Claude (arranque, flujo, reglas que no se negocian)
.claude/skills/    las 6 skills del flujo, con sus scripts
.claude/commands/  /empezar /marca /clasificar /montar /editar /reel /portada
config/            ajustes.json (lo que leen los scripts) · proceso.md · vocabulario.txt
marca/             tokens.css (colores) · fuentes.css · fonts/ · logo · MARCA.md
reglas/            el criterio: GENERAL · VIDEO-LARGO · REELS · ESQUEMAS
plantillas/        bloque 16:9 · reel 9:16 · hooks · portada
herramientas/      scripts compartidos (transcripción, subtítulos, marca, cámara)
biblioteca/        tu música y tus efectos (no se suben a git)
proyectos/         un vídeo por carpeta (no se sube a git)
cache/sdr/         copias en color normal de tus tomas HDR del iPhone (Mac; se pueden borrar)
```

## Se adapta a ti

- **Empieza neutra**: el estilo por defecto (hook con etiqueta + titular,
  fuentes Archivo e IBM Plex Mono, colores) es de la plantilla, no de nadie.
  En cuanto configuras tu marca, todo sale con la tuya. Claude no busca tu
  marca por su cuenta: usa solo lo que le cuentas y le pasas.
- **Tu marca es una sola fuente de verdad**: los colores viven en
  `marca/tokens.css` y todas las plantillas los leen. Cambia un color con
  `/marca` y se aplica a los proyectos abiertos.
- **Tus reglas crecen**: cuando le dices a Claude "ten en cuenta esto", lo
  archiva con fecha en `reglas/*.md` § Reglas aprendidas. La siguiente vez ya
  lo sabe, aunque cambies de sesión.
- **Tu forma de grabar**: solo cámara, cámara + grabación de pantalla
  (tutoriales, sincronizadas por el audio), iPhone en HDR, vertical u horizontal,
  o clips sueltos (también animaciones sin voz, para un reel o como recurso).

## Principios

- Tu imagen y tu voz no se tocan: ni color, ni normalización, ni reducción de
  ruido. Los gráficos van encima y la música por debajo.
- El metraje nunca pasa por el navegador (le cambia el color): se renderiza
  solo la capa de gráficos con alfa y ffmpeg compone.
- Se mide antes de dibujar (cara, manos, mirada) y se verifica antes de
  entregar (cortes, audio, color, fotogramas negros).

## Créditos

- Gráficos con [HyperFrames](https://github.com/heygen-com/hyperframes) y GSAP.
- Transcripción con [faster-whisper](https://github.com/SYSTRAN/faster-whisper).
- Fuentes incluidas: [Archivo](https://github.com/Omnibus-Type/Archivo) e
  [IBM Plex Mono](https://github.com/IBM/plex), con licencia SIL
  Open Font License (`marca/fonts/LICENSE-*.txt`).

## Quién lo hace

Soy **Beatriz Ruiz**, ingeniera y fundadora de **beailabs**. Trabajo como
consultora técnica de IA: ayudo a empresas y profesionales a sacar partido a
la IA mediante consultoría, implementación de procesos con IA y formación.
Vengo del mundo del producto (QA y Technical Product Manager), así que todo lo
pruebo antes de contarlo.

Esta plantilla es el sistema con el que edito mis propios vídeos. En YouTube
enseño cada semana cómo se usa y cómo trabajo con IA.

- Web: [beailabs.com](https://www.beailabs.com)
- YouTube: [@beailabs_tech](https://www.youtube.com/@beailabs_tech)
- Instagram: [@beailabs](https://www.instagram.com/beailabs/)
- LinkedIn: [Beatriz Ruiz García](https://www.linkedin.com/in/beatriz-ruiz-garcia-4a694518a)
- Blog y newsletter: [blog.beailabs.com](https://blog.beailabs.com/)

## Licencia

[MIT](LICENSE) © beailabs. Úsala, cópiala y adáptala a tu marca.
