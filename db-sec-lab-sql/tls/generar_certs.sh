#!/bin/sh
# Certificado autofirmado para el laboratorio (CN = nombre del servicio en Compose)
cd "$(dirname "$0")"
openssl req -x509 -nodes -newkey rsa:2048 -keyout server.key -out server.crt \
  -days 365 -subj "/CN=postgres" -addext "subjectAltName=DNS:postgres,DNS:localhost"
chmod 644 server.crt
chmod 600 server.key
