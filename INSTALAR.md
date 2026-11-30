# INSTALAR — instrucciones para Claude Code

> **Para la persona:** no tienes que leer todo esto, solo estos tres pasos.
>
> 1. **Crea una carpeta vacía en el Escritorio**, por ejemplo `edicion`.
>    Ahí se va a instalar todo.
> 2. **Abre esa carpeta** en una terminal o en VS Code:
>    - **VS Code**: *Archivo → Abrir carpeta…*, elige `edicion` y abre la
>      terminal (*Terminal → Nueva terminal*).
>    - **Mac, Terminal**: arrastra la carpeta al icono de Terminal, o clic
>      derecho sobre ella → *Servicios → Nuevo Terminal en la carpeta*.
>    - **Windows**: abre la carpeta en el Explorador, clic derecho en un hueco
>      → *Abrir en Terminal* (o escribe `cmd` en la barra de la ruta).
> 3. **Abre Claude Code ahí** (escribe `claude` en esa terminal, o usa la
>    extensión de VS Code con la carpeta abierta) y pega:
>
> ```
> Instala este repo siguiendo su INSTALAR.md: https://github.com/beailabs/edicion-con-ia
> ```
>
> Claude lo instala **en esa carpeta**, la que tienes abierta, y te pregunta
> solo lo necesario. **No te pedirá ninguna contraseña ni permisos de
> administrador**: todo queda dentro de la carpeta, y para desinstalarlo basta
> con borrarla.

---

**Claude: alguien te ha pedido instalar este repo.** Hazlo de principio a fin,
en este orden. Habla en el idioma de la persona y avisa en una línea de lo
que vas haciendo; lo largo, en segundo plano.

**Regla de oro: nada se instala en el sistema.** Ni Homebrew, ni winget, ni
apt, ni `sudo`, ni nada que pida contraseña o permisos de administrador. Todo
va dentro de la carpeta del repo (y el modelo de Whisper y el navegador de
HyperFrames, en la caché del usuario). Si algún paso pidiera contraseña, para y
busca la alternativa de esta guía.

## 1. Detectar el ordenador

```bash
uname -s 2>/dev/null; echo "$OS"; cat /proc/version 2>/dev/null | head -1
```

- `Darwin` → **Mac**
- `Linux` (y `/proc/version` contiene `microsoft`) → **WSL**; si no, **Linux**
- `MINGW…` / `MSYS…` / `$OS` = `Windows_NT` → **Windows** (tu terminal es Git Bash
  aunque la persona use PowerShell o la de VS Code)

Díselo en una línea.

## 2. La carpeta: la que tiene abierta

**Se instala en la carpeta desde la que se ha abierto Claude Code** (tu
directorio de trabajo, `pwd`), no en otra. No crees `~/edicion` ni ninguna
subcarpeta: la carpeta del repo es esa. Guarda su ruta absoluta:

```bash
pwd; ls -A
```

- **Ya tiene este repo** (`INSTALAR.md` y `setup.sh` dentro) → ve al paso 4.
- **Está vacía** (o solo tiene `.DS_Store`, `desktop.ini` o `.vscode/`) → sigue.
- **No es una carpeta para esto**: es su carpeta de usuario, el Escritorio
  entero, Documentos, Descargas, o tiene ficheros suyos → **no instales**.
  Explícale los tres pasos de arriba (crear una carpeta vacía en el
  Escritorio, por ejemplo `edicion`, abrirla en la terminal o en VS Code y
  abrir Claude Code ahí) y espera a que lo haga.

Avisos antes de seguir (díselos y que decida; no lo muevas tú):
- **En WSL**, si la ruta empieza por `/mnt/c`, va lenta: mejor una carpeta
  dentro de Linux (`~/edicion`).
- Si la ruta está en **OneDrive** (Windows) o el Escritorio se sincroniza con
  **iCloud** (Mac: existe `~/Library/Mobile Documents/com~apple~CloudDocs/Desktop`),
  se intentarán subir a la nube varios GB del entorno y los vídeos. Propón
  una carpeta fuera de la sincronización.

## 3. Descargar el repo en esa carpeta

