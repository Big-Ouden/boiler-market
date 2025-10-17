from data_normaliser import Stock_rumor

def aggregate_list(rumor_list):
    total_reliability = 0

    filtered = []

    for rumor in rumor_list :
        if rumor.reliability <= 0 :
            continue
        else :
            filtered.append(rumor)
            total_reliability += rumor.reliability

    total_polarity_coeff = 0

    for rumor in filtered :
        total_polarity_coeff += rumor.polarity*rumor.reliability
    
    if total_reliability != 0 :
        return total_polarity_coeff/total_reliability
    else :
        return 0.0



class Stock_Rumor_Maths :

    def __init__(self, ):
       pass

    def aggregate(rumor_list, time_diff="days"):
        dico = {}

        for rumor in rumor_list :
            timestamp = rumor.get_time(time_diff)
            
            if timestamp in dico.keys() :
                dico[timestamp].append(rumor)
            else :
                dico[timestamp] = [rumor]
            
        
        for timestamp in dico.keys():
            rumor_list = dico[timestamp]
            dico[timestamp] = aggregate_list(rumor_list)

        return dico
