export default function Dashboard() {
  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Compliance Dashboard</h1>
        <span className="text-sm text-slate-400">Real-time regulatory monitoring</span>
      </header>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Transactions Scanned" value="12,847" color="red" />
        <StatCard label="Flags Raised" value="23" color="amber" />
        <StatCard label="Jurisdictions" value="6" color="cyan" />
        <StatCard label="Tokens Today" value="5.1M" color="violet" />
      </div>
      <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
        <h2 className="text-lg font-semibold mb-4">Recent Compliance Checks</h2>
        <div className="space-y-3">
          <CheckRow hash="0x7a3f...8b2c" type="Transaction" risk="high" checks={4} jurisdictions="US, EU" time="2m ago" />
          <CheckRow hash="0x1d4e...9f3a" type="Wallet" risk="medium" checks={3} jurisdictions="US" time="15m ago" />
          <CheckRow hash="0x5c8b...2e7d" type="Transaction" risk="clean" checks={4} jurisdictions="GLOBAL" time="32m ago" />
          <CheckRow hash="0x9f2a...4c1b" type="Transaction" risk="low" checks={4} jurisdictions="EU, UK" time="1h ago" />
          <CheckRow hash="0x3b7c...1d5e" type="Wallet" risk="critical" checks={5} jurisdictions="US, EU, SG" time="2h ago" />
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
          <h2 className="text-lg font-semibold mb-4">Check Types</h2>
          <div className="space-y-3">
            {[{type:"Sanctions (OFAC/EU)",count:4820,pct:38},{type:"AML Pattern Detection",count:3850,pct:30},{type:"Travel Rule",count:2570,pct:20},{type:"Tax Reporting",count:1607,pct:12}].map(c=>(
              <div key={c.type}><div className="flex justify-between text-sm mb-1"><span className="text-slate-300">{c.type}</span><span className="text-slate-400">{c.count}</span></div>
              <div className="h-2 bg-slate-800 rounded-full"><div className="h-2 bg-red-500 rounded-full" style={{width:`${c.pct}%`}}/></div></div>
            ))}
          </div>
        </div>
        <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
          <h2 className="text-lg font-semibold mb-4">Jurisdiction Coverage</h2>
          <div className="grid grid-cols-3 gap-3">
            {[{j:"🇺🇸 US",r:"BSA/OFAC"},{j:"🇪🇺 EU",r:"MiCA/6AMLD"},{j:"🇬🇧 UK",r:"FCA/MLR"},{j:"🇸🇬 SG",r:"PSA/MAS"},{j:"🇯🇵 JP",r:"JFSA/PSA"},{j:"🌐 FATF",r:"Travel Rule"}].map(x=>(
              <div key={x.j} className="p-2 rounded bg-slate-800/50 text-center"><p className="text-sm font-medium">{x.j}</p><p className="text-xs text-slate-400">{x.r}</p></div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
function StatCard({label,value,color}:{label:string;value:string;color:string}) {
  const c:Record<string,string>={red:"text-red-400 border-red-500/30",amber:"text-amber-400 border-amber-500/30",cyan:"text-cyan-400 border-cyan-500/30",violet:"text-violet-400 border-violet-500/30"};
  return (<div className={`bg-slate-900 rounded-xl border ${c[color]} p-4`}><p className="text-sm text-slate-400">{label}</p><p className={`text-2xl font-bold mt-1 ${c[color].split(" ")[0]}`}>{value}</p></div>);
}
function CheckRow({hash,type,risk,checks,jurisdictions,time}:{hash:string;type:string;risk:string;checks:number;jurisdictions:string;time:string}) {
  const rc:Record<string,string>={critical:"text-red-400 bg-red-500/20",high:"text-amber-400 bg-amber-500/20",medium:"text-cyan-400 bg-cyan-500/20",low:"text-emerald-400 bg-emerald-500/20",clean:"text-slate-400 bg-slate-500/20"};
  return (<div className="flex items-center gap-4 p-3 rounded-lg bg-slate-800/50">
    <span className="font-mono text-sm text-slate-300 w-28">{hash}</span>
    <span className="text-sm text-slate-400 w-24">{type}</span>
    <span className={`px-2 py-0.5 rounded text-xs font-medium ${rc[risk]}`}>{risk.toUpperCase()}</span>
    <span className="text-sm text-slate-400 w-20">{checks} checks</span>
    <span className="text-sm text-slate-400 flex-1">{jurisdictions}</span>
    <span className="text-xs text-slate-500">{time}</span>
  </div>);
}