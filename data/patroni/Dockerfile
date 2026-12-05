FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PATH="/opt/patroni/bin:/usr/lib/postgresql/16/bin:${PATH}"

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    postgresql-16 \
    postgresql-client-16 \
    pgbackrest \
    python3 \
    python3-pip \
    python3-venv \
    etcd-client \
    openssl \
    ca-certificates \
    curl \
    iputils-ping \
    procps \
    nano \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/patroni && \
    /opt/patroni/bin/pip install --no-cache-dir \
    'patroni[etcd3,psycopg3]'

RUN mkdir -p \
    /var/lib/postgresql/data \
    /etc/patroni \
    /var/log/pgbackrest \
    /var/spool/pgbackrest \
    /etc/pgbackrest \
    /var/run/postgresql \
    && chown -R postgres:postgres \
    /var/lib/postgresql \
    /etc/patroni \
    /var/log/pgbackrest \
    /var/spool/pgbackrest \
    /etc/pgbackrest \
    /var/run/postgresql

USER postgres

EXPOSE 5432 8008

CMD ["patroni", "/etc/patroni/patroni.yml"]
