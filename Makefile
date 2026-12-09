.PHONY: install run-fastapi run-django test test-fastapi test-django migrate seed docker-up

install:
	pip install -r requirements-dev.txt

run-fastapi:
	uvicorn fastapi_app.main:app --reload --port 8000

run-django:
	cd django_app && python manage.py migrate --noinput && python manage.py runserver 8001

migrate:
	cd django_app && python manage.py migrate

seed:
	cd django_app && python manage.py seed_books

test: test-fastapi test-django

test-fastapi:
	python -m pytest tests -q

test-django:
	cd django_app && python manage.py test catalog

docker-up:
	docker compose up --build
