import { useEffect, useState } from "react";

import { api } from "../api/client";

const rupees = (n) =>
  Number(n).toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });

const EMPTY = { supplier_name: "", entry_type: "received", amount: "", reference: "" };

export default function Advances() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");

  const load = () => api("/advances/summary").then(setRows).catch((e) => setError(e.message));
  useEffect(() => {
    load();
  }, []);

  async function add(event) {
    event.preventDefault();
    setError("");
    try {
      await api("/advances", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          supplier_name: form.supplier_name,
          entry_type: form.entry_type,
          amount: form.amount,
          reference: form.reference || null,
        }),
      });
      setForm(EMPTY);
      await load();
    } catch (e) {
      setError(e.message);
    }
  }

  const input = "rounded border border-gray-300 bg-white p-2 text-sm";

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Advance reconciliation</h1>
      <form onSubmit={add} className="flex flex-wrap items-end gap-3 rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
        <input required placeholder="Supplier name" className={input} value={form.supplier_name}
          onChange={(e) => setForm({ ...form, supplier_name: e.target.value })} />
        <select className={input} value={form.entry_type}
          onChange={(e) => setForm({ ...form, entry_type: e.target.value })}>
          <option value="received">Advance received</option>
          <option value="adjusted">Advance adjusted</option>
        </select>
        <input required type="number" min="0.01" step="0.01" placeholder="Amount" className={input}
          value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
        <input placeholder="Reference (optional)" className={input} value={form.reference}
          onChange={(e) => setForm({ ...form, reference: e.target.value })} />
        <button className="rounded bg-sky-600 px-4 py-2 text-sm text-white">Add entry</button>
      </form>
      {error && <p className="text-sm text-red-600">{error}</p>}

      <table className="w-full rounded-lg bg-white text-left text-sm shadow-sm ring-1 ring-gray-200">
        <thead className="text-xs uppercase text-gray-500">
          <tr>
            <th className="p-3">Supplier</th>
            <th className="p-3 text-right">Received</th>
            <th className="p-3 text-right">Adjusted</th>
            <th className="p-3 text-right">Remaining</th>
            <th className="p-3 text-right">Outstanding</th>
            <th className="p-3">Flags</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.supplier_name} className="border-t border-gray-100">
              <td className="p-3">{r.supplier_name}</td>
              <td className="p-3 text-right">{rupees(r.total_received)}</td>
              <td className="p-3 text-right">{rupees(r.total_adjusted)}</td>
              <td className="p-3 text-right font-medium">{rupees(r.remaining_advance)}</td>
              <td className="p-3 text-right">{rupees(r.outstanding_amount)}</td>
              <td className="p-3 text-red-700">{r.issues.join(", ")}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-xs text-gray-500">
        Outstanding = total invoiced to the supplier minus advance adjusted. A negative value means more
        was adjusted than invoiced.
      </p>
    </div>
  );
}