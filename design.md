# ChainCompliance — UI/UX Design Document

**Version:** 1.0  
**Date:** 2026-05-22  
**Framework:** Next.js 14 + Tailwind CSS + shadcn/ui + Recharts  
**Domain:** On-chain regulatory compliance and KYT

---

## 1. Design Identity

### 1.1 Brand

- **Name:** ChainCompliance
- **Icon:** Shield with checkmark and chain links
- **Tagline:** *Automated compliance for the on-chain economy*

### 1.2 Color Palette

```css
:root {
  /* Primary — Navy Blue */
  --primary: #1E3A5F;           /* Navy — institutional, trust */
  --primary-hover: #2563EB;
  --primary-muted: #1E3A8A;
  --primary-light: #DBEAFE;

  /* Accent — Silver */
  --accent: #94A3B8;            /* Slate — professional, neutral */
  --accent-hover: #CBD5E1;
  --accent-muted: #64748B;

  /* Semantic — Compliance Status */
  --compliant: #059669;         /* Green — fully compliant */
  --compliant-bg: #D1FAE5;
  --flagged: #D97706;           /* Amber — requires review */
  --flagged-bg: #FEF3C7;
  --blocked: #DC2626;           /* Red — non-compliant, blocked */
  --blocked-bg: #FEE2E2;
  --pending: #6B7280;           /* Gray — pending review */
  --pending-bg: #F3F4F6;

  /* Background */
  --bg-primary: #0F172A;
  --bg-secondary: #1E293B;
  --bg-tertiary: #334155;
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;
}
```

---

## 2. Layout

```
┌──────────────────────────────────────────────────────────────┐
│  🛡️ ChainCompliance    Txns: 12.4K  ⚠️ 23 flagged  🔴 3   │
├────────────┬─────────────────────────────────────────────────┤
│ 📊 Dashboard│  Page Content Area                             │
│ 💸 Txns    │                                                 │
│ ✅ Compliance│                                                │
│ 🚫 Sanctions│                                                │
│ 📜 Audit   │                                                 │
│ 📋 Reports │                                                 │
│ ⚙️ Settings│                                                 │
├────────────┴─────────────────────────────────────────────────┤
│  12,400 txns screened · 23 flagged · 3 blocked · OFAC sync  │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Page Designs

### 3.1 Dashboard (`/`)

```
┌──────────────────────────────────────────────────────────────┐
│  📊 Compliance Dashboard                     Last 24 hours ▼│
├────────┬────────┬────────┬────────┬──────────────────────────┤
│Txns    │Flagged │Blocked │Comply  │                          │
│Screened│  (24h) │  (24h) │ Rate   │  Risk Distribution       │
│ 12,400 │   23   │    3   │ 99.8%  │  ┌─────────────────┐    │
│ ↑ 8%   │ ↓ 12%  │        │        │  │ 🟢 Clean: 99.5% │    │
│        │        │        │        │  │ 🟡 Review: 0.4% │    │
│        │        │        │        │  │ 🔴 Block:  0.1% │    │
├────────┴────────┴────────┴────────┤  └─────────────────┘    │
│                                    │                          │
│  Screening Volume (24h)            │  Top Flagged Categories │
│  ████                              │  ┌─────────────────┐    │
│  ██████        ████                │  │ OFAC Match:  12 │    │
│  ████████  ████████  ██████        │  │ Mixer:        8 │    │
│  ──────────────────────────        │  │ Darknet:      3 │    │
│  00:00  06:00  12:00  18:00       │  └─────────────────┘    │
├────────────────────────────────────┤                          │
│  Recent Flags                      │  Sanctions Lists        │
│  ┌─────────────────────────────┐   │  ┌─────────────────┐    │
│  │ 🚫 OFAC Match               │   │  │ ✅ OFAC SDN     │    │
│  │ 0x8f3a...2d4b               │   │  │ ✅ EU Sanctions │    │
│  │ Match: SDN List entry #4521 │   │  │ ✅ UN Sanctions │    │
│  ├─────────────────────────────┤   │  │ ✅ UK HMT      │    │
│  │ ⚠️ Mixer Interaction         │   │  │ Last sync: 1h  │    │
│  │ 0x1a7c...9e3f               │   │  └─────────────────┘    │
│  │ Tornado Cash interaction    │   │                          │
│  └─────────────────────────────┘   │                          │
└────────────────────────────────────┴──────────────────────────┘
```

---

### 3.2 Transaction Screening (`/transactions`)

```
┌──────────────────────────────────────────────────────────────┐
│  💸 Transaction Screening                  [Export] [Filter]│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌───────┬────────┬─────────┬────────┬──────┬────────────┐ │
│  │ Time  │  From  │   To    │ Amount │ Risk │   Status   │ │
│  ├───────┼────────┼─────────┼────────┼──────┼────────────┤ │
│  │ 14:23 │0x8f3a..│0x1a7c..│ $2.4M  │ 🔴   │ 🚫 BLOCKED │ │
│  │       │        │         │        │ 95   │ OFAC match │ │
│  │ 14:22 │0x4c9b..│0x2d1e..│ $180K  │ 🟡   │ ⚠️ FLAGGED │ │
│  │       │        │         │        │ 62   │ Mixer link │ │
│  │ 14:21 │0x9e5f..│0x6b8a..│ $5.2M  │ 🟢   │ ✅ CLEAN   │ │
│  │       │        │         │        │ 5    │            │ │
│  │ 14:20 │0x3f2a..│0x7c4d..│ $890K  │ 🟢   │ ✅ CLEAN   │ │
│  │       │        │         │        │ 8    │            │ │
│  └───────┴────────┴─────────┴────────┴──────┴────────────┘ │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Selected: 0x8f3a...2d4b → 0x1a7c...9e3f              │   │
│  │                                                       │   │
│  │ Agent Findings:                                       │   │
│  │ ├─ Sanctions: MATCH — OFAC SDN #4521                 │   │
│  │ │  "Designated wallet, blocked under Executive Order" │   │
│  │ ├─ Risk Score: 95/100                                 │   │
│  │ ├─ Jurisdiction: US (OFAC applies)                    │   │
│  │ └─ Action: BLOCKED, compliance report generated       │   │
│  │                                                       │   │
│  │ [View Full Report] [Export SAR] [Appeal]              │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

