# The API, plus the migrations and the research loader. Build it from the repository root, because
# the research is copied in too:  docker compose build
FROM python:3.12-slim

# Show log lines at once, and don't write .pyc files: the running container can't write anyway.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /granted/backend

# The packages come first, on their own. Docker reuses this step until pyproject.toml changes, so a
# change to the code builds in seconds.
COPY backend/pyproject.toml ./
RUN python -c "import tomllib; print(*tomllib.load(open('pyproject.toml', 'rb'))['project']['dependencies'], sep='\n')" > /tmp/requirements.txt \
    && pip install --no-cache-dir --root-user-action=ignore -r /tmp/requirements.txt

COPY backend/ ./
COPY research/ ../research/

# Not root, so someone who broke into the API couldn't change its files.
USER nobody

# No --reload, and no server header telling a stranger what runs here.
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
