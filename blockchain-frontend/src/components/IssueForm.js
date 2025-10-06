import React, { useState } from "react";
import { issueTokens } from "../services/ledgerService";

export default function IssueForm({ onDone }) {
  const [currency, setCurrency] = useState("INR");
  const [amount, setAmount] = useState("");

  const submit = async () => {
    if (!currency || !amount) return alert("Enter currency and amount");
    try {
      await issueTokens(currency.trim(), Number(amount));
      alert(`Issued ${amount} ${currency}`);
      setAmount("");
      if (onDone) onDone();
    } catch (e) {
      console.error(e);
      alert("Issue failed: " + (e?.response?.data?.error || e.message));
    }
  };

  return (
    <div className="card">
      <h3>Issue Tokens</h3>
      <div className="row">
        <label>Currency</label>
        <input value={currency} onChange={e => setCurrency(e.target.value)} />
      </div>
      <div className="row">
        <label>Amount</label>
        <input type="number" value={amount} onChange={e => setAmount(e.target.value)} />
      </div>
      <button className="primary" onClick={submit}>Issue</button>
    </div>
  );
}

