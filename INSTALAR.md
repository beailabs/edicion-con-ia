# INSTALAR — instrucciones para Claude Code

> **Para la persona:** no tienes que leer esto. Abre Claude Code (en una
> terminal o en la de VS Code, en cualquier carpeta) y pega:
>
> ```
> Instala este repo siguiendo su INSTALAR.md: https://github.com/beailabs/edicion-con-ia
> ```
>
> Claude lo hace todo y te pregunta solo lo necesario. **No te pedirá ninguna
> contraseña ni permisos de administrador**: todo se instala dentro de una
> carpeta, y para desinstalarlo basta con borrarla.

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

## 2. Elegir la carpeta

Pregunta dónde lo quiere; recomienda `~/edicion` (en Windows es
`C:\Users\<usuario>\edicion`; en WSL, dentro de Linux, **no** en `/mnt/c`).
Si ya existe y tiene este repo (`INSTALAR.md` dentro), entra y ve al paso 4.

## 3. Descargar el repo

- **Si `git` funciona** (`git --version` responde sin abrir nada):
  ```bash
  git clone <URL> ~/edicion && cd ~/edicion
  ```
- **Si no**, o en un **Mac sin las herramientas de desarrollador**
  (`xcode-select -p` falla: ahí `git` abriría una ventana de instalación),
  descarga el ZIP, que no necesita nada:
  ```bash
  curl -L -o ~/edicion.zip <URL>/archive/refs/heads/main.zip
  cd ~ && tar -xf edicion.zip && mv edicion-con-ia-main edicion && rm edicion.zip && cd ~/edicion
  ```
  (`tar -xf` abre ZIP en Mac, Linux y Windows 10+.)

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

Las skills y los comandos del repo (`/empezar`, `/clasificar`…) solo se cargan
cuando Claude Code se abre **dentro** de la carpeta. Para no hacerla esperar:

1. Lee `CLAUDE.md` y `.claude/skills/configurar-marca/SKILL.md` de la carpeta.
2. Haz el onboarding tal cual dice esa skill (marca, proceso, prueba visual).
   Desde aquí, cada comando empieza con `source ~/edicion/herramientas/entorno.sh`.

## 7. Cerrar

Resúmele en pocas líneas:
- dónde está instalado y en qué sistema; que no se ha tocado nada fuera de la
  carpeta (más la caché del modelo y del navegador);
- que está configurado con su marca (o qué faltó);
- **cómo se usa a partir de ahora**: abrir Claude Code en la carpeta
  (`cd ~/edicion && claude`, o abrir la carpeta en VS Code) y escribir
  `/clasificar <carpeta de brutos>` para el primer vídeo;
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
