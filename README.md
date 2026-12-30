# ITSI: automation with n8n

[n8n](https://n8n.io) workflows that automate a task manager: they connect APIs, PostgreSQL, RabbitMQ and Google Sheets, and classify tasks with AI (Google Gemini).

Academic project for the ITSI course, Master's Degree in Computer Engineering, University of Almería. Workflow names and reports are in Spanish.

## Features

- **AI classification:** Gemini sets the priority of each task, and urgent ones trigger an email alert.
- **Asynchronous messaging:** RabbitMQ producers and consumers built in n8n.
- **Webhook API:** a workflow validates the request, stores the task in PostgreSQL and publishes it to the queue.
- **Error handling:** workflow failures are logged to Google Sheets and reported through Gmail.
- **Reusable sub-workflows:** data validation and routing by task type.

## Architecture

```mermaid
flowchart LR
    n8n[n8n] <--> db[(PostgreSQL)]
    n8n <--> mq{{RabbitMQ}}
    n8n --> ext[Gemini, Gmail, Sheets]
    web[web: Flask API] --> db
    web --> mq
    mq -- task_created --> worker
    mq -- task_completed --> notifier
    mq -- tasks_failed --> error_handler
```

Messages that cannot be processed are routed to the `tasks_failed` queue through a dead letter exchange.

## Getting started

You need Docker and Docker Compose.

```bash
git clone https://github.com/aek676/itsi-2026.git
cd itsi-2026
cp .env.example .env
docker compose up --build -d
```

| Service | URL |
| --- | --- |
| n8n | http://localhost:5678 |
| API | http://localhost:5001/tasks |
| RabbitMQ | http://localhost:15672 (`guest` / `guest`) |

Create your n8n user and import the workflows:

```bash
docker compose exec n8n n8n import:workflow --separate --input=/home/node/workflows
```

Credentials are not included. In n8n, set up the ones each workflow needs: PostgreSQL, RabbitMQ, Google Sheets, Gmail or Gemini.

## Configuration

Variables in the `.env` file:

| Variable | Purpose |
| --- | --- |
| `NOTIFIER_WEBHOOK_URL` | URL notified when a task is completed |
| `SHEET_ID_CHISTES` | Google Sheets document ID |
| `SHEET_NAME_PROG`, `SHEET_NAME_MISC`, `SHEET_NAME_DARK` | Name of each sheet |

The usernames and passwords in `docker-compose.yml` are for local development only.

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/tasks` | List tasks |
| `POST` | `/tasks` | Create a task (`title`, `description`, `priority`) |
| `PUT` | `/tasks/<id>/complete` | Complete a task |
| `POST` | `/tasks/test-malformed` | Send an invalid message to test the error queue |

`priority` accepts `ALTA` (high), `MEDIA` (medium), `BAJA` (low) or `null`.

```bash
curl -X POST http://localhost:5001/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Check backups", "priority": "ALTA"}'
```

## Project structure

```
workflows/              n8n workflows as JSON
task-manager-service/   Python microservices
docs/                   Coursework reports (in Spanish)
local-files/            Workflow that backs up to GitHub
.github/workflows/      Example workflow deployment with GitHub Actions
```

## Credits

The n8n workflows and reports are by [Anass El Jabiry](https://github.com/aek676). The Python code in `task-manager-service/` is based on course material.
