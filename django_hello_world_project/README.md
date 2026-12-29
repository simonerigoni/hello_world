# Django Hello World Project

## Introduction

A simple Django application that displays "Hello World!".

## Software and libraries

This project uses Python 3.11.9 and the most important packages are:

- [django](https://www.djangoproject.com/)
- [python-dotenv](https://github.com/theskumar/python-dotenv)

To create the virtual environment you can run `python -m venv .venv`.

To install the dependencies you can run `pip install -r requirements.txt`.

## Local configuration

Copy `.env.example` to `.env` and replace the `DJANGO_SECRET_KEY` placeholder with your own key:

```bash
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Settings are read in `django_hello_world_project/config.py`. A project-root `.env` is required unless `ENV` is already set in the process environment (CI can set `ENV` itself). When `.env` is loaded, values already set in the process environment still take precedence. `DJANGO_SECRET_KEY` is always required. There is no in-code fallback key.

For anything other than local use, set:

- `ENV` — environment name (default: `local`; does not change `DEBUG`)
- `DJANGO_DEBUG` — `true` or `false` (default: `true`)
- `DJANGO_SECRET_KEY` — required
- `DJANGO_ALLOWED_HOSTS` — comma-separated hostnames (default: empty; fine for local `DEBUG`)

To check the loaded configuration, run `python -m django_hello_world_project.config`. It prints whether the secret key is set, never its value.

To run the tests, use `python manage.py test`.

## Running the code

First apply migrations:

`python manage.py makemigrations`

`python manage.py migrate`

Then you can run the server with `python manage.py runserver`. Now you can open your web browser and visit http://127.0.0.1:8000/.
