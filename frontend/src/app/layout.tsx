import "./globals.css";
import type { Metadata } from "next";
export const metadata: Metadata = { title: "ChainCompliance", description: "On-chain regulatory compliance" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="en" className="dark"><body className="bg-slate-950 text-slate-50 min-h-screen"><div className="flex">
    <aside className="w-64 bg-slate-900 border-r border-slate-700 min-h-screen p-4">
      <div className="flex items-center gap-2 mb-8"><span className="text-2xl">⚖️</span><h1 className="text-lg font-bold text-red-400">ChainCompliance</h1></div>
      <nav className="space-y-1">
        {[{href:"/",label:"Dashboard",icon:"📊"},{href:"/transactions",label:"Transactions",icon:"🔍"},{href:"/reports",label:"Reports",icon:"📋"}].map(l=>(
          <a key={l.href} href={l.href} className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-slate-800 text-slate-300 hover:text-white transition"><span>{l.icon}</span><span>{l.label}</span></a>
        ))}
      </nav>
    </aside>
    <main className="flex-1 p-6">{children}</main>
  </div></body></html>);
}