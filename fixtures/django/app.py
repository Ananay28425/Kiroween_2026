"""Isolated HTTP adapter for Django's historical database session transition."""

import binascii
import json
import os
from wsgiref.simple_server import make_server

import django
from django.conf import settings

settings.configure(
    SECRET_KEY=os.environ["REVENANT_TEST_KEY"],
    DEFAULT_HASHING_ALGORITHM="sha1",
    INSTALLED_APPS=["django.contrib.sessions"],
    DATABASES={
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "HOST": os.environ["REVENANT_DB_HOST"],
            "PORT": os.environ["REVENANT_DB_PORT"],
            "NAME": os.environ["REVENANT_DB_NAME"],
            "USER": os.environ["REVENANT_DB_USER"],
            "PASSWORD": os.environ["REVENANT_DB_PASSWORD"],
        }
    },
    USE_I18N=False,
    TIME_ZONE="UTC",
    # Keep the session encoding test independent of psycopg2's timezone callback API.
    USE_TZ=False,
)
django.setup()

from django.contrib.sessions.backends.db import SessionStore
from django.db import connection, transaction


def dispatch(environ):
    method = environ["REQUEST_METHOD"]
    path = environ["PATH_INFO"]
    if method == "GET" and path == "/health":
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return "200 OK", {"ready": True}
    if method == "POST" and path == "/records":
        body = json.loads(environ["wsgi.input"].read(int(environ["CONTENT_LENGTH"])))
        with transaction.atomic():
            session = SessionStore()
            session["display"] = body["display"]
            session.create()
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO fixture_record (id, session_key) VALUES (%s, %s)",
                    (body["id"], session.session_key),
                )
        return "201 Created", {"id": body["id"]}
    if method == "GET" and path.startswith("/records/"):
        reference = path.removeprefix("/records/")
        with connection.cursor() as cursor:
            cursor.execute("SELECT session_key FROM fixture_record WHERE id = %s", (reference,))
            row = cursor.fetchone()
        if row is None:
            return "404 Not Found", {"error": "missing_record"}
        try:
            display = SessionStore(session_key=row[0]).get("display")
        except binascii.Error:
            return "422 Unprocessable Entity", {"error": "session_decode"}
        if display is None:
            return "422 Unprocessable Entity", {"error": "session_value_missing"}
        return "200 OK", {"display": display}
    return "404 Not Found", {"error": "unknown_route"}


def application(environ, start_response):
    status, payload = dispatch(environ)
    data = json.dumps(payload).encode()
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(data)))])
    return [data]


if __name__ == "__main__":
    with make_server("0.0.0.0", int(os.environ["REVENANT_PORT"]), application) as server:
        server.serve_forever()
