import { useState } from "react";

import { api } from "../api/client";

const BADGE = {
  MATCHED: "bg-green-100 text-green-800",
  AMOUNT_MISMATCH: "bg-red-100 text-red-800",
  MISSING_IN_STATEMENT: "bg-amber-100 text-amber-800",
  MISSING_IN_REGISTER: "bg-amber-100 text-amber-800",
  DUPLICATE: "bg-purple-100 text-purple-800",
  REVIEW_SUPPLIER_NAME: "bg-sky-100 text-sky-800",
};

export default function Reconciliation() {
  const [register, setRegister] = useState(null);
  const [statement, setStatement] = useState(null);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function run(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const form = new FormData();
      form.append("register", register);
      form.append("statement", statement);
      const { run_id } = await api("/reconciliation/run", { method: "POST", body: form });
      setResult(await api(`/reconciliation/${run_id}`));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Supplier reconciliation</h1>
      <form onSubmit={run} className="flex flex-wrap items-end gap-4 rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
        <label className="text-sm">
          Purchase register (.xlsx / .csv)
          <input type="file" accept=".xlsx,.csv" className="mt-1 block text-sm"
            onChange={(e) => setRegister(e.target.files[0] || null)} />
        </label>
        <label className="text-sm">
          Supplier statement (.xlsx / .csv)
          <input type="file" accept=".xlsx,.csv" className="mt-1 block text-sm"
            onChange={(e) => setStatement(e.target.files[0] || null)} />
        </label>
        <button disabled={!register || !statement || busy}
          className="rounded bg-sky-600 px-4 py-2 text-sm text-white disabled:opacity-50">
          {busy ? "Comparing..." : "Run reconciliation"}
        </button>
      </form>
      {error && <p className="text-sm text-red-600">{error}</p>}

      {result && (
        <>
          <div className="flex flex-wrap gap-2 text-sm">
            {Object.entries(result.summary).map(([status, n]) => (
              <span key={status} className={`rounded px-2 py-1 ${BADGE[status] || ""}`}>
                {status.replaceAll("_", " ").toLowerCase()}: {n}
              </span>
            ))}
          </div>
          <table className="w-full rounded-lg bg-white text-left text-sm shadow-sm ring-1 ring-gray-200">
            <thead className="text-xs uppercase text-gray-500">
              <tr>
                <th className="p-3">Status</th>
                <th className="p-3">Supplier (original)</th>
                <th className="p-3">Invoice</th>
                <th className="p-3">Reason</th>
              </tr>
            </thead>
            <tbody>
              {result.rows.map((r, i) => (
                <tr key={i} className="border-t border-gray-100 align-top">
                  <td className="p-3">
                    <span className={`rounded px-2 py-1 text-xs ${BADGE[r.status] || ""}`}>
                      {r.status.replaceAll("_", " ")}
                    </span>
                  </td>
                  <td className="p-3">
                    {r.supplier_original}
                    <div className="text-xs text-gray-500">key: {r.supplier_normalized}</div>
                  </td>
                  <td className="p-3">{r.invoice_number}</td>
                  <td className="p-3">{r.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}