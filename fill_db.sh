#!/usr/bin/env bash
set -e


echo "################# FILLING BDD ################# "
cd market_backend
poetry run python3 -m database.init_db
