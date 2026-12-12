# FinLogix Austral SpA — Plataforma DevSecOps

Proyecto académico TI3062 (INACAP). Implementación de referencia con AWS CloudFormation, EC2, Docker, ALB, IAM, SSM, S3, CloudTrail y GitHub Actions.

## Arquitectura inicial
- VPC `10.20.0.0/16`, dos subredes públicas en dos AZ.
- ALB público; EC2 en Auto Scaling Group con capacidad fija de 2 instancias.
- Cada EC2 ejecuta dos contenedores: frontend Nginx y backend FastAPI.
- Security Group de aplicación permite 8080/8000 únicamente desde el SG del ALB.
- Secretos obtenidos desde SSM Parameter Store SecureString.
- Bucket S3 privado, cifrado y versionado.
- CloudTrail con entrega de eventos al bucket.
- Pipeline: Gitleaks, Checkov, Trivy; build/push a GHCR y despliegue CloudFormation.

> Laboratorio: esta plantilla usa HTTP en el ALB porque HTTPS requiere un dominio y un certificado ACM válido. Para producción, configurar HTTPS/443 y redirección HTTP→HTTPS antes de publicar el servicio.

## Requisitos
- Cuenta AWS Academy con laboratorio activo y permisos para CloudFormation, EC2, ELB, IAM, SSM, S3 y CloudTrail.
- Región `us-east-1`.
- Git y Docker (para pruebas locales).
- Cuenta GitHub.

## Estructura
- `infra/template.yaml`: infraestructura AWS.
- `backend/`: API FastAPI.
- `frontend/`: sitio estático servido por Nginx.
- `.github/workflows/ci-cd.yml`: pipeline.
- `security/`: configuración y políticas de referencia.

## Preparación de secretos (no subir secretos al repositorio)
En AWS CloudShell o con AWS CLI configurado en el laboratorio:

```bash
aws ssm put-parameter --name /logixpay/admin-username --type SecureString --value "operador" --overwrite
aws ssm put-parameter --name /logixpay/admin-password --type SecureString --value "CAMBIAR_POR_UNA_CLAVE_LARGA_Y_UNICA" --overwrite
aws ssm put-parameter --name /logixpay/jwt-secret --type SecureString --value "$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')" --overwrite
```

No usar los valores de ejemplo en un entorno real. Registrar la clave en un gestor seguro y no en GitHub.

## Publicación de imágenes
El workflow construye `ghcr.io/OWNER/REPO-frontend:latest` y `ghcr.io/OWNER/REPO-backend:latest`.
Después de la primera ejecución, verificar en GitHub Packages que ambas imágenes estén configuradas como **Public** para que las instancias EC2 puedan descargarlas sin credenciales.

## Despliegue
El workflow está preparado para autenticación AWS mediante OIDC. Debe existir previamente un rol IAM confiable para el repositorio GitHub y su ARN debe guardarse como secreto `AWS_ROLE_TO_ASSUME` en GitHub. La cuenta Academy puede restringir la creación de roles OIDC; si ocurre, usar el procedimiento alternativo autorizado por el docente/laboratorio, sin guardar credenciales en el código.

Configurar en GitHub:
- Secret: `AWS_ROLE_TO_ASSUME`
- Variable: `AWS_REGION=us-east-1`
- Variable: `CFN_STACK_NAME=finlogix-devsecops`
- Variable: `SSM_ADMIN_USERNAME_PARAM=/logixpay/admin-username`
- Variable: `SSM_ADMIN_PASSWORD_PARAM=/logixpay/admin-password`
- Variable: `SSM_JWT_SECRET_PARAM=/logixpay/jwt-secret`

En `infra/template.yaml`, los parámetros `FrontendImage` y `BackendImage` deben recibir las imágenes publicadas en GHCR.

## Pruebas locales
Backend:
```bash
cd backend
docker build -t logixpay-api .
docker run --rm -p 8000:8000 \
  -e ADMIN_USERNAME=operador \
  -e ADMIN_PASSWORD='ClaveLocalSoloParaPrueba' \
  -e JWT_SECRET='secreto-local-no-productivo' \
  logixpay-api
curl http://localhost:8000/health
```

Frontend:
```bash
cd frontend
docker build -t logixportal .
docker run --rm -p 8080:8080 logixportal
```

## Limitaciones conocidas del laboratorio
1. HTTP en ALB hasta disponer de dominio/certificado ACM.
2. Dos instancias en subredes públicas aisladas mediante SG; no equivale a una arquitectura privada con NAT.
3. La API utiliza datos demostrativos en memoria; no representa un sistema financiero productivo.
4. CloudTrail registra eventos de administración AWS, pero el acceso a parámetros SSM debe validarse con eventos reales y la configuración de logging disponible.
5. RTO/RPO se deben medir durante pruebas; no se deben declarar como resultados sin evidencia.
