FROM golang:1.24-bookworm AS builder

ARG MC_VERSION=RELEASE.2025-04-16T18-13-26Z

RUN CGO_ENABLED=0 GOBIN=/out \
    go install github.com/minio/mc@${MC_VERSION}

FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /out/mc /usr/local/bin/mc

RUN mkdir -p /root/.mc/certs/CAs

ENTRYPOINT ["/usr/local/bin/mc"]