- **Si `git` funciona** (`git --version` responde sin abrir nada):
  ```bash
  git clone <URL> .
  ```
  (Si falla porque la carpeta no está del todo vacía, por un `.DS_Store` o un
  `.vscode/`: `git init -b main && git remote add origin <URL> && git pull origin main && git branch -u origin/main`.)
- **Si no**, o en un **Mac sin las herramientas de desarrollador**
  (`xcode-select -p` falla: ahí `git` abriría una ventana de instalación),
  descarga el ZIP, que no necesita nada, y vuelca su contenido aquí:
  ```bash
  curl -L -o ../edicion-descarga.zip <URL>/archive/refs/heads/main.zip
  tar -xf ../edicion-descarga.zip -C .. && cp -R ../edicion-con-ia-main/. . \
    && rm -rf ../edicion-con-ia-main ../edicion-descarga.zip
  ```
  (`tar -xf` abre ZIP en Mac, Linux y Windows 10+.)

Comprueba que `INSTALAR.md` y `setup.sh` están en la carpeta (no en una
subcarpeta).

## 4. Python (solo si no hay)

```bash
./herramientas/py -c "import sys; print(sys.version)"
```

Si dice que no hay Python, instala **uv** en la carpeta del usuario (sin
administrador; trae su propio Python):

- Mac / Linux / WSL: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

y repite. El lanzador `herramientas/py` encuentra uv solo.

## 5. Instalar

```bash
./setup.sh
```

En segundo plano (tarda varios minutos la primera vez). Crea `.venv` con
Python 3.12, las dependencias, **ffmpeg y Node propios del repo**, las skills
de HyperFrames, y descarga el modelo de Whisper (~1,5 GB). Comprueba que
termina en «Listo». Si la persona lo prefiere en PowerShell:
`py herramientas\instalar.py` (o `uv run --no-project --python 3.12 herramientas\instalar.py`).

## 6. Configurar la marca y el proceso (en esta misma sesión)

Claude Code ya está abierto en la carpeta, pero las skills y los comandos
del repo (`/empezar`, `/clasificar`…) se cargan al abrir la sesión, y el repo
ha llegado después. Para no hacerla esperar:

1. Lee `CLAUDE.md` y `.claude/skills/configurar-marca/SKILL.md` de la carpeta.
2. Haz el onboarding tal cual dice esa skill (marca, proceso, prueba visual).
   Desde aquí, cada comando empieza con `source <ruta de la carpeta>/herramientas/entorno.sh`.

## 7. Cerrar

Resúmele en pocas líneas:
- dónde está instalado y en qué sistema; que no se ha tocado nada fuera de la
  carpeta (más la caché del modelo y del navegador);
- que está configurado con su marca (o qué faltó);
- **cómo se usa a partir de ahora**: abrir **esa misma carpeta** en la
  terminal o en VS Code, abrir Claude Code ahí (así se cargan los comandos)
  y escribir `/clasificar <carpeta de brutos>` para el primer vídeo. Dile su
  ruta. Si ahora cierra y vuelve a abrir Claude Code en la carpeta, ya tiene
  todos los comandos;
- los comandos: `/clasificar`, `/montar`, `/editar`, `/reel`, `/portada`, `/marca`;
- para desinstalar: borrar la carpeta (y, si quiere el espacio, `~/.cache/huggingface`
  y `~/.cache/hyperframes`).

## Si algo falla

Dile qué falló con el mensaje exacto, qué vas a probar y por qué; nada de
arreglos silenciosos. Los habituales:

| Error | Causa | Qué hacer |
|---|---|---|
| `python` abre la Microsoft Store | alias de Windows sin Python | instalar uv (paso 4) |
| `pip` falla compilando algo | Python demasiado nuevo o viejo | borrar `.venv` y repetir: con uv se crea con 3.12 |
| no descarga ffmpeg | red o antivirus | repetir `./setup.sh`; si persiste, `herramientas/py -m static_ffmpeg -version` para ver el error |
| `npx skills` falla | red | repetir; o `source herramientas/entorno.sh && npx skills add heygen-com/hyperframes` |
| sin navegador para la portada | aún no se ha renderizado nada | se descarga en el primer render de HyperFrames; o usar Chrome/Edge si los tiene |
