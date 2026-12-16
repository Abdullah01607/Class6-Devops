# Class6-Devops

A Flask portfolio app (Flask + Gunicorn + Bootstrap 5) packaged with a **multistage Dockerfile**.

## Multistage Dockerfile

The [Dockerfile](Dockerfile) has two stages:

| Stage | Base image | What it does |
|---|---|---|
| `builder` | `python:3.12-slim` | Creates a virtual environment in `/opt/venv` and installs `requirements.txt` into it |
| runtime | `python:3.12-slim` | Copies only `/opt/venv` and the app code, runs Gunicorn as the non-root `appuser` |

Build tools and pip caches stay in the builder stage, so the final image holds only what the app needs to run.

## Project Structure

```text
.
├── Dockerfile               # Multistage build (builder + runtime)
├── .dockerignore            # Files kept out of the build context
├── docker-compose.yml       # web (Gunicorn) + nginx services
├── deploy/nginx-docker.conf # Nginx reverse proxy to the web container
├── .env.example             # Template for SECRET_KEY
├── app.py                   # Flask routes: /, /projects, /contact, /health
├── wsgi.py                  # WSGI entry point for Gunicorn
├── gunicorn.conf.py         # Gunicorn settings
├── requirements.txt         # Python dependencies
├── templates/               # Jinja2 templates
└── static/                  # CSS, JS and images
```

## Run with Docker

```bash
docker build -t flask-portfolio .
docker run -d --name flask-portfolio -p 5000:8000 flask-portfolio
```

Open http://localhost:5000. Check the health route:

```bash
curl http://localhost:5000/health
```

Stop and remove the container:

```bash
docker rm -f flask-portfolio
```

## Run with Docker Compose (Gunicorn + Nginx)

```bash
cp .env.example .env        # then set a real SECRET_KEY
docker compose up -d --build
```

Open http://localhost.

## Run without Docker

```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.
