import { useEffect, useState } from "react";

import { api } from "../api/client";

const STATUS_STYLE = {
  uploaded: "bg-gray-100 text-gray-700",
  needs_review: "bg-amber-100 text-amber-800",
  saved: "bg-green-100 text-green-800",
  failed: "bg-red-100 text-red-800",
};

export default function Upload() {
  const [documents, setDocuments] = useState([]);
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  const load = () => api("/documents").then(setDocuments).catch((e) => setMessage(e.message));
  useEffect(() => {
    load();
  }, []);

  async function handleUpload(event) {
    event.preventDefault();
    if (!file) return;
    setBusy(true);
    setMessage("");
    try {
      const form = new FormData();
      form.append("file", file);
      const doc = await api("/documents/upload", { method: "POST", body: form });
      if (doc.file_type === "pdf") {
        await api(`/documents/${doc.id}/extract`, { method: "POST" });
        setMessage(`${doc.original_filename} uploaded and extracted. Review it on the Invoices page.`);
      } else {
        setMessage(`${doc.original_filename} uploaded.`);
      }
      setFile(null);
      event.target.reset();
      await load();
    } catch (e) {
      setMessage(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Upload documents</h1>
      <form onSubmit={handleUpload} className="flex items-center gap-3 rounded-lg bg-white p-4 shadow-sm ring-1 ring-gray-200">
        <input
          type="file"
          accept=".pdf,.xlsx,.csv"
          onChange={(e) => setFile(e.target.files[0] || null)}
          className="text-sm"
        />
        <button
          disabled={!file || busy}
          className="rounded bg-sky-600 px-4 py-2 text-sm text-white disabled:opacity-50"
        >
          {busy ? "Processing..." : "Upload"}
        </button>
      </form>
      {message && <p className="text-sm text-gray-700">{message}</p>}

      <table className="w-full rounded-lg bg-white text-left text-sm shadow-sm ring-1 ring-gray-200">
        <thead className="text-xs uppercase text-gray-500">
          <tr>
            <th className="p-3">File</th>
            <th className="p-3">Type</th>
            <th className="p-3">Status</th>
            <th className="p-3">Uploaded</th>
          </tr>
        </thead>
        <tbody>
          {documents.map((d) => (
            <tr key={d.id} className="border-t border-gray-100">
              <td className="p-3">{d.original_filename}</td>
              <td className="p-3 uppercase">{d.file_type}</td>
              <td className="p-3">
                <span className={`rounded px-2 py-1 text-xs ${STATUS_STYLE[d.status] || ""}`}>
                  {d.status}
                </span>
              </td>
              <td className="p-3">{new Date(d.uploaded_at).toLocaleString("en-IN")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}