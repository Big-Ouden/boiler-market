import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { useRouter } from "next/navigation";

type DataPoint = {
  date: Date;
  data1: number;
  data2: number;
};
type MyDict = { [key: string]: Number };

type MultiChartProps = {
  data: MyDict[];
  showStocks?: boolean;
  showMean?: boolean;
  showSentiments?: boolean;
  showPolymarket?: boolean;
};

function CustomTooltip({ active, payload, label }: any) {
  if (active && payload && payload.length) {
    const date = new Date(label);
    const day = date.getDate().toString().padStart(2, "0");
    const month = (date.getMonth() + 1).toString().padStart(2, "0");
    const year = date.getFullYear();
    const hours = date.getHours().toString().padStart(2, "0");
    const minutes = date.getMinutes().toString().padStart(2, "0");

    const formattedDate = `${day}/${month}/${year} ${hours}:${minutes}`;

    return (
      <div className="rounded-lg shadow-lg bg-white/90 backdrop-blur-md p-3 border border-gray-200">
        <p className="font-semibold text-gray-800 mb-2">{formattedDate}</p>
        {payload.map((entry: any, index: number) => (
          <div key={`tooltip-${index}`} className="flex justify-between gap-3">
            <span
              className="inline-block w-3 h-3 rounded-full"
              style={{ backgroundColor: entry.color }}
            ></span>
            <span className="text-gray-700 font-medium">{entry.name}:</span>
            <span className="font-bold text-gray-900">{entry.value}</span>
          </div>
        ))}
        <p className="text-xs text-gray-500 mt-2 italic">Click to view treemap</p>
      </div>
    );
  }
  return null;
}

export default function MultiChart({ data, showMean=true, showSentiments=true, showStocks=true, showPolymarket=true }: MultiChartProps, ) {
  
  const router = useRouter();
  let legends : Array<string> = [];
  for (let key in data[0]) {
    legends.push(key);
  }

  const handleDotClick = (dataPoint: any) => {
    const date = new Date(dataPoint.date);
    const timestamp = date.getTime();
    router.push(`/treemap?date=${timestamp}`);
  };

  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart
        data={data}
        margin={{
          top: 20,
          right: 30,
          left: 40,
          bottom: 30,
        }}
      >
        <CartesianGrid strokeDasharray="3 3" opacity={0.3} />

        <XAxis
          domain={['auto', 'auto']}
          dataKey="date"
          interval={6}
          tickFormatter={(date) => {
            const day = date.getDate();
            const month = date.getMonth() + 1;
            return `${day}/${month}`;
          }}
          tick={{ fontSize: 14, fontWeight: 500, fill: "#b3b3b3ff" }}
          label={{
            value: "Days",
            position: "insideBottom",
            offset: -10,
            fontSize: 16,
            fontWeight: 600,
            fill: "#b3b3b3ff",
          }}
        />

        <YAxis
          domain={['auto', 'auto']}
          yAxisId="left"
          tick={{ fontSize: 14, fontWeight: 500, fill: "#b3b3b3ff" }}
          label={{
            angle: -90,
            value: "Chance (%)",
            position: "insideLeft",
            offset: 0,
            fontSize: 16,
            fontWeight: 600,
            fill: "#b3b3b3ff",
          }}
        />

        {showStocks && (
        <YAxis
          domain={['auto', 'auto']}
          yAxisId="right"
          orientation="right"
          tick={{ fontSize: 14, fontWeight: 500, fill: "#b3b3b3ff" }}
          label={{
            angle: 90,
            value: "Open price ($)",
            position: "insideRight",
            offset: -5,
            fontSize: 16,
            fontWeight: 600,
            fill: "#b3b3b3ff",
          }}
        />
        )}

        <Tooltip content={<CustomTooltip />} cursor={{ stroke: "#aaa", strokeDasharray: "4 4" }} />

        <Legend
          verticalAlign="top"
          align="center"
          height={40}
          wrapperStyle={{ fontSize: 14, fontWeight: 600, color: "#333" }}
        />

          {showSentiments && (
          <Line
            yAxisId="left"
            type="monotone"
            dataKey={legends[1]}
            stroke="#8884d8"
            strokeWidth={2}
            dot={{
                r: 0.5,
                stroke: "#fff",
                strokeWidth: 2,
            }}
            activeDot={{
                r: 3,
                stroke: "#8884d8",
                strokeWidth: 3,
                fill: "#fff",
                style: { filter: "drop-shadow(0 0 6px #8884d8)" },
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            />
          )}
          {showMean && (
          <Line
            yAxisId="left"
            type="monotone"
            dataKey={legends[4]}
            stroke="#ce872bff"
            strokeWidth={2}
            dot={{
                r: 0.5,
                stroke: "#fff",
                strokeWidth: 2,
            }}
            activeDot={{
                r: 3,
                stroke: "#8884d8",
                strokeWidth: 3,
                fill: "#fff",
                style: { filter: "drop-shadow(0 0 6px #8884d8)" },
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            />
          )}
          {showStocks && (
            <Line
            yAxisId="right"
            type="monotone"
            dataKey={legends[2]}
            stroke="#63f33f"
            strokeWidth={2}
            dot={{
                r: 0.5,
                stroke: "#fff",
                strokeWidth: 2,
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            activeDot={{
                r: 3,
                stroke: "#63f33f",
                strokeWidth: 3,
                fill: "#fff",
                style: { filter: "drop-shadow(0 0 6px #63f33f)" },
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            />
          )}
          {showPolymarket && (
            <Line
            yAxisId="left"
            type="monotone"
            dataKey={legends[3]}
            stroke="#126ee7ff"
            strokeWidth={2}
            dot={{
                r: 0.5,
                stroke: "#fff",
                strokeWidth: 2,
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            activeDot={{
                r: 3,
                stroke: "#126ee7ff",
                strokeWidth: 3,
                fill: "#fff",
                style: { filter: "drop-shadow(0 0 6px #126ee7ff)" },
            cursor: "pointer",
            onClick: (e: any, payload: any) => handleDotClick(payload.payload),
            }}
            />
          )}
      </LineChart>
    </ResponsiveContainer>
  );
}
