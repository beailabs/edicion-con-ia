# marca/

La identidad visual que usan todos los gráficos. **Una sola fuente de verdad**:
los colores no se escriben a mano en ningún proyecto; se cambian aquí y se
copian con `herramientas/py herramientas/aplicar-marca.py <proyecto>`.

| Fichero | Qué es |
|---|---|
| `MARCA.md` | identidad, voz, reglas de marca (lo escribe Claude en el onboarding) |
| `tokens.css` | colores como variables CSS (`--fondo`, `--acento`, …) |
| `fuentes.css` | `@font-face` de las fuentes, apuntando a `assets/fonts/` |
| `fonts/` | los `.woff2`. Incluye Archivo e IBM Plex Mono (SIL Open Font License, ver `LICENSE-*.txt`) |
| `logo.png` o `logo.svg` | tu logo con fondo transparente (lo añades tú) |
| `manual/` | tu brand book o manual de marca, si tienes (no se sube a git) |

Si todavía no existe `MARCA.md`, abre Claude Code en la raíz y escribe `/empezar`.
