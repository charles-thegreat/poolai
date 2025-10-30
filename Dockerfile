FROM python:3.12-bookworm
#bookworm needed for psycopg2

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIPENV_VENV_IN_PROJECT=1

RUN apt-get update && apt-get install -y \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir pipenv

COPY Pipfile Pipfile.lock /app/

RUN pipenv install --deploy --ignore-pipfile

COPY . /app/

EXPOSE 8001

CMD ["pipenv", "run", "gunicorn", "--bind", "0.0.0.0:8001", "--access-logfile", "-", "--error-logfile", "-", "core.wsgi:application"]