# Lista de evidencias que deben capturarse durante el laboratorio

No insertar capturas simuladas. Guardar evidencia real con fecha y contexto visible.

1. Repositorio GitHub con estructura del proyecto.
2. Ejecución exitosa de Gitleaks.
3. Ejecución exitosa de Checkov.
4. Ejecución exitosa de Trivy para ambas imágenes.
5. Workflow completo de GitHub Actions.
6. Stack CloudFormation en `CREATE_COMPLETE`.
7. ALB con dos targets healthy.
8. Frontend accesible mediante DNS del ALB.
9. `GET /health` responde HTTP 200.
10. `POST /api/v1/auth/login` con credenciales válidas entrega token.
11. `GET /api/v1/liquidaciones` sin token responde HTTP 401.
12. `GET /api/v1/liquidaciones` con token responde HTTP 200.
13. Prueba de failover: retirar/detener una instancia y demostrar respuesta continua.
14. Prueba de acceso directo a la IP de EC2 bloqueada.
15. Prueba de permisos IAM denegados para acciones destructivas.
16. Eventos CloudTrail de CloudFormation, SSM y cambios de estado.

Registrar hora, comando, resultado esperado, resultado obtenido y captura asociada.