### 3.3 Sanctions Management (`/sanctions`)

```
┌──────────────────────────────────────────────────────────────┐
│  🚫 Sanctions Lists                        Last sync: 1h ago│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ List              │ Entries │ Last Updated │ Status   │   │
│  ├───────────────────┼─────────┼──────────────┼──────────┤   │
│  │ OFAC SDN          │ 12,456  │ 2026-05-22   │ ✅ Synced│   │
│  │ EU Sanctions      │ 8,234   │ 2026-05-21   │ ✅ Synced│   │
│  │ UN Sanctions      │ 5,678   │ 2026-05-20   │ ✅ Synced│   │
│  │ UK HMT            │ 4,123   │ 2026-05-22   │ ✅ Synced│   │
│  │ Chainalysis Flags │ 45,000  │ 2026-05-22   │ ✅ Synced│   │
│  └───────────────────┴─────────┴──────────────┴──────────┘   │
│                                                              │
│  Search Sanctions                                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ [Search address, name, or entity...]                  │   │
│  │                                                       │   │
│  │ Results for "0x8f3a...2d4b":                          │   │
│  │ 🚫 MATCH FOUND                                        │   │
│  │ List: OFAC SDN                                        │   │
│  │ Entity: "Designated Crypto Wallet #4521"              │   │
│  │ Added: 2025-11-15                                     │   │
│  │ Program: CYBER2                                       │   │
│  │ [View Full Entry] [Block Address]                     │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 4. Component Library

| Component | Description |
|-----------|-------------|
| `TransactionRow` | Tx with from/to, amount, risk badge, status |
| `RiskBadge` | Color-coded risk level |
| `ComplianceStatus` | Clean/Flagged/Blocked indicator |
| `SanctionsMatch` | Match detail with list source |
| `AuditTimeline` | Compliance event timeline |
| `JurisdictionTag` | Country/region tag |
| `ScreeningProgress` | Real-time screening progress |
| `OFACSyncStatus` | Sanctions list sync indicator |

---

## 5-9. Standard

**Colors:** Navy blue primary, silver accent, institutional theme  
**Charts:** Screening volume over time, risk distribution pie  
**Responsive:** Transaction table scrolls horizontally on mobile  
**Animations:** Status badge transition (200ms), sync spinner (1s loop)  
**Stack:** Next.js, Tailwind, shadcn/ui, Recharts, Chainalysis/TRM API

---

*Design document generated for ChainCompliance — MiMo 100T Grant Application*


---

## Frontend Design (React/Next.js)

### Color Palette
- **Background**: `slate-950` (#020617) → `slate-900` (#0f172a)
- **Surface**: `slate-800` (#1e293b)
- **Border**: `slate-700` (#334155)
- **Text Primary**: `slate-50` (#f8fafc)
- **Text Secondary**: `slate-400` (#94a3b8)
- **Accent**: `red-500` (#ef4444)
- **Accent Hover**: `red-400`
- **Success**: `green-500` (#22c55e)
- **Warning**: `amber-500` (#f59e0b)
- **Error**: `red-500` (#ef4444)

### Typography
- **Headings**: Inter (700, 600)
- **Body**: Inter (400)
- **Monospace**: JetBrains Mono (code, addresses, hashes)

### Layout
- **Sidebar**: 256px fixed, collapsible on mobile
- **Header**: 64px, sticky, contains search + notifications
- **Content**: fluid, max-w-7xl centered
- **Cards**: rounded-xl, border slate-700, shadow-lg

### Component Library (shadcn/ui)
- Button, Card, Table, Badge, Dialog, Tooltip
- Chart (Recharts wrapper), DataTable (TanStack Table)
- Toast notifications, Command palette (⌘K)

### Responsive Breakpoints
- Mobile: < 768px (sidebar hidden, stack layout)
- Tablet: 768-1024px (sidebar collapsed)
- Desktop: > 1024px (full layout)

### Real-time Updates
- WebSocket connection for live data feeds
- Optimistic UI updates
- Skeleton loading states
- Auto-reconnect with exponential backoff

