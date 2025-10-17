"use client"

import { Link } from "@heroui/link";
import { Snippet } from "@heroui/snippet";
import { Code } from "@heroui/code";
import { button as buttonStyles } from "@heroui/theme";

import { siteConfig } from "@/config/site";
import { title, subtitle } from "@/components/primitives";
import { GithubIcon } from "@/components/icons";
import { Navbar } from "@heroui/navbar";

import MultiChart from "@/components/multichart";
import { LogoButton } from "@/components/logobutton";
import VerticalCarousel from "@/components/verticalcarousel";
import { useEffect, useState } from "react";
import { isNull } from "util";

import {Spinner} from "@heroui/spinner";
import { time } from "console";


type Message = {
  id: number;
  value: string;
};

//TODO MODIFY AND IMPLEMENT
export function LiveData() {
  const [messages, setMessages] = useState<Message[]>([]);


  useEffect(() => {
    const ws = new WebSocket("ws://127.0.0.1:7000/ws/comments");

    ws.onopen = () => {
      console.log("Connected to WebSocket server");
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMessages((prev) => [...prev, data]);
    };

    ws.onclose = () => {
      console.log("Disconnected from WebSocket server");
    };

    ws.onerror = (err) => {
      console.error("WebSocket error:", err);
    };

    return () => {
      ws.close();
    };
  }, []);

  return (
    <div>
      <ul>
        {messages.map((msg, idx) => (
          <li key={idx}>{JSON.stringify(msg)}</li>
        ))}
      </ul>
    </div>
  );
}

type DataPoint = {
  date: Date;
  data1: number;
  data2: number;
  data3 : number;
};

type MyDict = { [key: string]: any };

function roundToNearestHalfHour(date: Date): Date {
  const rounded = new Date(date);
  const minutes = rounded.getMinutes();
  const seconds = rounded.getSeconds();
  const milliseconds = rounded.getMilliseconds();
  
  // Round to nearest 30 minutes
  if (minutes < 15) {
    rounded.setMinutes(0, 0, 0);
  } else if (minutes < 45) {
    rounded.setMinutes(30, 0, 0);
  } else {
    rounded.setHours(rounded.getHours() + 1);
    rounded.setMinutes(0, 0, 0);
  }
  
  return rounded;
}

function get_mean(tab : MyDict[], mean_size : number, index: number, key : string): number {

  let begin = Math.max(index-mean_size, 0);
  let sum = 0.0;

  for (let i = begin; i < index; i++) {
    sum += tab[i][key];
  }
  
  if (index < mean_size) 
  {
    return sum / (index+1);
  }
  else {
    return sum / mean_size;
  }
}


