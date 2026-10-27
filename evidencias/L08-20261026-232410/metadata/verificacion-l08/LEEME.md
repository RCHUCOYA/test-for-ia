# Verificaciones de L08 fuera de la grabación oficial (26/10/2026, America/Lima)

| Archivo | Qué prueba |
|---|---|
| `bug-l08-00{1,2,4}-antes/despues-pytest.txt`, `bug-l08-003-antes.txt` | Pruebas de integración con PostgreSQL antes (500 / sin id) y después de cada corrección |
| `admin_api_audit.json` | Auditoría de API como administrador (CI local de prep/l08, BD nueva): 45/45 operaciones con caso válido, 158 llamadas, 0 fallos; método, ruta, rol, caso, tipo, parámetros, esperado, recibido, duración, resultado y error por llamada |
| `antes-R8/` | Ejecución de prueba (sin ventana) antes de BUG-L08-005: axe `button-name` crítica en el diálogo de salarios (vídeo, captura y paso) |

CI local equivalente: `../../../L08-integracion/ci-local/` (integración L07) y `../../../L08-integracion/ci-local-prep-l08/` (prep/l08).
