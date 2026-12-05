FROM golang:1.24-bookworm AS builder

ARG MINIO_VERSION=RELEASE.2025-04-22T22-12-26Z

RUN CGO_ENABLED=0 GOBIN=/out \
    go install github.com/minio/minio@${MINIO_VERSION}

FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates curl && \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /out/minio /usr/local/bin/minio

RUN mkdir -p /data /certs

EXPOSE 9000 9001

ENTRYPOINT ["/usr/local/bin/minio"]

CMD ["server", "/data", "--console-address", ":9001"]
