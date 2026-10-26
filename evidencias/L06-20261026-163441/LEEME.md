# Ejecución L06-20261026-163441 — DESCARTADA como oficial

Primera ejecución visible de la campaña L06 (26/10/2026 16:34, America/Lima). Resultado: 84 pasos, PASS 78, FAIL 4
(BUG-L06-001 a 004), BLOCKED 0, NOT_RUN 2. Vídeos 14/14 reproducibles, trazas 12/12, 0 secretos restantes.

**Motivo del descarte:** dos actores que esperaban en una página en blanco (03/estudiante y 07/escritorio) tenían vídeos
3,9 s y 14,8 s más cortos que su contexto: Chromium no emite fotogramas hasta el primer pintado, de modo que sus marcas de
tiempo quedaban desplazadas. Se corrigió el recorder (pantalla de espera inicial) y se repitió la campaña:
**ejecución oficial `../L06-20261026-164147/`**, con validación |vídeo − contexto| ≤ 2 s en los 12 actores.

Se conservan los metadatos (`metadata/`), `reportes/resultados.json`, el informe MD y el DOCX como registro. Se eliminaron
vídeos, trazas, capturas y el reporte HTML (sus enlaces apuntaban a esos archivos).
