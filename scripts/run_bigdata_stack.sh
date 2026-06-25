#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../infrastructure"
docker compose up -d
