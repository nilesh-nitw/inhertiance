import React, { useEffect, useState } from "react";
import axios from "axios";

const API_BASE = "https://blockchain-app-251617923945.asia-south1.run.app";

const PropertyBoard = () => {
  const [properties, setProperties] = useState([]);

  const fetchProperties = async () => {
    try {
      const res = await axios.get(`${API_BASE}/ledger`); // or /properties if you make a dedicated endpoint
      // Filter only TRANSFER_ASSET blocks
      const assets = res.data.ledger.filter(block => block.type === "TRANSFER_ASSET");
      setProperties(assets);
    } catch (err) {
      console.error("Error fetching properties", err);
    }
  };

  useEffect(() => {
    fetchProperties();
    const interval = setInterval(fetchProperties, 5000); // update every 5 sec
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="card">
      <h2>🏠 Digital Properties / Assets</h2>
      {properties.length === 0 ? (
        <p>No assets transferred yet.</p>
      ) : (
        properties.map((asset) => (
          <div key={asset.id} className="property-card">
            <h3>{asset.details.property_type} - {asset.details.property_id}</h3>
            <p><strong>Owner:</strong> {asset.details.owner}</p>
            <p><strong>Transfer Date:</strong> {asset.details.transfer_date}</p>
            <p><strong>Document Hash:</strong> {asset.details.document_hash}</p>
            <p><strong>Heirs & Shares:</strong></p>
            <ul>
              {asset.details.heirs.map((heir, index) => (
                <li key={index}>
                  {heir.name} - {heir.share * 100}% - Tokens: {heir.tokens} - Valuation: ${heir.valuation}
                </li>
              ))}
            </ul>
          </div>
        ))
      )}
    </div>
  );
};

export default PropertyBoard;

