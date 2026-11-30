---
description: "Paso 2 - monta el vídeo por bloques y abre el editor local de selección de tomas"
argument-hint: "<video> [bloque]"
---

Montaje de: **$ARGUMENTS**

Invoca la skill `montaje-tomas` y sigue su procedimiento. Si no hay proyecto
o no hay `CLASIFICACION.md`, **no la mandes atrás**: sigue «Entrar sin el paso 1»
de la skill. Si el material no es vídeo hablado (un clip sin voz, una
animación), pregúntale qué quiere hacer con él (`CLAUDE.md` § 1, «Se entra
por cualquier paso»). Empieza por una prueba corta, verifícala
con `verificar-cortes.py` y ábresela; después prepara los EDL de cada bloque y
lanza el editor (`http://localhost:8765`) explicando qué puede hacer en él.
