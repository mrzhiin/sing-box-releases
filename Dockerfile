FROM gcr.io/distroless/cc-debian13@sha256:e8343d4a7da8bb210df0c3ea29de38bbadbba6c773bed0cd8bde506fca3a5c44
ARG TARGETARCH
COPY ${TARGETARCH}/sing-box /usr/local/bin/sing-box
COPY ${TARGETARCH}/LICENSE /usr/share/licenses/sing-box/LICENSE
# Smoke-test both architectures before publishing the manifest.
RUN ["/usr/local/bin/sing-box", "version"]
ENTRYPOINT ["/usr/local/bin/sing-box"]
CMD ["run", "-c", "/etc/sing-box/config.json"]
