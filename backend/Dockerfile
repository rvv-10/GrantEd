# The API, plus the migrations and the research loader. Build it from the repository root, because
# the research is copied in too:  docker compose build
FROM python:3.12-slim

# Links the image to the repository on GitHub.
LABEL org.opencontainers.image.source=https://github.com/rvv-10/GrantEd

# Show log lines at once, and don't write .pyc files: the running container can't write anyway.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /granted/backend

# The packages come first, on their own. Docker reuses this step until the lock file changes, so a
# change to the code builds in seconds. pip refuses a package that isn't the one we locked.
COPY backend/requirements.lock ./
RUN pip install --no-cache-dir --root-user-action=ignore --require-hashes -r requirements.lock

COPY backend/ ./
COPY research/ ../research/

# Not root, so someone who broke into the API couldn't change its files.
USER nobody

# Two workers, one for each of the server's processors. No --reload, and no server header telling a
# stranger what runs here.
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--no-server-header"]
