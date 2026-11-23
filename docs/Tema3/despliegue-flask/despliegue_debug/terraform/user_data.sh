#!/bin/bash
set -e
hostnamectl set-hostname flask-debug
apt-get update
apt-get install -y python3 python3-pip python3-venv git nginx curl
# Asegurar que nginx esta disponible para el provisioner
systemctl enable nginx || true
