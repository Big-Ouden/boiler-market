import nltk
nltk.download('vader_lexicon')

import senti_bignomics

from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Initialiser l'analyseur
analyzer = SentimentIntensityAnalyzer()


for key in senti_bignomics.senti_bignomics.keys() :
    elt = senti_bignomics.senti_bignomics[key]
    analyzer.lexicon[key] = float(elt[0])


class Sentiment_analyzer :

    def analyze(text):
        return analyzer.polarity_scores(text)

