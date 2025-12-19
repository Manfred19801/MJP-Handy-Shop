# MJP-Handy-Shop

Dieses Repository enthält ein kleines FastAPI Template für das Projekt.

## Schnellstart

1. Öffnen Sie das Repo in VS Code (empfohlen: mit Remote-Containers).
2. Im Devcontainer: `make install` (erstellt virt. Umgebung und installiert Abhängigkeiten).
3. Starten: `make run` und öffnen Sie http://localhost:8000
4. Tests: `make test`
5. Lint: `make lint`

## Endpunkte
- `GET /health` - Status
- `GET /items/{item_id}` - Beispiel mit Query Param

## Hinweise
- Verwenden Sie Python 3.11+.
- Dev-Abhängigkeiten sind in `dev-requirements.txt` aufgeführt.

---

## Frontend (React + Vite)
Ein einfaches SPA‑Frontend befindet sich im Ordner `web/`. Es konsumiert die FastAPI‑Endpoints und zeigt Auktionen an.

Schnellstart (Frontend):

1. Wechseln Sie in `web/` und installieren Sie Abhängigkeiten: `npm install` oder `pnpm install`.
2. Starten Sie den Dev‑Server: `npm run dev` (öffnet http://localhost:5173 standardmäßig).
3. API‑URL kann über `VITE_API_URL` gesetzt werden (z. B. `VITE_API_URL=http://localhost:8000`).

WebSocket: Das Frontend kann WebSocket‑Verbindungen zum Backend öffnen (z. B. `/auctions/ws/{auction_id}`), um Live‑Updates zu erhalten.

---

## Branching & PR (optional)
Ich habe die Änderungen in Branch `feature/frontend` committed und die Pull Request geöffnet: https://github.com/Manfred19801/MJP-Handy-Shop/pull/1

---

## Docker / Produktion
Es gibt Dockerfiles für Backend (`Dockerfile`) und Frontend (`web/Dockerfile`) sowie ein `docker-compose.yml` für lokale Produktion.

Schnellstart (Production, lokal):

1. Kopieren Sie `.env.example` nach `.env` und passen Sie Variablen an.
2. Starten Sie: `docker compose up --build` (Backend unter http://localhost:8000, Frontend unter http://localhost:5173)

Migrations:

- Alembic ist hinzugefügt. Initiale Revision ist unter `alembic/versions/0001_create_tables.py`.
- Führen Sie `make migrate` oder `alembic upgrade head` aus, um DB‑Schema anzuwenden.
