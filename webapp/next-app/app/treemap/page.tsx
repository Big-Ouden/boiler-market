"use client";

import { useSearchParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Treemap, ResponsiveContainer, Tooltip } from "recharts";

type StockData = {
  name: string;
  value: number;
  change: number;
};

const CustomizedContent = (props: any) => {
  const { x, y, width, height, name, value, change } = props;

  // Handle undefined change value
  const changeValue = change !== undefined ? change : 0;
  const bgColor = changeValue === 0 ? "#6b7280" : (changeValue > 0 ? "#10b981" : "#ef4444");
  const opacity = changeValue === 0 ? 0.5 : Math.min(Math.abs(changeValue) * 2, 1);

  return (
    <g>
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        style={{
          fill: bgColor,
          fillOpacity: opacity,
        }}
      />
      {width > 50 && height > 30 && name && (
        <>
          <text
            x={x + width / 2}
            y={y + height / 2 - 8}
            textAnchor="middle"
            fill="#fff"
            fontSize={16}
            fontWeight="bold"
            style={{ pointerEvents: "none", fontFamily: "system-ui, -apple-system, sans-serif" }}
            dominantBaseline="middle"
          >
            {name}
          </text>
          <text
            x={x + width / 2}
            y={y + height / 2 + 10}
            textAnchor="middle"
            fill="#fff"
            fontSize={14}
            fontWeight="600"
            style={{ pointerEvents: "none", fontFamily: "system-ui, -apple-system, sans-serif" }}
            dominantBaseline="middle"
          >
            {changeValue >= 0 ? "+" : ""}{changeValue.toFixed(2)}%
          </text>
        </>
      )}
    </g>
  );
};

const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    const changeValue = data.change !== undefined ? data.change : 0;
    return (
      <div className="rounded-lg shadow-lg bg-gray-900/95 backdrop-blur-md p-3 border border-gray-700">
        <p className="font-bold text-white">{data.name}</p>
        <p className="text-gray-300">Market Cap: ${data.value.toLocaleString()}B</p>
        <p className={`font-semibold ${changeValue >= 0 ? "text-green-400" : "text-red-400"}`}>
          Change: {changeValue >= 0 ? "+" : ""}{changeValue.toFixed(2)}%
        </p>
      </div>
    );
  }
  return null;
};

