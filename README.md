# Class6-Devops

A Flask portfolio app (Flask + Gunicorn + Bootstrap 5) packaged with a **multistage Dockerfile**, with contact form messages stored in **MySQL**.

## Screenshots

The app running with `docker compose up` (Flask container on port 5000, MySQL container on the private network).

### Home page — http://localhost:5000

![Home page](docs/screenshots/home.png)

### Projects page — http://localhost:5000/projects

![Projects page](docs/screenshots/projects.png)

### Contact page — http://localhost:5000/contact

Messages sent from this form are saved in the MySQL `messages` table.

![Contact page](docs/screenshots/contact.png)

### Database health — http://localhost:5000/db-health

The Flask container reaches the MySQL container over `flask-portfolio-network`.

![Database health check](docs/screenshots/db-health.png)

### Saved messages — http://localhost:5000/messages

A contact form submission read back from MySQL.

![Messages stored in MySQL](docs/screenshots/messages.png)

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
├── docker-compose.yml       # db (MySQL) + web (Flask) with a network and a volume
├── deploy/mysql/init.sql    # Creates the messages table on first start
├── .env.example             # Template for SECRET_KEY and MySQL settings
├── app.py                   # Flask routes: /, /projects, /contact, /health, /db-health, /messages
├── db.py                    # MySQL helpers (PyMySQL)
├── wsgi.py                  # WSGI entry point for Gunicorn
├── gunicorn.conf.py         # Gunicorn settings
├── requirements.txt         # Python dependencies
├── templates/               # Jinja2 templates
└── static/                  # CSS, JS and images
```

## Run with Docker (app only, no database)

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

## Run with Docker Compose (Flask + MySQL)

[docker-compose.yml](docker-compose.yml) runs two containers on one private network, with MySQL data kept in a named volume:

```text
Browser ──► :5000 ──► web (Gunicorn + Flask :8000) ──► db (MySQL 8.4 :3306)
                      └──────── flask-portfolio-network ────────┘
                                         db data ──► flask-portfolio-mysql-data volume
```

| Part | Name | Purpose |
|---|---|---|
| Service | `web` (`flask-portfolio-web`) | Flask app built from the multistage Dockerfile, published on port 5000 |
| Service | `db` (`flask-portfolio-db`) | MySQL 8.4; not published to the host, reachable only on the network |
| Network | `flask-portfolio-network` (bridge) | Lets `web` reach MySQL by the host name `db` |
| Volume | `flask-portfolio-mysql-data` | Stores `/var/lib/mysql` so data survives restarts |

```bash
cp .env.example .env        # then set real passwords and SECRET_KEY
docker compose up -d --build
docker compose ps           # wait until db shows (healthy)
```

| URL | What it shows |
|---|---|
| http://localhost:5000 | The app |
| http://localhost:5000/db-health | `{"database": "ok"}` when Flask can reach MySQL |
| http://localhost:5000/messages | Contact messages stored in MySQL (JSON) |

Inspect the network and volume:

```bash
docker network inspect flask-portfolio-network
docker volume inspect flask-portfolio-mysql-data
```

Submit the form on `/contact`, then open `/messages` to see the saved row. To query MySQL directly:

```bash
docker exec -it flask-portfolio-db sh -c 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT * FROM messages"'
```

How it is wired:

- The `db` service runs `mysql:8.4`, keeps data in the `flask-portfolio-mysql-data` volume, and runs `deploy/mysql/init.sql` on first start to create the `messages` table.
- The `web` service waits until `db` passes its health check, then connects to host `db` on port 3306 over `flask-portfolio-network` using the `DB_*` environment variables.
- `docker compose down` keeps the data; `docker compose down -v` deletes the volume and all messages.

> `/messages` is a classroom demo endpoint with no login: do not expose it on a public server.

## Run without Docker

```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Saving contact messages needs a running MySQL server: set `DB_HOST`, `DB_USER`, `DB_PASSWORD` and `DB_NAME`.
