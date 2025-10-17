from textblob import TextBlob
import json
from time import strftime, localtime
from sentiment_analyzer import Sentiment_analyzer
from gemini_wrapper import Gemini_wrapper

stock_list = "NASDAQ"

mode = "IA"

def get_ia_comment_rumor(json_comment):

    filtered_json_comment = {}
    filtered_json_comment["title"] = json_comment["title"]
    filtered_json_comment["body"] = json_comment["body"]
    filtered_json_comment["comments"] = json_comment["comments"]

    prompt = "Here is a reddit message and comments in json form, about the NASDAQ100 index. I want you to send me a score between -1 and 1, analyzing the sentiment on the NASDAQ100. Give me no justification, only the score : "
    text = json.dumps(filtered_json_comment)
    response  = Gemini_wrapper.request(prompt+text)
    response = json.loads(response)
    score = float(response["candidates"][0]["content"]["parts"][0]["text"])
    print(score)

# si message = "" : message de base
# si message = "titre + qq chose" : comment
# si comment = "qq chose" : subcomment
def get_comment_rumor(json_comment, type, message = "", comment = ""):
    
    # message de base
    if "title" in json_comment.keys() :
        text = json_comment["title"] + "." + json_comment["body"]

    # comment
    elif message != "" :
        text = message + "." + json_comment["body"]

    # subcomment 
    elif comment != "" :
        text = message + "." + comment + json_comment["body"]
    
    else :
        print("error ?")
        print(json_comment)
        return None 

    sentiment = Sentiment_analyzer.analyze(text)
    score = json_comment["score"]   
    date = int(json_comment["date"])

    # reliability = mieux si objectif
    reliability = score

    return Stock_rumor(type, date, sentiment["compound"], reliability)

# classe pour traiter le json scrappé de reddit
class Reddit_data_normalizer: 

    def __init__(self, json_data, stock):
        self.json_data = json_data
        self.stock_type = stock

    # renvoie une liste de Stock_rumor
    def to_stock_rumors(self) :
        rumors = []
        #get_ia_comment_rumor(self.json_data)
        rumors.append(get_comment_rumor(self.json_data, self.stock_type))

        comments_list = self.json_data["comments"]

        message = self.json_data["title"] + self.json_data["body"]
        #print("\n\n\n\n")
        #print(f'score : {rumors[0].polarity} : {message}')
        for comment in comments_list :
            rumors.append(get_comment_rumor(comment, self.stock_type, message))

            if "subcomments" in comment.keys() :
                subcomments_list = comment["subcomments"]
                for subcomment in subcomments_list :
                    rumors.append(get_comment_rumor(subcomment, self.stock_type, message, comment["body"]))

        
        return rumors



# classe de normalisation des données
class Stock_rumor :
    def __init__(self, stock_type, date, polarity, reliability):
        self.stock_type = stock_type # NASDAQ, ou autres (voir stock_list)
        self.date = date # date
        self.polarity = polarity # négatif : pas cool, positif : cool
        self.reliability = reliability # score (peut être négatif) ~ pondération
        self.day_string= strftime('%Y-%m-%d %H:%M:%S', localtime(date))

    def get_json(self):
        json_object = {}
        json_object["stock_type"] = self.stock_type
        json_object["date"] = self.date
        json_object["polarity"] = self.polarity
        json_object["reliability"] = self.reliability
        return json_object
    
    def print(self):
        print(f'Stock_rumor({self.day_string}, polarity={self.polarity}, reliability={self.reliability})')

    def get_time(self, time_diff="days"):
        elts = self.day_string.split(" ")
        hours = (elts[1]).split(":")
        
        if time_diff == "days" :
            return elts[0]
        if time_diff == "hours" :
            return elts[0] + " " + hours[0] + ":0:0"
        
        if time_diff == "minutes" :
            return elts[0] + " " + hours[0] + ":" + hours[1] + ":0"
        
        if time_diff == "seconds" :
            return self.day_string
        
        if time_diff == "30m":
            if int(hours[1]) < 30 :
                return elts[0] + " " + hours[0] + ":" + "0:0"
            else :
                return elts[0] + " " + hours[0] + ":" + "30:0"

            
        
