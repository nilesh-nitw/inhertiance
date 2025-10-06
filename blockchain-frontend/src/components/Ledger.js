import React, { useEffect, useState } from "react";
import { ResponsiveContainer, BarChart, XAxis, YAxis, Tooltip, Bar } from "recharts";
import { fetchLedger } from "../services/ledgerService";

export default function Ledger() {
  const [ledger, setLedger] = useState([]);
  const [chartData, setChartData] = useState([]);

  useEffect(() => {
    async function loadLedger() {
      try {
        const data = await fetchLedger();
        setLedger(data.ledger || []); // <-- important, use data.ledger

        // Compute balances per currency for chart
        const balances = {};
        (data.ledger || []).forEach(tx => {
          if (tx.type === "ISSUE") {
            const cur = tx.details.currency;
            balances[cur] = (balances[cur] || 0) + tx.details.amount;
          } else if (tx.type === "SWAP") {
            const fromCur = tx.details.from_currency;
            const toCur = tx.details.to_currency;
            balances[fromCur] = (balances[fromCur] || 0) - tx.details.amount;
            balances[toCur] = (balances[toCur] || 0) + tx.details.amount;
          }
        });

        const chartArr = Object.keys(balances).map(cur => ({
          name: cur,
          value: balances[cur]
        }));

        setChartData(chartArr);

      } catch (err) {
        console.error("Error fetching ledger:", err);
      }
    }

    loadLedger();
  }, []);

  return (
    <div>
      <h3>Ledger (most recent first)</h3>
      <div className="ledger-table-wrap">
        <table className="ledger-table">
          <thead>
            <tr>
              <th>ID</th><th>Type</th><th>Details</th><th>Timestamp</th><th>Sig</th>
            </tr>
          </thead>
          <tbody>
            {ledger.length === 0 ? (
              <tr><td colSpan={5}>No transactions yet</td></tr>
            ) : (
              ledger.map((tx, i) => (
                <tr key={i}>
                  <td>{tx.id || tx.signature?.slice(0,8) || i}</td>
                  <td>{tx.type}</td>
                  <td><pre style={{margin:0}}>{JSON.stringify(tx.details, null, 2)}</pre></td>
                  <td>{new Date(tx.timestamp).toLocaleString()}</td>
                  <td style={{fontFamily:"monospace"}}>{tx.signature ? tx.signature.slice(0,10) : ""}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <h4>Balances</h4>
      <div style={{ width: "100%", height: 220 }}>
        {chartData.length === 0 ? (
          <div>No chart data</div>
        ) : (
          <ResponsiveContainer>
            <BarChart data={chartData}>
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#4caf50" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}

