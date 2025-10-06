import React, { useState } from "react";
import { swapTokens } from "../services/ledgerService";

export default function SwapForm({ onDone }) {
  const [fromCurrency, setFromCurrency] = useState("INR");
  const [toCurrency, setToCurrency] = useState("USD");
  const [amount, setAmount] = useState("");

  const submit = async () => {
    if (!fromCurrency || !toCurrency || !amount) return alert("Fill all fields");
    try {
      await swapTokens(fromCurrency.trim(), toCurrency.trim(), Number(amount));
      alert(`Swapped ${amount} ${fromCurrency} → ${toCurrency}`);
      setAmount("");
      if (onDone) onDone();
    } catch (e) {
      console.error(e);
      alert("Swap failed: " + (e?.response?.data?.reason || e?.message || "unknown"));
    }
  };

  return (
    <div className="card">
      <h3>Atomic Swap</h3>
      <div className="row">
        <label>From</label>
        <input value={fromCurrency} onChange={e => setFromCurrency(e.target.value)} />
      </div>
      <div className="row">
        <label>To</label>
        <input value={toCurrency} onChange={e => setToCurrency(e.target.value)} />
      </div>
      <div className="row">
        <label>Amount</label>
        <input type="number" value={amount} onChange={e => setAmount(e.target.value)} />
      </div>
      <button className="primary" onClick={submit}>Swap</button>
    </div>
  );
}

