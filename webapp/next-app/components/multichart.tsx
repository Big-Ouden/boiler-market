import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';


export default function MultiChart({ data }: any) { //TODO : TYPE IT 


  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart
        data={data}
        margin={{
          top: 10,
          right: 0,
          left: 20,
          bottom: 10,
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
          label={{
              value: "Days", 
              position: "insideBottom", 
              offset: -5,
              
            }}
        />
        <YAxis yAxisId="left" 
          label={{
              angle: -90, 
              value: "Price ($)", 
              position: "insideBottom", 
              offset: -5,
            }}
        />
        <YAxis yAxisId="right" orientation="right" 
          label={{
              angle: 90,
              value: "Chance (%)", 
              position: "insideBottom", 
              offset: -5,
             
            }}
        />

        <Tooltip />
        <Line yAxisId="left" type="linear" dataKey="pv" stroke="#8884d8" activeDot={{ r: 8 }} />
        <Line yAxisId="right" type="linear" dataKey="uv" stroke="#63f33fff" activeDot={{ r: 8 }} />
      <Legend 
        verticalAlign="top" 
        align="center"          
        height={36} 
      />
      </LineChart>
    </ResponsiveContainer>
  );
}