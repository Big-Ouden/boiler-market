#!/usr/bin/env bash

SESSION="boiler_market"

# Tuer la session si elle existe déjà
tmux kill-session -t $SESSION 2>/dev/null

# Créer une nouvelle session tmux en détaché avec la première fenêtre nommée
tmux new-session -d -s $SESSION -n 'Docker'

# Fenêtre 1 : Docker Compose
tmux send-keys -t $SESSION:Docker 'cd market_backend' C-m
tmux send-keys -t $SESSION:Docker 'docker compose up -d' C-m
tmux send-keys -t $SESSION:Docker 'sleep 10' C-m
tmux send-keys -t $SESSION:Docker 'docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list | grep -q "^realtime_ticks$" || docker exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic realtime_ticks --partitions 1 --replication-factor 1' C-m
tmux send-keys -t $SESSION:Docker 'echo "Topic Kafka prêt!"' C-m


# Fenêtre 2 : API Script
tmux new-window -t $SESSION -n 'API'
tmux send-keys -t $SESSION:API 'sleep 5' C-m
tmux send-keys -t $SESSION:API './launch_api.sh' C-m

# Fenêtre 3 : NPM Dev
tmux new-window -t $SESSION -n 'Frontend'
tmux send-keys -t $SESSION:Frontend 'sleep 8' C-m
tmux send-keys -t $SESSION:Frontend 'cd webapp/next-app' C-m
tmux send-keys -t $SESSION:Frontend 'npm install && npm run dev' C-m

# Attacher à la session
tmux attach-session -t $SESSION
