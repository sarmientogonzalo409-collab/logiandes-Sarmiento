FROM alpine:3.22

COPY kes-linux-amd64 /usr/local/bin/kes

RUN chmod 755 /usr/local/bin/kes

EXPOSE 7373

ENTRYPOINT ["/usr/local/bin/kes"]
