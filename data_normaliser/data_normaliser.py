from textblob import TextBlob
import json

stock_list = "NASDAQ"


def get_comment_rumor(json_comment, type):
    
    blob = TextBlob(json_comment["body"])
    sentiment = blob.sentiment
    score = int(json_comment["score"])
    date = json_comment["date"]

    # reliability = mieux si objectif
    reliability = score * (1.5-sentiment.subjectivity)

    return Stock_rumor(type, date, sentiment.polarity, reliability)


# classe pour traiter le json scrappé de reddit
class Reddit_data_normalizer: 

    def __init__(self, json_raw, stock):
        self.json_data = json.loads(json_raw)
        self.stock_type = stock

    # renvoie une liste de Stock_rumor
    def to_stock_rumors(self) :
        rumors = []

        title_blob = TextBlob(self.json_data["body"])



        return rumors




# classe de normalisation des données
class Stock_rumor :
    def __init__(self, stock_type, date, polarity, reliability):
        self.stock_type = stock_type # NASDAQ, ou autres (voir stock_list)
        self.date = date # date
        self.polarity = polarity # négatif : pas cool, positif : cool
        self.reliability = reliability # score (peut être négatif) ~ pondération

    