---
description: "Paso 2 - monta el vídeo por bloques y abre el editor local de selección de tomas"
argument-hint: "<video> [bloque]"
---

Montaje de: **$ARGUMENTS**

Invoca la skill `montaje-tomas` y sigue su procedimiento. Necesita
`proyectos/<video>/CLASIFICACION.md` con las decisiones del paso 1; si no
existe, dilo y propón `/clasificar`. Empieza por una prueba corta, verifícala
con `verificar-cortes.py` y ábresela; después prepara los EDL de cada bloque y
lanza el editor (`http://localhost:8765`) explicando qué puede hacer en él.
