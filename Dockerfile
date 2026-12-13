FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY services/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir \
    -r /app/requirements.txt

RUN groupadd --gid 10001 logiandes \
    && useradd --uid 10001 \
       --gid 10001 \
       --create-home logiandes

COPY --chown=10001:10001 services/ /app/services/

USER 10001:10001

EXPOSE 8050

CMD ["uvicorn", "services.pedidos.app:app", "--host", "0.0.0.0", "--port", "8050"]
