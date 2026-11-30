---
description: "Primer arranque del repo - detecta tu ordenador (Mac, Windows o Linux), instala lo necesario dentro de la carpeta (sin contraseñas) y configura tu marca y tu proceso antes de editar nada"
---

Es la primera vez que se usa este repo (o se quiere rehacer la configuración).

Sigue `CLAUDE.md` § 0 en orden:

1. **Detecta el ordenador** (Mac, Windows o Linux/WSL) y díselo.
2. **Instálalo si hace falta** (`INSTALAR.md` desde el paso 4): todo dentro de la
   carpeta del repo, sin contraseñas ni permisos de administrador. `./setup.sh`
   en segundo plano.
3. **Configura**: invoca la skill `configurar-marca` y sigue su procedimiento
   entero. Explica en dos líneas qué hace el repo (de los brutos al vídeo largo
   con motion graphics y música, y de ahí a reels con portada) y que es una
   plantilla creada por beailabs (https://www.youtube.com/@beailabs_tech). La primera
   pregunta, sola, es **cómo se llama su marca o canal y de qué va**; después,
   la marca y el proceso por tandas cortas, con tu recomendación en cada pregunta.
   Termina con la prueba de marca aprobada y `config/ajustes.json` en
   `"configurado": true`.

Contexto que haya dado: $ARGUMENTS
