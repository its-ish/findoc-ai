import { useEffect, useState } from "react";

import { api } from "../api/client";

const FIELDS = [
  ["supplier_name", "Supplier"],
  ["gstin", "GSTIN"],
  ["invoice_number", "Invoice no."],
  ["invoice_date", "Date (YYYY-MM-DD)"],
  ["taxable_amount", "Taxable"],
  ["cgst", "CGST"],
  ["sgst", "SGST"],
  ["igst", "IGST"],
  ["invoice_total", "Total"],
];
const MONEY = ["taxable_amount", "cgst", "sgst", "igst", "invoice_total"];

function Editor({ invoice, onSaved }) {
  const [form, setForm] = useState(() =>
    Object.fromEntries(FIELDS.map(([k]) => [k, invoice[k] ?? ""]))
  );
  const [validation, setValidation] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api(`/invoices/${invoice.id}/validate`).then(setValidation).catch((e) => setError(e.message));
  }, [invoice.id]);

  async function save() {
    setError("");
    const body = {};
    for (const [key] of FIELDS) {
      const value = form[key];
      body[key] = value === "" ? null : value;
    }
    try {
      const result = await api(`/invoices/${invoice.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      setValidation(result.validation);
      onSaved();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="space-y-3 border-t border-gray-100 bg-gray-50 p-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
        {FIELDS.map(([key, label]) => (
          <label key={key} className="text-xs text-gray-600">
            {label}
            <input
              value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })}
              className={`mt-1 w-full rounded border border-gray-300 bg-white p-2 text-sm text-gray-900 ${
                MONEY.includes(key) ? "text-right" : ""
              }`}
            />
          </label>
        ))}
      </div>
      <button onClick={save} className="rounded bg-sky-600 px-4 py-2 text-sm text-white">
        Save and re-validate
      </button>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {validation && (
        <div className="text-sm">
          <p className={validation.is_valid ? "text-green-700" : "text-red-700"}>
            {validation.is_valid ? "Arithmetic checks passed." : "Problems found:"}
          </p>
          <ul className="list-disc pl-5">
            {validation.issues.map((i) => (
              <li key={i.code} className={i.severity === "error" ? "text-red-700" : "text-amber-700"}>
                {i.message}
              </li>
            ))}
          </ul>
          <p className="mt-1 text-xs text-gray-500">{validation.note}</p>
        </div>
      )}
    </div>
  );
}

export default function Invoices() {
  const [invoices, setInvoices] = useState([]);
  const [openId, setOpenId] = useState(null);
  const [error, setError] = useState("");

  const load = () => api("/invoices").then(setInvoices).catch((e) => setError(e.message));
  useEffect(() => {
    load();
  }, []);

  if (error) return <p className="text-red-600">Could not load invoices: {error}</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Invoices</h1>
      <div className="rounded-lg bg-white shadow-sm ring-1 ring-gray-200">
        <div className="grid grid-cols-5 p-3 text-xs uppercase text-gray-500">
          <span>Supplier</span>
          <span>Invoice no.</span>
          <span className="text-right">Total</span>
          <span className="text-center">Reviewed</span>
          <span />
        </div>
        {invoices.map((inv) => (
          <div key={inv.id}>
            <div className="grid grid-cols-5 items-center border-t border-gray-100 p-3 text-sm">
              <span>{inv.supplier_name}</span>
              <span>{inv.invoice_number}</span>
              <span className="text-right">{inv.invoice_total}</span>
              <span className="text-center">{inv.is_reviewed ? "Yes" : "No"}</span>
              <button
                onClick={() => setOpenId(openId === inv.id ? null : inv.id)}
                className="justify-self-end text-sky-700 hover:underline"
              >
                {openId === inv.id ? "Close" : "Review"}
              </button>
            </div>
            {openId === inv.id && <Editor invoice={inv} onSaved={load} />}
          </div>
        ))}
      </div>
    </div>
  );
}