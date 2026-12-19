#!/bin/sh
set -eu

game_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
repo_dir=$(CDPATH= cd "$game_dir/../.." && pwd)

exec docker compose --env-file "$repo_dir/.env" -p mnad-model-defense \
    -f "$game_dir/compose.yaml" "$@"
