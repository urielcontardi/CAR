FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi \
    uvicorn[standard] \
    duckdb \
    pyarrow \
    shapely

COPY . /app

EXPOSE 8090

CMD ["uvicorn", "deploy.portal:app", "--host", "0.0.0.0", "--port", "8090"]
