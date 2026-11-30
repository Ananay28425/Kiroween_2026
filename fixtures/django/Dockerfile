ARG PYTHON_IMAGE=python:3.10-slim-bookworm
FROM ${PYTHON_IMAGE}
ARG DJANGO_VERSION
RUN pip install --no-cache-dir "Django==${DJANGO_VERSION}" asgiref==3.2.10 sqlparse==0.3.1 pytz==2020.1 psycopg2-binary==2.9.10
WORKDIR /fixture
COPY app.py .
USER 65534
CMD ["python", "-u", "app.py"]
