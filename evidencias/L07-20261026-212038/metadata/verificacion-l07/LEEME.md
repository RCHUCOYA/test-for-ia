# Verificaciones de L07 fuera del navegador (26/10/2026, America/Lima)

| Archivo | Qué prueba |
|---|---|
| `bug002-antes-pytest.txt` / `bug002-despues-pytest.txt` | `tests/integration/test_admin_materiales.py` sobre PostgreSQL aislado antes (3 de 7 fallan con el `TypeError`) y después de la corrección |
| `bug001-antes-curl.txt` / `bug001-despues-curl.txt` | `e2e/visual/verificar-redireccion.sh`: build de producción y `curl` a `/dashboard`. El «antes» se tomó sobre `74bdb4a` sin la corrección; el «después», sobre el mismo commit con la corrección en el árbol de trabajo, confirmada después como `922dc2d` |
| `bug003-antes-desborde.json` / `bug003-despues-desborde.json` | `e2e/visual/medir-desborde.cjs`: 9 anchos × 3 vistas (antes 25/27, después 27/27); capturas a 768 px |
| `bug005-axe-portada.txt` | axe con desplazamiento completo y `prefers-reduced-motion`, más prueba de mutación con el color antiguo |
| `backend-pytest-completo.txt`, `backend-verify-database.txt` | Backend `ccdad78`: 575 aprobadas con integración; migraciones en BD vacía |
| `e2e-*.log`, `e2e-a11y*.json`, `frontend-smoke-production.txt` | Suites E2E existentes sobre el código corregido: roles 9/9, guardian 2/2, 36 vistas sin infracciones, 198/198 interactivas, *smoke* de producción |
