# AutoHealOps (`autohealops`)

> Autonomous AI-powered DevOps & Kubernetes incident remediation platform and dashboard.

**AutoHealOps** provides real-time Kubernetes crash monitoring, GitOps vulnerability analysis, and autonomous AI remediation workflows. It can be easily embedded into any React, Next.js, or Vite application.

---

## 🚀 Installation

```bash
npm install autohealops
```

Ensure you have React installed as peer dependencies:
```bash
npm install react react-dom
```

---

## 💻 Quick Start

### 1. Standard Dashboard Usage

Embed the full autonomous remediation dashboard into your React app:

```jsx
import React from 'react';
import { AutoHealOpsDashboard } from 'autohealops';
import 'autohealops/style.css';

export default function MyDashboardPage() {
  return (
    <div style={{ height: '100vh', width: '100vw' }}>
      <AutoHealOpsDashboard 
        apiUrl="http://localhost:8001" 
        handleLogout={() => console.log('User logged out')}
      />
    </div>
  );
}
```

### 2. Full App with Authentication

If you want the complete view including built-in sign-in/sign-up and session persistence:

```jsx
import React from 'react';
import { AutoHealOpsApp } from 'autohealops';
import 'autohealops/style.css';

export default function App() {
  return <AutoHealOpsApp apiUrl="http://localhost:8001" />;
}
```

---

## ⚙️ Component Props

### `<AutoHealOpsDashboard />`

| Prop | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `apiUrl` | `string` | `'http://localhost:8001'` | URL of your running AutoHealOps FastAPI backend. |
| `handleLogout` | `function` | `undefined` | Callback invoked when user clicks the sidebar Logout button. |

### `<AutoHealOpsApp />`

| Prop | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `apiUrl` | `string` | `'http://localhost:8001'` | URL of your running AutoHealOps FastAPI backend. |

---

## 🛠️ Features

- ☸️ **Kubernetes Crash Feed**: Real-time status of pod failures, restarts, and health metrics.
- 🚨 **Action Required Queue**: Air-gapped approval workflow suspending automated fixes for human sign-off.
- 🧠 **AI Inspector**: Integrated root-cause diagnostics with confidence scoring and ChatML-driven context chat.
- 🐙 **GitOps Remediation**: 1-click autonomous branch creation and GitHub Pull Request fixes.

---

## 📄 License

MIT © AutoHealOps