export default function Home() {

  const [data, setData] = useState<MyDict[]>([]);
  const [smaData, setSmaData] = useState<MyDict[]>([]);
  const [showSMA, setShowSMA] = useState(false);

  const [showStocks, setShowStocks] = useState(true);
  const [showMean, setShowMean] = useState(true);
  const [showSentiments, setShowSentiments] = useState(true);
  const [showPolymarket, setShowPolymarket] = useState(true);

  const [selectedSymbol, setSelectedSymbol] = useState("^NDX");

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch("http://localhost:7000/sentiments/NDX");
        if (!res.ok) {
          throw new Error(`HTTP error: ${res.status}`);
        }

        const res_stocks = await fetch("http://localhost:8000/historical/^NDX")
        if (!res_stocks.ok) {
          throw new Error(`HTTP error: ${res_stocks.status}`);
        }

        const market_json = await fetch("/marketprobability.json");

        if (!market_json.ok) throw new Error(`HTTP error: ${market_json.status}`);

        const market_data_obj = await market_json.json();
        const market_data = market_data_obj.history;
        const json = await res.json();
        
        const stocks = await res_stocks.json();
        

        const treatedData = Object.entries(json)
          .map(([date, data]) => ({
            date: new Date(date),
            data1: Number(data), 
            data2: 0,
            data3: 0
          })).sort((a, b) => a.date.getTime() - b.date.getTime());
          
        stocks.sort((a,b) => (a.datetime < b.datetime ? -1 : 1 ));

        const minLength = Math.min(treatedData.length, stocks.length);

        let finalData : Array<MyDict> = [];
        
        
          
        for (let i = 0; i < treatedData.length; i++)
        {
          for (let j = 0; j < stocks.length; j++)
          {
            const newStr : string = stocks[j].datetime;
            //const time_string : string = newStr.replace("T", "");
            const stock_time = new Date(newStr)
            const decal_stock_time = stock_time.getTime() + 2*60*60*1000
            // il faut afficher seulement les trucs avec la meme date
            const final_date = new Date(decal_stock_time);

            if (decal_stock_time == (treatedData[i].date.getTime()))
            {
              const dict : MyDict = {};
              dict["date"] = treatedData[i].date;
              dict["sentiments"] = Number(treatedData[i].data1.toPrecision(3));
              dict["stocks"] = stocks[j].open.toPrecision(7);
              
              
              
              finalData.push(dict);
            }
            
          }
          //console.debug(final_date);
        }
        market_data.sort((a,b) => (a.t < b.t ? -1 : 1 ));

        
        let j = 0;
        for (let i = 0; i < market_data.length; i++)
        {
          const timestamp = Number(market_data[i].t)*1000;
          const stock_time = new Date(timestamp)
          const rounded_date = roundToNearestHalfHour(stock_time);

          if( rounded_date.getTime() == finalData[j].date.getTime())
          {
            
            finalData[j]["polymarket TLA"] = Number(market_data[i].p)
            j+=1;
          }
          
        }
        

        for (let i = 0; i < finalData.length; i++)
        {
          finalData[i]["MA5 sentiments"] = get_mean(finalData, 3, i, "sentiments").toPrecision(3);
        }

        //dict["mean_sentiments"] = get_mean(treatedData, 3, i);

        setData(finalData);
      } catch (err) {
        console.error("Error fetching data:", err);
      }
    };

    fetchData();
  }, []);

  return (
    <section 
      className="flex flex-col items-center justify-center gap-4 lg:py-2 md:py-2 w-[85vw] h-[85vh] "
    >
          
          <div className="flex flex-row items-center justify-center gap-10 w-full h-full">
            
            <div className="bg-blue-970 flex flex-col items-center justify-center gap-5 w-full h-full rounded-xl shadow-lg border border-gray-700">
                <h2 className="text-white text-xl font-bold mt-4 ">What the market thinks about <span className="text-green-400">$NASDAQ</span>.</h2> 
               {data.length > 0 ? (
                <>
                  <MultiChart data={data} showMean={showMean} showSentiments={showSentiments} showStocks={showStocks} showPolymarket={showPolymarket}/>
                  <div className="bg-gray-900 rounded-lg p-1 mb-1 flex flex-row gap-4 justify-center shadow-md border border-gray-800">
                    

                    <LogoButton
                      src="/polymarket.png"
                      alt="Polymarket logo"
                      size={48}
                      onClick={() => setShowPolymarket(!showPolymarket)}
                    />
                    <LogoButton
                      src="/stockmarket48.png"
                      alt="Stock market logo"
                      size={48}
                      onClick={() => setShowStocks(!showStocks)}
                    />
                    <LogoButton
                      src="/crowd100.png"
                      alt="Crowd logo"
                      size={48}
                      onClick={() => setShowSentiments(!showSentiments)}
                    />
                    <LogoButton
                      src="/mean-symbol.png"
                      alt="Mean logo"
                      size={48}
                      onClick={() => setShowMean(!showMean)}
                    />
                    
                  </div>
                </>
                ) : (
                  <Spinner color="success" />
                )}
            
              

            </div>      
            
            <div className="w-1/3 h-full bg-blue-970 rounded-lg p-4 shadow-md border border-gray-800">
              <h2 className="text-white text-xl font-bold mb-4 ">What the people think about <span className="text-green-400">$NASDAQ</span>.</h2> 
              <VerticalCarousel/>
            </div>

          </div>
         
    </section>
  );
}

