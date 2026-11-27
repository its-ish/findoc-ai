import { useState } from "react";

import { api } from "../api/client";

const EXAMPLES = [
  "What is the total taxable amount?",
  "Which invoices have mismatched GST amounts?",
  "Which supplier has the highest billing?",
  "What is the remaining advance?",
  "How many invoices are missing?",
];

export default function Assistant() {
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask(q) {
    setBusy(true);
    setError("");
    setReply(null);
    try {
      setReply(
        await api("/assistant/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: q }),
        })
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Financial assistant</h1>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          ask(question);
        }}
        className="flex gap-3"
      >
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about your invoices, reconciliation or advances"
          className="flex-1 rounded border border-gray-300 bg-white p-2 text-sm"
        />
        <button disabled={busy || question.length < 3}
          className="rounded bg-sky-600 px-4 py-2 text-sm text-white disabled:opacity-50">
          {busy ? "Thinking..." : "Ask"}
        </button>
      </form>
      <div className="flex flex-wrap gap-2">
        {EXAMPLES.map((q) => (
          <button key={q} onClick={() => { setQuestion(q); ask(q); }}
            className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-700 hover:bg-gray-200">
            {q}
          </button>
        ))}
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {reply && (
        <div className="space-y-3 rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
          <p className="text-sm">{reply.text ?? "Gemini could not phrase the answer. The data is below."}</p>
          {reply.data !== null && (
            <pre className="overflow-x-auto rounded bg-gray-50 p-3 text-xs">
              {JSON.stringify(reply.data, null, 2)}
            </pre>
          )}
          {reply.evidence.length > 0 && (
            <div>
              <p className="text-xs font-medium uppercase text-gray-500">Supporting records</p>
              <ul className="mt-1 space-y-1 text-xs text-gray-700">
                {reply.evidence.map((e, i) => (
                  <li key={i} className="rounded bg-gray-50 p-2">
                    {Object.entries(e).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(" · ")}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {reply.tool && <p className="text-xs text-gray-400">Source: {reply.tool}</p>}
        </div>
      )}
    </div>
  );
}