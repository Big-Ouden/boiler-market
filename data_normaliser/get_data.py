from data_normaliser import Reddit_data_normalizer
from loading_bar import Loading_bar
from stock_rumor_maths import Stock_Rumor_Maths
import json



with open("../scraper/posts.json", "r") as f :
    raw = f.read()

json_data = json.loads(raw)

messages_id = json_data.keys()


bar = Loading_bar(len(messages_id))
print(f'nb elts : {len(messages_id)}')

total_data = []

for id in messages_id : 
    bar.tick()

    normalizer = Reddit_data_normalizer(json_data[id], "NASDAQ")
    data = normalizer.to_stock_rumors()
    
    total_data += data

    #for elt in data :
    #    f.write(json.dumps(elt.get_json())+'\n')

aggregated = Stock_Rumor_Maths.aggregate(total_data, "hours")

const = 1

sorted_aggregated = sorted_dict = dict(sorted(aggregated.items(), key=lambda item: item[0]))

integrals = {}

current = const
for key in sorted_aggregated.keys() :
    current += sorted_aggregated[key]
    integrals[key] = current

with open("output.json", "w+") as f :
    f.write(json.dumps(aggregated)+'\n')

with open("output_integrals.json", "w+") as f :
    f.write(json.dumps(integrals))
