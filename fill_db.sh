#!/usr/bin/env bash
set -e


echo "################# FILLING BDD ################# "
poetry run python3 -m market_backend.database.init_db