export default function TreemapPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const dateParam = searchParams.get("date");
  const [stockData, setStockData] = useState<StockData[]>([]);
  const [loading, setLoading] = useState(true);
  const [displayDate, setDisplayDate] = useState("");
  const [hasAnimated, setHasAnimated] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      if (dateParam) {
        const date = new Date(parseInt(dateParam));
        setDisplayDate(date.toLocaleString());

        // 👇 APPEL API AU LIEU DE RANDOM
        const data = await generateNasdaqData(dateParam);
        setStockData(data);
        setLoading(false);

        // Mark as animated after initial load
        setTimeout(() => setHasAnimated(true), 1000);
      }
    };

    fetchData();
  }, [dateParam]);

  // 👇 FONCTION ASYNCHRONE AVEC APPELS API RÉELS
  const generateNasdaqData = async (timestamp: string): Promise<StockData[]> => {
    // Market cap values in billions (USD) - October 2025
    const companies = [
      { ticker: "NVDA", marketCap: 3886 },
      { ticker: "MSFT", marketCap: 3650 },
      { ticker: "AAPL", marketCap: 3173 },
      { ticker: "AMZN", marketCap: 2335 },
      { ticker: "GOOGL", marketCap: 2183 },
      { ticker: "GOOG", marketCap: 2183 },
      { ticker: "META", marketCap: 1794 },
      { ticker: "AVGO", marketCap: 1269 },
      { ticker: "TSLA", marketCap: 1017 },
      { ticker: "NFLX", marketCap: 546.8 },
      { ticker: "COST", marketCap: 435.65 },
      { ticker: "ASML", marketCap: 314.63 },
      { ticker: "TMUS", marketCap: 273.36 },
      { ticker: "CSCO", marketCap: 271.62 },
      { ticker: "LIN", marketCap: 224.62 },
      { ticker: "AMD", marketCap: 223.61 },
      { ticker: "AZN", marketCap: 222.17 },
      { ticker: "INTU", marketCap: 217.76 },
      { ticker: "TXN", marketCap: 195.86 },
      { ticker: "ISRG", marketCap: 193.76 },
      { ticker: "PEP", marketCap: 187.12 },
      { ticker: "BKNG", marketCap: 185.54 },
      { ticker: "QCOM", marketCap: 178.23 },
      { ticker: "ADBE", marketCap: 160.90 },
      { ticker: "AMGN", marketCap: 159.62 },
      { ticker: "HON", marketCap: 153.91 },
      { ticker: "AMAT", marketCap: 152.48 },
      { ticker: "PDD", marketCap: 147.06 },
      { ticker: "GILD", marketCap: 138.71 },
      { ticker: "MU", marketCap: 136.86 },
      { ticker: "VRTX", marketCap: 135 },
      { ticker: "PANW", marketCap: 130 },
      { ticker: "SBUX", marketCap: 125 },
      { ticker: "ADP", marketCap: 120 },
      { ticker: "MDLZ", marketCap: 115 },
      { ticker: "LRCX", marketCap: 110 },
      { ticker: "REGN", marketCap: 105 },
      { ticker: "CMCSA", marketCap: 180 },
      { ticker: "INTC", marketCap: 100 },
      { ticker: "SNPS", marketCap: 95 },
      { ticker: "CDNS", marketCap: 90 },
      { ticker: "MELI", marketCap: 92 },
      { ticker: "KLAC", marketCap: 88 },
      { ticker: "ABNB", marketCap: 95 },
      { ticker: "CRWD", marketCap: 85 },
      { ticker: "MAR", marketCap: 82 },
      { ticker: "NXPI", marketCap: 80 },
      { ticker: "CTAS", marketCap: 78 },
      { ticker: "MRVL", marketCap: 75 },
      { ticker: "ORLY", marketCap: 72 },
      { ticker: "ADSK", marketCap: 70 },
      { ticker: "FTNT", marketCap: 68 },
      { ticker: "CSX", marketCap: 75 },
      { ticker: "DASH", marketCap: 65 },
      { ticker: "WDAY", marketCap: 72 },
      { ticker: "PCAR", marketCap: 60 },
      { ticker: "MNST", marketCap: 58 },
      { ticker: "ROP", marketCap: 56 },
      { ticker: "PAYX", marketCap: 54 },
      { ticker: "CPRT", marketCap: 52 },
      { ticker: "AEP", marketCap: 55 },
      { ticker: "ROST", marketCap: 58 },
      { ticker: "ODFL", marketCap: 52 },
      { ticker: "KDP", marketCap: 50 },
      { ticker: "FAST", marketCap: 48 },
      { ticker: "EA", marketCap: 45 },
      { ticker: "KHC", marketCap: 42 },
      { ticker: "DXCM", marketCap: 40 },
      { ticker: "BKR", marketCap: 38 },
      { ticker: "CTSH", marketCap: 46 },
      { ticker: "VRSK", marketCap: 44 },
      { ticker: "GEHC", marketCap: 42 },
      { ticker: "XEL", marketCap: 40 },
      { ticker: "EXC", marketCap: 48 },
      { ticker: "TEAM", marketCap: 50 },
      { ticker: "CCEP", marketCap: 38 },
      { ticker: "LULU", marketCap: 52 },
      { ticker: "IDXX", marketCap: 48 },
      { ticker: "CSGP", marketCap: 35 },
      { ticker: "ZS", marketCap: 32 },
      { ticker: "ANSS", marketCap: 36 },
      { ticker: "TTWO", marketCap: 34 },
      { ticker: "ON", marketCap: 32 },
      { ticker: "DDOG", marketCap: 30 },
      { ticker: "CDW", marketCap: 32 },
      { ticker: "GFS", marketCap: 30 },
      { ticker: "BIIB", marketCap: 35 },
      { ticker: "ILMN", marketCap: 26 },
      { ticker: "WBD", marketCap: 24 },
      { ticker: "MDB", marketCap: 28 },
      { ticker: "FANG", marketCap: 50 },
      { ticker: "MRNA", marketCap: 32 },
      { ticker: "WBA", marketCap: 18 },
      { ticker: "ZM", marketCap: 22 },
      { ticker: "ALGN", marketCap: 24 },
      { ticker: "LCID", marketCap: 14 },
      { ticker: "RIVN", marketCap: 18 },
      { ticker: "ENPH", marketCap: 20 },
      { ticker: "SGEN", marketCap: 26 },
      { ticker: "OKTA", marketCap: 19 },
      { ticker: "SNOW", marketCap: 40 },
      { ticker: "NET", marketCap: 32 }
    ];

    const promises = companies.map(async (company) => {
    try {
      // 👇 Ajouter un timeout pour éviter les requêtes qui traînent
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000); // 5s timeout

      const res = await fetch(
        `http://localhost:8000/change/${company.ticker}?timestamp=${timestamp}`,
        { signal: controller.signal }
      );

      clearTimeout(timeoutId);

      if (!res.ok) {
        // 👇 Log silencieux au lieu de warn
        console.debug(`No data for ${company.ticker}`);
        return {
          name: company.ticker,
          value: company.marketCap,
          change: 0,
        };
      }

      const data = await res.json();

      return {
        name: company.ticker,
        value: company.marketCap,
        change: data.change_percent,
      };
    } catch (err) {
      // 👇 Gestion d'erreur silencieuse
      if (err instanceof Error && err.name === 'AbortError') {
        console.debug(`Timeout for ${company.ticker}`);
      } else {
        console.debug(`Error for ${company.ticker}:`, err);
      }

      return {
        name: company.ticker,
        value: company.marketCap,
        change: 0,
      };
    }
  });

  return Promise.all(promises);
};

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-background">
        <div className="text-xl text-white">Loading treemap data...</div>
      </div>
    );
  }

  return (
    <section className="flex flex-col items-center justify-center gap-4 w-full h-[85vh]">
      <div className="bg-blue-970 flex flex-col items-center justify-center gap-5 w-full h-full rounded-xl shadow-lg border border-gray-700 p-6">
        <div className="w-full flex items-center justify-between mb-2">
          <button
            onClick={() => router.back()}
            className="px-4 py-2 bg-gray-800 hover:bg-gray-700 text-white rounded-lg border border-gray-600 transition-colors"
          >
            ← Back
          </button>
          <div className="flex-1 text-center">
            <h1 className="text-3xl font-bold text-white">
              What the market thinks about <span className="text-green-400">$NASDAQ</span>
            </h1>
            <p className="text-gray-400 mt-1">Date: {displayDate}</p>
          </div>
          <div className="w-24"></div>
        </div>

        <p className="text-sm text-gray-400">
          Green indicates positive change, red indicates negative change, grey indicates no change.
          Intensity represents magnitude of change. Square sizes are proportional to market capitalization.
        </p>

        <div className="flex-1 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <Treemap
              data={stockData}
              dataKey="value"
              stroke="#1f2937"
              fill="#8884d8"
              content={<CustomizedContent />}
              isAnimationActive={!hasAnimated}
              animationDuration={800}
              animationBegin={0}
              animationEasing="ease-out"
              style={{ shapeRendering: "crispEdges", textRendering: "geometricPrecision" }}
            >
              <Tooltip content={<CustomTooltip />} />
            </Treemap>
          </ResponsiveContainer>
        </div>
      </div>
    </section>
  );
}
