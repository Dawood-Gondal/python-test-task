import "./App.css";
import { Chat } from "./Chat";
import { Dashboard } from "./Dashboard";

function App() {
  return (
    <div className="app-root">
      <header className="app-header">
        <h1>SupportLens</h1>
        <p className="app-subtitle">
          Customer Support Chatbot Observability for SaaS Billing
        </p>
      </header>
      <main className="app-main">
        <Chat />
        <Dashboard />
      </main>
    </div>
  );
}

export default App;
