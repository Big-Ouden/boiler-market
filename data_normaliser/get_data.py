from data_normaliser import Reddit_data_normalizer
from loading_bar import Loading_bar
import json



with open("../scraper/posts_week.json", "r") as f :
    raw = f.read()

json_data = json.loads(raw)

messages_id = json_data.keys()

with open("output.json", "w+") as f :

    bar = Loading_bar(len(messages_id))
    
    for id in messages_id : 
        bar.tick()
        normalizer = Reddit_data_normalizer(json_data[id], "NASDAQ")
        data = normalizer.to_stock_rumors()
        
        for elt in data :
            f.write(json.dumps(elt.get_json())+'\n')


