<div align="center">
    <a href⁼"assets/banner.png"> <img src="assets/banner.png"></img></a> </br>
    </br>
    Forget Bloomberg terminals, embrace The Boiler App.
    </p>
</div>


---

## Screenshots
<div align="center">
    <a href="assets/dash_1.png"><img src="assets/dash_1.png" width="49%"></a>
    <a href="assets/dash_2.png"><img src="assets/dash_2.png" width="49%"></a>
    </br>
    <a href="assets/dash_3.png"><img src="assets/dash_3.png" width="49%"></a>
    <a href="assets/dash_5.png"><img src="assets/dash_5.png" width="49%"></a>
    </br>
    <a href="assets/treemap.png"><img src="assets/treemap.png" width="100%"></a>
</div>


## Structure du projet

```bash
.
├── api/                # API et websocket pour récupération des posts Reddit
├── data_normaliser/    # manipulation des données
├── fill_db.sh          # script de remplissage des données financières
├── launch_api.sh       # script de lancement de l'API
├── market_backend/     # backend de récupération des données financiers
├── pyproject.toml      # dépendances python
├── README.md
├── run.sh              # Script de lancement dans fenetres tmux
├── scraper/            # scrapper de posts reddit
├── tickers.txt         # liste des tickers
└── webapp/next-app     # Front web (nextjs)
```
## Lancement de l'application

Il y a 2 moyens pour lancer l'app: le faire en lançant les différents script à la main dans plusieurs fenêtres ou bien utiliser le script `run.sh` qui le fait tout seul.

Si vous voulez utiliser le script `run.sh` il faut avoir `docker compose`, `poetry`, `node`, `npm` et `tmux` d'installé:
```bash
chmod u+x run.sh
./run.sh
```

### Lancement manuel

Lancer le backend de récupération des données des marchés financiers (bdd postgreSQL, Kafka, scripts python utilisant yfinance, api REST avec FastAPI ) dans des containers docker. (Cette étape peut prendre du temps à cause du téléchargement des images de postgreSQL et Kafka) :
```bash
cd market_backend
docker compose up -d
```

Une fois tous les containers lancé, vérifier qu'ils sont tous lancés :
```bash
docker ps

CONTAINER ID   IMAGE                              COMMAND                  CREATED          STATUS          PORTS                                                                                          NAMES
cef2d4183a95   market_backend-backend             "uvicorn api.main:ap…"   26 minutes ago   Up 26 minutes   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp                                                    market-backend
996102abf36d   market_backend-consumer            "python -m consumers…"   26 minutes ago   Up 26 minutes   8000/tcp                                                                                       market-consumer
c9701fd41b82   confluentinc/cp-kafka:7.5.2        "/etc/confluent/dock…"   26 minutes ago   Up 26 minutes   0.0.0.0:9092->9092/tcp, [::]:9092->9092/tcp, 0.0.0.0:19092->19092/tcp, [::]:19092->19092/tcp   kafka
1ef9302dbb4f   confluentinc/cp-zookeeper:latest   "/etc/confluent/dock…"   26 minutes ago   Up 26 minutes   2888/tcp, 0.0.0.0:2181->2181/tcp, [::]:2181->2181/tcp, 3888/tcp                                zookeeper
d274529beca2   postgres:16                        "docker-entrypoint.s…"   26 minutes ago   Up 26 minutes   0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp                                                    market-db
```

Creer le topic kafka:
```bash
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list | grep -q "^realtime_ticks$" || docker exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic realtime_ticks --partitions 1 --replication-factor 1
```

Pour vérifier que le topic a été créé faire:
```bash
docker exec -it kafka kafka-topics --bootstrap-server kafka:9092 --list
```

Remplir la bdd en faisant :
```bash
chmod u+x fill_bdd.sh
./fill_db.sh
```
La bdd va se remplir, vérifier les logs avec :
```bash
docker logs market-backend
docker logs market-consumer
docker logs kafka
docker logs zookeeper
docker logs market-db
```

Si des messages d'erreurs sont vu dans `market-consumer` ou `market-backend` ne pas hésiter à les restart en faisant dans `market_backend/`:
```bash
docker compose restart backend
docker compose restart consumer
```


À partir de ce moment là vous pourrez voir les messages kafka arriver en faisant:
```bash
docker exec -it kafka kafka-console-consumer --bootstrap-server kafka:9092 --topic realtime_ticks --from-beginning
```

Lancer l'API pour l'affichage des posts (dans une autre fenêtre):
```bash
./launch_api.sh
```

Lancer la webapp nextjs:
```bash
cd webapp/next-app
npm install && npm run dev
```

**Erreur** :
Si besoin faire 2 fois `Ctrl+C` et redémarrer l'API avec `./launch_api.sh`.

## Pages disponibles

Landing page:
```bash
http://localhost:3000/landing
```

Doc interactive API (swagger) des données financières :
```bash
http://localhost:8000/docs
```

Doc interactive API (swagger) des sentiments :
```bash
http://localhost:7000/docs
```

## Explication de la stack logicielle

### Market Backend

Tout ce qui est dans Market Backend est lancé dans des containers docker afin de permettre une résilience et une scalabilité accru et non dépendante du système hôte.


#### Récupération des données

On a utilisé la bibliothèque `yfinance` pour récupérer l'historique des données financières pour tous les tickers du NASDAQ spécifiés dans `tickers.txt`. Ces données sont directement inséré dans la base de donnée PostgreSQL avec le script `database/init_db.py`.

#### Données temps réel

La biblithèque `yfinance` permet de se fixer à un websocker pour lequel on reçoit les changements des tickers en temps réel. Afin de ne perdre aucun message (si un script fail ou bien si la bdd est occupé/est down) nous avons choisi d'utiliser un pipeline Kafka. Le fonctionnement est le suivant :
- le script `collectors/realtime_collector.py` s'occupe de se connecter au websocket de Yahoo avec `yfinance`, forme un message à destination de kafka pour chaque update du websocket et envoi le message à Kafka sur le topic `realtime_ticks`
- le script `consumers/realtime_consumer.py` s'occupe de récupérer les messages de kafka renvoyé par les brokers Kafka et insère les données dans la bdd

Tout cela permet de faire en sorte que, si la bdd est down ou si le script `consumers/realtime_consumer.py` est down, les messages soient gardé par kafka et ainsi ne perdre aucune informations.

#### API

Une API faite avec `fastapi` avec python permet d'exposer des données de la bdd sans faire faire des requêtes sql à la webapp.
<div align="center">
    <img src="assets/api_market.png"></img> </br>
</div>


---


## Remarques

Pour installer un venv avec tous les packets directement : poetry install

Pour lancer via ce venv poetry run

Pour ajouter une lib poetry add <lib>
