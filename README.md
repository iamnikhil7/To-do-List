# To-do List

**Live app:** [todo-list-g42g.onrender.com](https://todo-list-g42g.onrender.com) (free plan: the first visit can take up to a minute to wake up)

A small Django web app for keeping a personal task list. Each person signs up with their own account and only sees, edits and deletes their own tasks.

## Features

- Register, log in, log out, and update your username and email
- Add, edit and delete tasks
- Tasks are private to each account
- Clean Bootstrap layout with crispy forms

## Built with

Python, Django 5.2, SQLite, Bootstrap 4 and django-crispy-forms. WhiteNoise and Gunicorn are used when it runs online.

## Run it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/iamnikhil7/To-do-List.git
cd To-do-List
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000), click **Register** and create an account.

To use the Django admin, create an admin account with `python manage.py createsuperuser` and go to `/admin`.

## Put it online (Render, free plan)

The repository already includes `build.sh` and `render.yaml`.

1. Sign in to [Render](https://render.com) with GitHub.
2. Choose **New > Blueprint** and pick this repository. Render reads `render.yaml`, creates the web service and generates a secret key.
3. Wait for the first deploy, then open the `onrender.com` link.

Settings are read from environment variables:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Secret key for the live site |
| `DJANGO_DEBUG` | `False` online, `True` locally (default) |
| `DJANGO_ALLOWED_HOSTS` | Extra domain names, comma separated |

On the free plan the SQLite database resets whenever the app redeploys, which is fine for a demo. For lasting data, connect a PostgreSQL database.

## Project layout

```
myapp/    project settings and URLs
todo/     the task list: model, views and templates
users/    registration, login and profile pages
```

## Author

**Nikhil Khanal**
[LinkedIn](https://www.linkedin.com/in/iamnikhilkhanal7) | [GitHub](https://github.com/iamnikhil7)
