ARG PYTHON_IMAGE=python:3.10-slim-bookworm
FROM ${PYTHON_IMAGE}
ARG ORDER_RELEASE
ENV ORDER_RELEASE=${ORDER_RELEASE}
RUN pip install --no-cache-dir fastapi==0.115.6 uvicorn==0.34.0 "psycopg[binary]==3.2.3"
WORKDIR /fixture
COPY app.py .
USER 65534
CMD ["python", "-u", "app.py"]
