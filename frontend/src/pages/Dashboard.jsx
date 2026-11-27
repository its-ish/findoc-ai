import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { api } from "../api/client";

const rupees = (n) =>
  Number(n).toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });

function Card({ label, value }) {
  return (
    <div className="rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
      <p className="text-xs uppercase tracking-wide text-gray-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold">{value}</p>
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/dashboard").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="text-red-600">Could not load dashboard: {error}</p>;
  if (!data) return <p className="text-gray-500">Loading...</p>;

  const recon = [
    { name: "Matched", count: data.matched },
    { name: "Mismatched", count: data.mismatched },
    { name: "Missing", count: data.missing },
    { name: "Duplicates", count: data.duplicates },
  ];

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Dashboard</h1>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <Card label="Invoices processed" value={data.invoices_processed} />
        <Card label="Taxable amount" value={rupees(data.total_taxable)} />
        <Card label="Invoice value" value={rupees(data.total_invoice_value)} />
        <Card label="Remaining advance" value={rupees(data.remaining_advance)} />
        <Card label="CGST" value={rupees(data.total_cgst)} />
        <Card label="SGST" value={rupees(data.total_sgst)} />
        <Card label="IGST" value={rupees(data.total_igst)} />
        <Card label="Needs review" value={data.needs_review} />
      </div>
      <div className="rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
        <h2 className="mb-2 text-sm font-medium text-gray-700">Latest reconciliation</h2>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={recon}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Bar dataKey="count" fill="#0284c7" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}