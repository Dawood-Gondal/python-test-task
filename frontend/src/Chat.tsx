import { useState } from "react";
import type { FormEvent } from "react";
import { createTrace } from "./api";
import type { Trace } from "./api";

type Message = {
  role: "user" | "bot";
  text: string;
  timestamp: string;
};

export function Chat() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || loading) return;
    const userText = input.trim();
    const now = new Date().toISOString();

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userText, timestamp: now },
    ]);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const trace: Trace = await createTrace(userText);
      setMessages((prev) => [
        ...prev,
        {
          role: "bot",
          text: trace.bot_response,
          timestamp: trace.timestamp,
        },
      ]);
    } catch (err: any) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="panel">
      <h2>SupportLens Chatbot</h2>
      <p className="subtitle">
        Ask a question about billing, refunds, account access, cancellations, or
        general product usage.
      </p>
      <div className="chat-window">
        {messages.length === 0 && (
          <div className="empty-state">No messages yet. Start the conversation.</div>
        )}
        {messages.map((m, idx) => (
          <div
            key={idx}
            className={`message ${m.role === "user" ? "message-user" : "message-bot"}`}
          >
            <div className="message-meta">
              <span className="message-role">
                {m.role === "user" ? "You" : "SupportLens"}
              </span>
              <span className="message-time">
                {new Date(m.timestamp).toLocaleTimeString()}
              </span>
            </div>
            <div className="message-text">{m.text}</div>
          </div>
        ))}
      </div>
      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Type your question..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading}>
          {loading ? "Thinking..." : "Send"}
        </button>
      </form>
      {error && <div className="error">{error}</div>}
    </div>
  );
}

