import axios from "axios";

// default to your Cloud Run URL, but allow override with REACT_APP_API_URL
const API_BASE = process.env.REACT_APP_API_URL || "https://blockchain-app-251617923945.asia-south1.run.app";

export const fetchLedger = async () => {
  const res = await axios.get(`${API_BASE}/ledger`);
  return res.data;
};

export const issueTokens = async (currency, amount) => {
  const res = await axios.post(`${API_BASE}/issue`, { currency, amount });
  return res.data;
};

export const swapTokens = async (from_currency, to_currency, amount) => {
  const res = await axios.post(`${API_BASE}/swap`, { from_currency, to_currency, amount });
  return res.data;
};

