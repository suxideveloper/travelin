# 🐳 Docker Guide for Travelin Project

## What is Docker?

Docker is a tool that **packages your app + all its dependencies** into a container — like a lightweight virtual machine. This means your project runs **exactly the same** on any computer, server, or cloud.

```
Without Docker:  "It works on my machine!" 😅
With Docker:     "It works on EVERY machine!" ✅
```

---

## Step 1: Install Docker

### Ubuntu/Debian
```bash
# Install Docker
sudo apt update
sudo apt install -y docker.io docker-compose-v2

# Add yourself to docker group (so you don't need sudo)
sudo usermod -aG docker $USER

# Log out and back in, then verify:
docker --version
docker compose version
```

### Windows / Mac
Download **Docker Desktop** from: https://www.docker.com/products/docker-desktop

---

## Step 2: Files You Need to Create

You need **4 files** in your project root (`travelin/`):

### 📄 `requirements.txt` — Python dependencies
```txt
Django>=6.0,<7.0
```
> Add more packages here as your project grows (e.g., `psycopg2-binary`, `Pillow`)

---

### 📄 `Dockerfile` — How to build your app image
```dockerfile
# Use official Python image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory inside the container
WORKDIR /app

# Install dependencies first (for caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Expose port 8000
EXPOSE 8000

# Run the server
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

**Line-by-line explanation:**

| Line | What it does |
|------|-------------|
| `FROM python:3.12-slim` | Start from a lightweight Python image |
| `ENV PYTHONDONTWRITEBYTECODE=1` | Don't create `.pyc` files |
| `ENV PYTHONUNBUFFERED=1` | Show print output immediately |
| `WORKDIR /app` | All commands run inside `/app` |
| `COPY requirements.txt .` | Copy deps file first (better caching) |
| `RUN pip install ...` | Install Python packages |
| `COPY . .` | Copy your project code |
| `EXPOSE 8000` | Tell Docker we use port 8000 |
| `CMD [...]` | Command to start the server |

---

### 📄 `docker-compose.yml` — Orchestrate services
```yaml
services:
  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/app
    environment:
      - DEBUG=True
```

**What each line means:**

| Line | What it does |
|------|-------------|
| `services: web:` | Define a service called "web" |
| `build: .` | Build from the Dockerfile in current dir |
| `ports: "8000:8000"` | Map host port 8000 → container port 8000 |
| `volumes: .:/app` | Sync your local code with the container (live reload!) |
| `environment:` | Set environment variables |

---

### 📄 `.dockerignore` — Files to exclude from the image
```
venv/
__pycache__/
*.pyc
db.sqlite3
.git/
*.md
```

---

## Step 3: Run Your Project with Docker

### Build & Start
```bash
# Build the image and start the container
docker compose up --build

# Your app is now running at: http://localhost:8000
```

### Run in Background (detached)
```bash
docker compose up --build -d
```

### Stop the Container
```bash
docker compose down
```

### View Logs
```bash
docker compose logs -f
```

---

## Step 4: Common Docker Commands

| Command | What it does |
|---------|-------------|
| `docker compose up` | Start all services |
| `docker compose up --build` | Rebuild & start |
| `docker compose up -d` | Start in background |
| `docker compose down` | Stop all services |
| `docker compose logs -f` | Follow live logs |
| `docker compose exec web bash` | Open shell inside container |
| `docker compose exec web python manage.py migrate` | Run Django commands |
| `docker compose exec web python manage.py createsuperuser` | Create admin user |

---

## Step 5: Update `settings.py` for Docker

Add these changes to `core/settings.py` to make it Docker-friendly:

```python
import os

# Replace the hardcoded DEBUG
DEBUG = os.environ.get('DEBUG', 'True') == 'True'

# Allow all hosts in development
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Add STATIC_ROOT for collectstatic
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

---

## How It All Connects

```
┌─────────────────────────────────────────────┐
│              Your Computer                  │
│                                             │
│   docker-compose.yml                        │
│       ↓ reads                               │
│   Dockerfile                                │
│       ↓ builds                              │
│   ┌─────────────────────────────────┐       │
│   │     Docker Container            │       │
│   │                                 │       │
│   │   Python 3.12                   │       │
│   │   Django 6.0                    │       │
│   │   Your Code (/app)             │       │
│   │                                 │       │
│   │   Port 8000 ──────────────── Port 8000  │
│   └─────────────────────────────────┘       │
│                                             │
│   Browser → http://localhost:8000           │
└─────────────────────────────────────────────┘
```

---

## Quick Start Summary

```bash
# 1. Create the 4 files above (requirements.txt, Dockerfile, docker-compose.yml, .dockerignore)
# 2. Install Docker
# 3. Run:
docker compose up --build

# 4. Open browser:
# http://localhost:8000        → Home page
# http://localhost:8000/agency → Agency page
# http://localhost:8000/admin  → Admin panel
```

That's it! 🎉
