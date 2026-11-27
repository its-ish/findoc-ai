import { BrowserRouter, NavLink, Route, Routes } from "react-router-dom";

import Upload from "./pages/Upload";

import Invoices from "./pages/Invoices";

import Reconciliation from "./pages/Reconciliation";

import Advances from "./pages/Advances";

import Dashboard from "./pages/Dashboard";

import Assistant from "./pages/Assistant";

const links = [
  ["/", "Dashboard"],
  ["/upload", "Upload"],
  ["/invoices", "Invoices"],
  ["/reconciliation", "Reconciliation"],
  ["/advances", "Advances"],
  ["/assistant", "Assistant"]
];

function Placeholder({ name }) {
  return <p className="text-gray-500">{name} page coming next.</p>;
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50 text-gray-900">
        <nav className="flex items-center gap-6 bg-slate-900 px-6 py-3 text-sm text-white">
          <span className="text-lg font-semibold">FinDoc AI</span>
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end
              className={({ isActive }) =>
                isActive ? "font-semibold text-sky-300" : "text-slate-300 hover:text-white"
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <main className="mx-auto max-w-6xl p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<Upload />} />
            <Route path="/invoices" element={<Invoices />} />
            <Route path="/reconciliation" element={<Reconciliation />} />
            <Route path="/advances" element={<Advances />} />
            <Route path="/assistant" element={<Assistant />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}