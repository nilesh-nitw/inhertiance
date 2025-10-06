import React, { useEffect, useState, useCallback } from "react";
import Ledger from "./components/Ledger";
import IssueForm from "./components/IssueForm";
import SwapForm from "./components/SwapForm";
import BalanceBoard from "./components/BalanceBoard";
import PropertyBoard from "./components/PropertyBoard";
import { fetchLedger } from "./services/ledgerService";

function App() {
  const [ledger, setLedger] = useState([]);
  const [chartData, setChartData] = useState([]);

  // Update ledger and chart
  const updateLedger = useCallback((newLedger) => {
    const sortedLedger = [...newLedger].reverse(); // Most recent first
    setLedger(sortedLedger);

    // Calculate chart data
    const balances = {};
    sortedLedger.forEach((tx) => {
      if (tx.type === "ISSUE") {
        balances[tx.details.currency] =
          (balances[tx.details.currency] || 0) + tx.details.amount;
      } else if (tx.type === "SWAP") {
        balances[tx.details.from_currency] =
          (balances[tx.details.from_currency] || 0) - tx.details.amount;
        balances[tx.details.to_currency] =
          (balances[tx.details.to_currency] || 0) + tx.details.amount;
      }
    });

    setChartData(
      Object.entries(balances).map(([name, value]) => ({ name, value }))
    );
  }, []);

  // Load ledger initially and poll every 5 seconds
  useEffect(() => {
    const loadLedger = async () => {
      try {
        const response = await fetchLedger();
        updateLedger(response.ledger);
      } catch (err) {
        console.error("Error loading ledger:", err);
      }
    };

    loadLedger();
    const interval = setInterval(loadLedger, 5000); // Refresh every 5s
    return () => clearInterval(interval);
  }, [updateLedger]); // ✅ include updateLedger safely

  return (
    <div className="app-container">
      {/* Forms */}
      <IssueForm updateLedger={updateLedger} />
      <SwapForm updateLedger={updateLedger} />

      {/* Boards */}
      <BalanceBoard />
      <PropertyBoard />

      {/* Full Ledger */}
      <Ledger ledger={ledger} chartData={chartData} />
    </div>
  );
}

export default App;

