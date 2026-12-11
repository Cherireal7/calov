#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1
export PROMPTFOO_CONFIG_DIR="$PWD/tooling/results/config"
mkdir -p tooling/results
exec tooling/node_modules/.bin/promptfoo eval --config tooling/promptfooconfig.json --max-concurrency 1 --no-cache --output tooling/results/intents.json "$@"
