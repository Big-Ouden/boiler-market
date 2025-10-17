import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

type DataPoint = {
  date: Date;
  data1: number;
  data2: number;
};

type MultiChartProps = {
  data: DataPoint[];
};

export default function MultiChart({ data }: MultiChartProps) {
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
        <CartesianGrid strokeDasharray="3 3" />

        <XAxis
          dataKey="date"
          tickFormatter={(date) => {
            const day = date.getDate();
            const month = date.getMonth() + 1;
            return `${day}/${month}`;
          }}
          tick={{ fontSize: 14, fontWeight: 500, fill: '#333' }}
          label={{
            value: 'Days',
            position: 'insideBottom',
            offset: -10,
            fontSize: 16,
            fontWeight: 600,
            fill: '#333',
          }}
        />

        <YAxis
          yAxisId="left"
          tick={{ fontSize: 14, fontWeight: 500, fill: '#333' }}
          label={{
            angle: -90,
            value: 'Price ($)',
            position: 'insideLeft',
            offset: 10,
            fontSize: 16,
            fontWeight: 600,
            fill: '#333',
          }}
        />

        <YAxis
          yAxisId="right"
          orientation="right"
          tick={{ fontSize: 14, fontWeight: 500, fill: '#333' }}
          label={{
            angle: 90,
            value: 'Chance (%)',
            position: 'insideRight',
            offset: 10,
            fontSize: 16,
            fontWeight: 600,
            fill: '#333',
          }}
        />

        <Tooltip
          contentStyle={{ fontSize: 14, backgroundColor: '#fff', borderRadius: 8 }}
          labelStyle={{ fontSize: 14, fontWeight: 600 }}
        />

        <Legend
          verticalAlign="top"
          align="center"
          height={40}
          wrapperStyle={{ fontSize: 14, fontWeight: 600, color: '#333' }}
        />

        <Line
          yAxisId="left"
          type="linear"
          dataKey="data1"
          stroke="#8884d8"
          strokeWidth={2}
          activeDot={{ r: 6 }}
        />
        <Line
          yAxisId="right"
          type="linear"
          dataKey="data2"
          stroke="#63f33f"
          strokeWidth={2}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
