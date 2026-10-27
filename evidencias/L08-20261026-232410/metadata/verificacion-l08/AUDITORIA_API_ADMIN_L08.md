# Auditoría de la API como administrador (L08)

Backend `prep/l08` (`c7a6db6`), PostgreSQL 17 aislado (BD nueva de la CI local), datos sintéticos y embeddings deterministas. 
Prueba: `tests/integration/test_admin_api_audit.py`.

- Operaciones de administración en el inventario efectivo: **45**; con caso válido: **45**; sin caso: ninguna.
- Llamadas: **158**; resultados inesperados: **0**; respuestas 5xx: 0.
- Códigos recibidos: 200×30, 201×9, 202×1, 204×9, 401×45, 403×45, 404×8, 409×2, 422×9. Los 401/403/404/409/422 son negativos esperados, no defectos.
- Detectó BUG-L08-001 a 004 (corregidos). La mutación que reintroduce BUG-L06-002 la hace fallar.

| # | Método | Ruta | Rol | Caso | Tipo | Parámetros | Esperado | Recibido | ms | Resultado |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GET | `/api/v1/admin/actividad/logs` | admin | válido | — | page, page_size | 200 | 200 | 6.5 | OK |
| 2 | GET | `/api/v1/admin/auditoria/logs` | admin | válido | — | page, page_size | 200 | 200 | 6.2 | OK |
| 3 | GET | `/api/v1/admin/auditoria/historial` | admin | válido | — | — | 200 | 200 | 4.4 | OK |
| 4 | GET | `/api/v1/admin/metricas` | admin | válido | — | — | 200 | 200 | 8.7 | OK |
| 5 | GET | `/api/v1/admin/metricas/latencia` | admin | válido | — | period | 200 | 200 | 5.9 | OK |
| 6 | GET | `/api/v1/admin/metricas/vistas-activas` | admin | válido | — | — | 200 | 200 | 3.8 | OK |
| 7 | GET | `/api/v1/admin/faqs` | admin | válido | — | include_inactive | 200 | 200 | 5.6 | OK |
| 8 | GET | `/api/v1/admin/plantillas-email` | admin | válido | — | include_inactive | 200 | 200 | 5.9 | OK |
| 9 | GET | `/api/v1/kb/documentos` | admin | válido | — | — | 200 | 200 | 3.7 | OK |
| 10 | GET | `/api/v1/kb/stats` | admin | válido | — | — | 200 | 200 | 6.2 | OK |
| 11 | GET | `/api/v1/representantes` | admin | válido | — | estado | 200 | 200 | 3.2 | OK |
| 12 | GET | `/api/v1/admin/actividad/logs` | admin | negativo: paginación inválida | — | page | 422 | 422 | 1.8 | OK |
| 13 | POST | `/api/v1/admin/auditoria/ejecutar` | admin | válido | — | — | 200 | 200 | 6.4 | OK |
| 14 | GET | `/api/v1/admin/auditoria/casos-hil` | admin | válido | — | — | 200 | 200 | 16.0 | OK |
| 15 | PUT | `/api/v1/admin/auditoria/casos-hil/{case_id}` | admin | negativo: acción inválida | json | case_id | 422 | 422 | 2.9 | OK |
| 16 | PUT | `/api/v1/admin/auditoria/casos-hil/{case_id}` | admin | negativo: caso inexistente | json | case_id | 404 | 404 | 4.5 | OK |
| 17 | PUT | `/api/v1/admin/auditoria/casos-hil/{case_id}` | admin | válido | json | case_id | 200 | 200 | 10.1 | OK |
| 18 | GET | `/api/v1/admin/feedback/recomendaciones` | admin | válido | — | page, page_size | 200 | 200 | 5.0 | OK |
| 19 | PATCH | `/api/v1/admin/feedback/recomendaciones/{feedback_id}/revisar` | admin | negativo: estado inválido | json | feedback_id | 422 | 422 | 3.0 | OK |
| 20 | PATCH | `/api/v1/admin/feedback/recomendaciones/{feedback_id}/revisar` | admin | válido | json | feedback_id | 200 | 200 | 6.6 | OK |
| 21 | GET | `/api/v1/admin/configuracion` | admin | válido | — | — | 200 | 200 | 6.2 | OK |
| 22 | PUT | `/api/v1/admin/configuracion/{key}` | admin | válido | json | key | 200 | 200 | 6.3 | OK |
| 23 | PUT | `/api/v1/admin/configuracion/{key}` | admin | negativo: sin valor | json | key | 422 | 422 | 3.3 | OK |
| 24 | POST | `/api/v1/admin/faqs` | admin | negativo: categoría inválida | json | — | 422 | 422 | 2.3 | OK |
| 25 | POST | `/api/v1/admin/faqs` | admin | válido | json | — | 201 | 201 | 5.4 | OK |
| 26 | PUT | `/api/v1/admin/faqs/{faq_id}` | admin | válido | json | faq_id | 200 | 200 | 4.9 | OK |
| 27 | PUT | `/api/v1/admin/faqs/{faq_id}` | admin | negativo: inexistente | json | faq_id | 404 | 404 | 2.9 | OK |
| 28 | DELETE | `/api/v1/admin/faqs/{faq_id}` | admin | válido | — | faq_id | 204 | 204 | 3.8 | OK |
| 29 | POST | `/api/v1/admin/plantillas-email` | admin | negativo: tipo inválido | json | — | 422 | 422 | 2.8 | OK |
| 30 | POST | `/api/v1/admin/plantillas-email` | admin | válido | json | — | 201 | 201 | 5.2 | OK |
| 31 | PUT | `/api/v1/admin/plantillas-email/{template_id}` | admin | válido | json | template_id | 200 | 200 | 5.1 | OK |
| 32 | DELETE | `/api/v1/admin/plantillas-email/{template_id}` | admin | válido | — | template_id | 204 | 204 | 3.2 | OK |
| 33 | DELETE | `/api/v1/admin/plantillas-email/{template_id}` | admin | negativo: ya borrada | — | template_id | 404 | 404 | 1.9 | OK |
| 34 | POST | `/api/v1/admin/carreras` | admin | negativo: sin pesos | json | — | 422 | 422 | 2.7 | OK |
| 35 | POST | `/api/v1/admin/carreras` | admin | válido | json | — | 201 | 201 | 20.8 | OK |
| 36 | PUT | `/api/v1/admin/carreras/{career_id}` | admin | válido | json | career_id | 200 | 200 | 15.8 | OK |
| 37 | PUT | `/api/v1/admin/carreras/{career_id}` | admin | negativo: inexistente | json | career_id | 404 | 404 | 3.1 | OK |
| 38 | GET | `/api/v1/admin/carreras/{career_id}/recursos` | admin | válido | — | career_id | 200 | 200 | 4.0 | OK |
| 39 | POST | `/api/v1/admin/carreras/{career_id}/recursos` | admin | válido | json | career_id | 201 | 201 | 5.7 | OK |
| 40 | PUT | `/api/v1/admin/carreras/recursos/{resource_id}` | admin | válido | json | resource_id | 200 | 200 | 5.0 | OK |
| 41 | DELETE | `/api/v1/admin/carreras/recursos/{resource_id}` | admin | válido | — | resource_id | 204 | 204 | 4.0 | OK |
| 42 | DELETE | `/api/v1/admin/carreras/recursos/{resource_id}` | admin | negativo: inexistente | — | resource_id | 404 | 404 | 2.1 | OK |
| 43 | GET | `/api/v1/admin/carreras/{career_id}/empleadores` | admin | válido | — | career_id | 200 | 200 | 2.8 | OK |
| 44 | POST | `/api/v1/admin/carreras/{career_id}/empleadores` | admin | válido | json | career_id | 201 | 201 | 6.2 | OK |
| 45 | PUT | `/api/v1/admin/carreras/empleadores/{employer_id}` | admin | válido | json | employer_id | 200 | 200 | 5.4 | OK |
| 46 | DELETE | `/api/v1/admin/carreras/empleadores/{employer_id}` | admin | válido | — | employer_id | 204 | 204 | 3.6 | OK |
| 47 | DELETE | `/api/v1/admin/carreras/empleadores/{employer_id}` | admin | negativo: inexistente | — | employer_id | 404 | 404 | 2.5 | OK |
| 48 | GET | `/api/v1/admin/carreras/{career_id}/salarios` | admin | válido | — | career_id | 200 | 200 | 3.8 | OK |
| 49 | POST | `/api/v1/admin/carreras/{career_id}/salarios` | admin | válido | json | career_id | 201 | 201 | 4.8 | OK |
| 50 | PUT | `/api/v1/admin/carreras/salarios/{salary_id}` | admin | válido | json | salary_id | 200 | 200 | 4.6 | OK |
| 51 | DELETE | `/api/v1/admin/carreras/salarios/{salary_id}` | admin | válido | — | salary_id | 204 | 204 | 4.1 | OK |
| 52 | DELETE | `/api/v1/admin/carreras/salarios/{salary_id}` | admin | negativo: inexistente | — | salary_id | 404 | 404 | 3.1 | OK |
| 53 | DELETE | `/api/v1/admin/carreras/{career_id}` | admin | válido | — | career_id | 204 | 204 | 10.4 | OK |
| 54 | POST | `/api/v1/admin/materiales` | admin | válido | multipart | — | 201 | 201 | 690.5 | OK |
| 55 | POST | `/api/v1/admin/materiales` | admin | negativo: duplicado | multipart | — | 409 | 409 | 5.7 | OK |
| 56 | POST | `/api/v1/admin/materiales` | admin | negativo: tipo no admitido | multipart | — | 422 | 422 | 4.3 | OK |
| 57 | POST | `/api/v1/kb/documentos` | admin | válido | multipart | — | 201 | 201 | 11.2 | OK |
| 58 | PUT | `/api/v1/kb/documentos/{doc_id}` | admin | válido | multipart | doc_id | 200 | 200 | 14.8 | OK |
| 59 | POST | `/api/v1/kb/documentos/{doc_id}/procesar` | admin | negativo: ya procesado | — | doc_id | 409 | 409 | 4.0 | OK |
| 60 | POST | `/api/v1/kb/documentos` | admin | válido | multipart | — | 201 | 201 | 31.8 | OK |
| 61 | POST | `/api/v1/kb/documentos/{doc_id}/procesar` | admin | válido | — | doc_id | 202 | 202 | 10.4 | OK |
| 62 | POST | `/api/v1/kb/documentos/{doc_id}/procesar` | admin | negativo: inexistente | — | doc_id | 404 | 404 | 2.4 | OK |
| 63 | DELETE | `/api/v1/kb/documentos/{doc_id}` | admin | válido | — | doc_id | 204 | 204 | 5.7 | OK |
| 64 | DELETE | `/api/v1/kb/documentos/{doc_id}` | admin | válido | — | doc_id | 204 | 204 | 5.1 | OK |
| 65 | DELETE | `/api/v1/kb/documentos/{doc_id}` | admin | válido | — | doc_id | 204 | 204 | 4.4 | OK |
| 66 | PUT | `/api/v1/representantes/{consent_id}` | admin | negativo: verificar sin método | json | consent_id | 422 | 422 | 3.7 | OK |
| 67 | PUT | `/api/v1/representantes/{consent_id}` | admin | válido | json | consent_id | 200 | 200 | 4.8 | OK |
| 68 | PUT | `/api/v1/representantes/{consent_id}` | admin | válido | json | consent_id | 200 | 200 | 4.6 | OK |
| 69 | DELETE | `/api/v1/admin/carreras/empleadores/{employer_id}` | anónimo | negativo: sin sesión | json | employer_id | 401 | 401 | 0.9 | OK |
| 70 | DELETE | `/api/v1/admin/carreras/empleadores/{employer_id}` | estudiante | negativo: estudiante | json | employer_id | 403 | 403 | 2.1 | OK |
| 71 | DELETE | `/api/v1/admin/carreras/recursos/{resource_id}` | anónimo | negativo: sin sesión | json | resource_id | 401 | 401 | 0.8 | OK |
| 72 | DELETE | `/api/v1/admin/carreras/recursos/{resource_id}` | estudiante | negativo: estudiante | json | resource_id | 403 | 403 | 1.7 | OK |
| 73 | DELETE | `/api/v1/admin/carreras/salarios/{salary_id}` | anónimo | negativo: sin sesión | json | salary_id | 401 | 401 | 1.4 | OK |
| 74 | DELETE | `/api/v1/admin/carreras/salarios/{salary_id}` | estudiante | negativo: estudiante | json | salary_id | 403 | 403 | 2.1 | OK |
| 75 | DELETE | `/api/v1/admin/carreras/{career_id}` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 0.7 | OK |
| 76 | DELETE | `/api/v1/admin/carreras/{career_id}` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 1.5 | OK |
| 77 | DELETE | `/api/v1/admin/faqs/{faq_id}` | anónimo | negativo: sin sesión | json | faq_id | 401 | 401 | 0.8 | OK |
| 78 | DELETE | `/api/v1/admin/faqs/{faq_id}` | estudiante | negativo: estudiante | json | faq_id | 403 | 403 | 1.7 | OK |
| 79 | DELETE | `/api/v1/admin/plantillas-email/{template_id}` | anónimo | negativo: sin sesión | json | template_id | 401 | 401 | 0.9 | OK |
| 80 | DELETE | `/api/v1/admin/plantillas-email/{template_id}` | estudiante | negativo: estudiante | json | template_id | 403 | 403 | 2.6 | OK |
| 81 | DELETE | `/api/v1/kb/documentos/{doc_id}` | anónimo | negativo: sin sesión | json | doc_id | 401 | 401 | 1.2 | OK |
| 82 | DELETE | `/api/v1/kb/documentos/{doc_id}` | estudiante | negativo: estudiante | json | doc_id | 403 | 403 | 2.2 | OK |
| 83 | GET | `/api/v1/admin/actividad/logs` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.9 | OK |
| 84 | GET | `/api/v1/admin/actividad/logs` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.9 | OK |
| 85 | GET | `/api/v1/admin/auditoria/casos-hil` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.9 | OK |
| 86 | GET | `/api/v1/admin/auditoria/casos-hil` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.2 | OK |
| 87 | GET | `/api/v1/admin/auditoria/historial` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 88 | GET | `/api/v1/admin/auditoria/historial` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.8 | OK |
| 89 | GET | `/api/v1/admin/auditoria/logs` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.1 | OK |
| 90 | GET | `/api/v1/admin/auditoria/logs` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.0 | OK |
| 91 | GET | `/api/v1/admin/carreras/{career_id}/empleadores` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 0.7 | OK |
| 92 | GET | `/api/v1/admin/carreras/{career_id}/empleadores` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 1.5 | OK |
| 93 | GET | `/api/v1/admin/carreras/{career_id}/recursos` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 0.7 | OK |
| 94 | GET | `/api/v1/admin/carreras/{career_id}/recursos` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 1.6 | OK |
| 95 | GET | `/api/v1/admin/carreras/{career_id}/salarios` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 0.8 | OK |
| 96 | GET | `/api/v1/admin/carreras/{career_id}/salarios` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 2.4 | OK |
| 97 | GET | `/api/v1/admin/configuracion` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 98 | GET | `/api/v1/admin/configuracion` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.6 | OK |
| 99 | GET | `/api/v1/admin/faqs` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 100 | GET | `/api/v1/admin/faqs` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.0 | OK |
| 101 | GET | `/api/v1/admin/feedback/recomendaciones` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.4 | OK |
| 102 | GET | `/api/v1/admin/feedback/recomendaciones` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.9 | OK |
| 103 | GET | `/api/v1/admin/metricas` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 104 | GET | `/api/v1/admin/metricas` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.0 | OK |
| 105 | GET | `/api/v1/admin/metricas/latencia` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.9 | OK |
| 106 | GET | `/api/v1/admin/metricas/latencia` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.4 | OK |
| 107 | GET | `/api/v1/admin/metricas/vistas-activas` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 108 | GET | `/api/v1/admin/metricas/vistas-activas` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.6 | OK |
| 109 | GET | `/api/v1/admin/plantillas-email` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.7 | OK |
| 110 | GET | `/api/v1/admin/plantillas-email` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.6 | OK |
| 111 | GET | `/api/v1/kb/documentos` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 112 | GET | `/api/v1/kb/documentos` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.3 | OK |
| 113 | GET | `/api/v1/kb/stats` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.9 | OK |
| 114 | GET | `/api/v1/kb/stats` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.9 | OK |
| 115 | GET | `/api/v1/representantes` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.8 | OK |
| 116 | GET | `/api/v1/representantes` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.8 | OK |
| 117 | PATCH | `/api/v1/admin/feedback/recomendaciones/{feedback_id}/revisar` | anónimo | negativo: sin sesión | json | feedback_id | 401 | 401 | 1.2 | OK |
| 118 | PATCH | `/api/v1/admin/feedback/recomendaciones/{feedback_id}/revisar` | estudiante | negativo: estudiante | json | feedback_id | 403 | 403 | 2.9 | OK |
| 119 | POST | `/api/v1/admin/auditoria/ejecutar` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.9 | OK |
| 120 | POST | `/api/v1/admin/auditoria/ejecutar` | estudiante | negativo: estudiante | json | — | 403 | 403 | 1.6 | OK |
| 121 | POST | `/api/v1/admin/carreras` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.1 | OK |
| 122 | POST | `/api/v1/admin/carreras` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.5 | OK |
| 123 | POST | `/api/v1/admin/carreras/{career_id}/empleadores` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 1.6 | OK |
| 124 | POST | `/api/v1/admin/carreras/{career_id}/empleadores` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 2.6 | OK |
| 125 | POST | `/api/v1/admin/carreras/{career_id}/recursos` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 1.2 | OK |
| 126 | POST | `/api/v1/admin/carreras/{career_id}/recursos` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 2.6 | OK |
| 127 | POST | `/api/v1/admin/carreras/{career_id}/salarios` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 1.5 | OK |
| 128 | POST | `/api/v1/admin/carreras/{career_id}/salarios` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 2.6 | OK |
| 129 | POST | `/api/v1/admin/faqs` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.2 | OK |
| 130 | POST | `/api/v1/admin/faqs` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.4 | OK |
| 131 | POST | `/api/v1/admin/materiales` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.1 | OK |
| 132 | POST | `/api/v1/admin/materiales` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.0 | OK |
| 133 | POST | `/api/v1/admin/plantillas-email` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 1.1 | OK |
| 134 | POST | `/api/v1/admin/plantillas-email` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.0 | OK |
| 135 | POST | `/api/v1/kb/documentos` | anónimo | negativo: sin sesión | json | — | 401 | 401 | 0.7 | OK |
| 136 | POST | `/api/v1/kb/documentos` | estudiante | negativo: estudiante | json | — | 403 | 403 | 2.1 | OK |
| 137 | POST | `/api/v1/kb/documentos/{doc_id}/procesar` | anónimo | negativo: sin sesión | json | doc_id | 401 | 401 | 0.9 | OK |
| 138 | POST | `/api/v1/kb/documentos/{doc_id}/procesar` | estudiante | negativo: estudiante | json | doc_id | 403 | 403 | 2.0 | OK |
| 139 | PUT | `/api/v1/admin/auditoria/casos-hil/{case_id}` | anónimo | negativo: sin sesión | json | case_id | 401 | 401 | 1.1 | OK |
| 140 | PUT | `/api/v1/admin/auditoria/casos-hil/{case_id}` | estudiante | negativo: estudiante | json | case_id | 403 | 403 | 2.2 | OK |
| 141 | PUT | `/api/v1/admin/carreras/empleadores/{employer_id}` | anónimo | negativo: sin sesión | json | employer_id | 401 | 401 | 1.1 | OK |
| 142 | PUT | `/api/v1/admin/carreras/empleadores/{employer_id}` | estudiante | negativo: estudiante | json | employer_id | 403 | 403 | 3.2 | OK |
| 143 | PUT | `/api/v1/admin/carreras/recursos/{resource_id}` | anónimo | negativo: sin sesión | json | resource_id | 401 | 401 | 1.4 | OK |
| 144 | PUT | `/api/v1/admin/carreras/recursos/{resource_id}` | estudiante | negativo: estudiante | json | resource_id | 403 | 403 | 2.4 | OK |
| 145 | PUT | `/api/v1/admin/carreras/salarios/{salary_id}` | anónimo | negativo: sin sesión | json | salary_id | 401 | 401 | 1.5 | OK |
| 146 | PUT | `/api/v1/admin/carreras/salarios/{salary_id}` | estudiante | negativo: estudiante | json | salary_id | 403 | 403 | 3.3 | OK |
| 147 | PUT | `/api/v1/admin/carreras/{career_id}` | anónimo | negativo: sin sesión | json | career_id | 401 | 401 | 1.3 | OK |
| 148 | PUT | `/api/v1/admin/carreras/{career_id}` | estudiante | negativo: estudiante | json | career_id | 403 | 403 | 2.4 | OK |
| 149 | PUT | `/api/v1/admin/configuracion/{key}` | anónimo | negativo: sin sesión | json | key | 401 | 401 | 1.3 | OK |
| 150 | PUT | `/api/v1/admin/configuracion/{key}` | estudiante | negativo: estudiante | json | key | 403 | 403 | 3.2 | OK |
| 151 | PUT | `/api/v1/admin/faqs/{faq_id}` | anónimo | negativo: sin sesión | json | faq_id | 401 | 401 | 1.2 | OK |
| 152 | PUT | `/api/v1/admin/faqs/{faq_id}` | estudiante | negativo: estudiante | json | faq_id | 403 | 403 | 2.7 | OK |
| 153 | PUT | `/api/v1/admin/plantillas-email/{template_id}` | anónimo | negativo: sin sesión | json | template_id | 401 | 401 | 1.5 | OK |
| 154 | PUT | `/api/v1/admin/plantillas-email/{template_id}` | estudiante | negativo: estudiante | json | template_id | 403 | 403 | 2.9 | OK |
| 155 | PUT | `/api/v1/kb/documentos/{doc_id}` | anónimo | negativo: sin sesión | json | doc_id | 401 | 401 | 0.9 | OK |
| 156 | PUT | `/api/v1/kb/documentos/{doc_id}` | estudiante | negativo: estudiante | json | doc_id | 403 | 403 | 1.9 | OK |
| 157 | PUT | `/api/v1/representantes/{consent_id}` | anónimo | negativo: sin sesión | json | consent_id | 401 | 401 | 1.3 | OK |
| 158 | PUT | `/api/v1/representantes/{consent_id}` | estudiante | negativo: estudiante | json | consent_id | 403 | 403 | 2.9 | OK |
