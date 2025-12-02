FROM python:3.12-slim

WORKDIR /code

COPY pyproject.toml poetry.lock ./

RUN apt update && apt install gettext -y \
  && pip install --upgrade pip \
  && pip install poetry

ENV POETRY_VIRTUALENVS_CREATE=false
ENV PYTHONUNBUFFERED=1

RUN poetry install --no-root --no-interaction --no-cache

COPY ./app /code/app

WORKDIR /code/app

RUN python manage.py collectstatic --noinput

CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
