# ITSI: automatización con n8n

Workflows de [n8n](https://n8n.io) que automatizan un gestor de tareas: conectan APIs, PostgreSQL, RabbitMQ y Google Sheets, y clasifican las tareas con IA (Google Gemini).

Proyecto académico de la asignatura ITSI, Máster en Ingeniería Informática, Universidad de Almería.

## Qué incluye

- **Clasificación con IA:** Gemini asigna la prioridad de cada tarea y las urgentes se avisan por correo.
- **Mensajería asíncrona:** productores y consumidores de RabbitMQ hechos en n8n.
- **API con webhook:** un workflow valida la petición, guarda la tarea en PostgreSQL y la publica en la cola.
- **Gestión de errores:** los fallos de los workflows se registran en Google Sheets y se notifican por Gmail.
- **Subflujos reutilizables:** validación de datos y orquestación según el tipo de tarea.

## Arquitectura

```mermaid
flowchart LR
    n8n[n8n] <--> db[(PostgreSQL)]
    n8n <--> mq{{RabbitMQ}}
    n8n --> ext[Gemini, Gmail, Sheets]
    web[web: API Flask] --> db
    web --> mq
    mq -- task_created --> worker
    mq -- task_completed --> notifier
    mq -- tasks_failed --> error_handler
```

Los mensajes que no se pueden procesar pasan a la cola `tasks_failed` mediante un *dead letter exchange*.

## Puesta en marcha

Necesitas Docker y Docker Compose.

```bash
git clone https://github.com/aek676/itsi-2026.git
cd itsi-2026
cp .env.example .env
docker compose up --build -d
```

| Servicio | URL |
| --- | --- |
| n8n | http://localhost:5678 |
| API | http://localhost:5001/tasks |
| RabbitMQ | http://localhost:15672 (`guest` / `guest`) |

Crea tu usuario en n8n e importa los workflows:

```bash
docker compose exec n8n n8n import:workflow --separate --input=/home/node/workflows
```

Las credenciales no se incluyen. Configura en n8n las que use cada workflow: PostgreSQL, RabbitMQ, Google Sheets, Gmail o Gemini.

## Configuración

Variables del archivo `.env`:

| Variable | Uso |
| --- | --- |
| `NOTIFIER_WEBHOOK_URL` | URL que recibe el aviso al completar una tarea |
| `SHEET_ID_CHISTES` | ID del documento de Google Sheets |
| `SHEET_NAME_PROG`, `SHEET_NAME_MISC`, `SHEET_NAME_DARK` | Nombre de cada hoja |

Los usuarios y contraseñas de `docker-compose.yml` son solo para desarrollo local.

## API

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/tasks` | Lista las tareas |
| `POST` | `/tasks` | Crea una tarea (`title`, `description`, `priority`) |
| `PUT` | `/tasks/<id>/complete` | Completa una tarea |
| `POST` | `/tasks/test-malformed` | Envía un mensaje no válido para probar la cola de errores |

`priority` admite `ALTA`, `MEDIA`, `BAJA` o `null`.

```bash
curl -X POST http://localhost:5001/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Revisar copias de seguridad", "priority": "ALTA"}'
```

## Estructura

```
workflows/              Workflows de n8n en JSON
task-manager-service/   Microservicios en Python
docs/                   Informes de las prácticas
local-files/            Workflow de copia de seguridad en GitHub
.github/workflows/      Ejemplo de despliegue de un workflow con GitHub Actions
```

## Créditos

Los workflows de n8n y los informes son de [Anass El Jabiry](https://github.com/aek676). El código Python de `task-manager-service/` parte del material de la asignatura.
