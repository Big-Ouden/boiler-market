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
      <h2>Live Data</h2>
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
};

export default function Home() {

  const [data, setData] = useState<DataPoint[]>([]);
  const [smaData, setSmaData] = useState<DataPoint[]>([]);
  const [showSMA, setShowSMA] = useState(false);


  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await fetch("http://localhost:7000/sentiments/NASDAQ");
        if (!res.ok) {
          throw new Error(`HTTP error: ${res.status}`);
        }

        const res_stocks = await fetch("http://localhost:8000/historical/^NDX")
        if (!res_stocks.ok) {
          throw new Error(`HTTP error: ${res_stocks.status}`);
        }

        const json = await res.json();
        
        const stocks = await res_stocks.json();

        console.debug(stocks)
        console.debug(json)
        const treatedData = Object.entries(json)
          .map(([date, data]) => ({
            date: new Date(date),
            data1: Number(data), 
            data2: Number(data)
          })).sort((a, b) => a.date.getTime() - b.date.getTime());
          
        stocks.sort((a,b) => (a.datetime < b.datetime ? -1 : 1 ));
        
        console.debug(stocks);
        const minLength = Math.min(treatedData.length, stocks.length);
        let finalData : Array<DataPoint> = [];

        for (let i = 0; i < minLength; i++)
        { 
          const newStr : string = stocks[i].datetime;
          const time_string : string = newStr.replace("T", "");
          const stock_time = new Date(time_string)
          // il faut afficher seulement les trucs avec la meme date
          if(treatedData[i].date.getTime() != (stock_time.getTime()- 30*60*1000)) // - 30 min
          {
            console.debug(stocks[i]);
          }
          finalData.push({
          date: treatedData[i].date,
          data1: treatedData[i].data1,
          data2: stocks[i].open,
        });
        }

        setData(finalData);
      } catch (err) {
        console.error("Error fetching data:", err);
      }
    };

    fetchData();
  }, []);

  return (
    <section 
      className="flex flex-col items-center justify-center gap-4 py-8 md:py-10 w-[85vw] h-[85vh]"
    >
          <div className="flex flex-row items-center justify-center gap-10 w-full h-full">

            <div className="flex flex-col items-center justify-center gap-5 w-full h-full">

               {data.length > 0 ? (
                  <MultiChart data={data} />
                ) : (
                  <p>Loading data…</p>
                )}
            
              <div className="bg-gray-800 rounded-lg">
                

                <LogoButton
                  src="/polymarket.png"
                  alt="Polymarket logo"
                  size={48}
                />
                <LogoButton
                  src="/stockmarket48.png"
                  alt="Stock market logo"
                  size={48}
                />
                <LogoButton
                  src="/crowd50.png"
                  alt="Crowd logo"
                  size={48}
                />
              </div>


              
            </div>      
            
          <div className="w-1/3 h-full">
            <VerticalCarousel/>
          </div>

          </div>
         
    </section>
  );
}

