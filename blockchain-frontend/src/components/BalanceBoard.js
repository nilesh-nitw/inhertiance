import React, { useEffect, useState } from "react";
import axios from "axios";

const API_BASE = "https://blockchain-app-251617923945.asia-south1.run.app";

const BalanceBoard = () => {
  const [balances, setBalances] = useState({});

  const fetchBalances = async () => {
    try {
      const res = await axios.get(`${API_BASE}/balances`);
      setBalances(res.data.balances);
    } catch (err) {
      console.error("Error fetching balances", err);
    }
  };

  useEffect(() => {
    fetchBalances();
    const interval = setInterval(fetchBalances, 2000); // every 2 sec
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="card">
      <h2>💰 Currency Balances</h2>
      <table>
        <thead>
          <tr><th>Currency</th><th>Balance</th></tr>
        </thead>
        <tbody>
          {Object.entries(balances).map(([cur, val]) => (
            <tr key={cur}>
              <td>{cur}</td>
              <td>{val}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default BalanceBoard;

