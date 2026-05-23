import { useEffect, useMemo, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

function App() {
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [messageInput, setMessageInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [metrics, setMetrics] = useState(null);
  const sessionId = useMemo(() => crypto.randomUUID(), []);

  useEffect(() => {
    loadConversations();
    loadMetrics();
  }, []);

  async function loadConversations() {
    const res = await fetch(`${API_BASE}/conversations`);
    const data = await res.json();
    setConversations(data);
    if (!activeConversation && data.length > 0) {
      await openConversation(data[0].id);
    }
  }

  async function loadMetrics() {
    const res = await fetch(`${API_BASE}/metrics/summary`);
    if (res.ok) {
      setMetrics(await res.json());
    }
  }

  async function createConversation() {
    const res = await fetch(`${API_BASE}/conversations`, { method: "POST" });
    const created = await res.json();
    await loadConversations();
    await openConversation(created.id);
  }

  async function openConversation(id) {
    const res = await fetch(`${API_BASE}/conversations/${id}`);
    const detail = await res.json();
    setActiveConversation(detail);
  }

  async function cancelConversation(id) {
    await fetch(`${API_BASE}/conversations/${id}/cancel`, { method: "POST" });
    await loadConversations();
    await openConversation(id);
  }

  async function sendMessage() {
    if (!activeConversation || !messageInput.trim() || isSending) return;
    setIsSending(true);
    try {
      const res = await fetch(`${API_BASE}/chat/${activeConversation.id}/messages`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: messageInput, session_id: sessionId }),
      });
      if (!res.ok) {
        const err = await res.json();
        alert(err.detail || "Failed to send message");
        return;
      }
      setMessageInput("");
      await openConversation(activeConversation.id);
      await loadConversations();
      await loadMetrics();
    } finally {
      setIsSending(false);
    }
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>Conversations</h2>
          <button onClick={createConversation}>New</button>
        </div>
        {conversations.map((c) => (
          <button
            key={c.id}
            className={`conversation-item ${activeConversation?.id === c.id ? "active" : ""}`}
            onClick={() => openConversation(c.id)}
          >
            <div>{c.title || c.id.slice(0, 8)}</div>
            <small>{c.status}</small>
          </button>
        ))}
      </aside>

      <main className="chat-panel">
        <header className="chat-header">
          <div>
            <strong>{activeConversation ? activeConversation.id : "No conversation selected"}</strong>
            {activeConversation && <div>Status: {activeConversation.status}</div>}
          </div>
          {activeConversation && activeConversation.status !== "cancelled" && (
            <button onClick={() => cancelConversation(activeConversation.id)}>Cancel conversation</button>
          )}
        </header>

        <section className="messages">
          {activeConversation?.messages?.map((m) => (
            <div key={m.id} className={`bubble ${m.role}`}>
              <small>{m.role}</small>
              <p>{m.content}</p>
            </div>
          ))}
        </section>

        <footer className="composer">
          <input
            value={messageInput}
            onChange={(e) => setMessageInput(e.target.value)}
            placeholder="Type a message..."
            disabled={!activeConversation || activeConversation.status === "cancelled"}
            onKeyDown={(e) => {
              if (e.key === "Enter") sendMessage();
            }}
          />
          <button onClick={sendMessage} disabled={isSending || !activeConversation}>
            {isSending ? "Sending..." : "Send"}
          </button>
        </footer>

        {metrics && (
          <div className="metrics">
            logs: {metrics.total_logs} | success: {metrics.success_logs} | errors: {metrics.error_logs} | avg latency:{" "}
            {metrics.avg_latency_ms ? `${Math.round(metrics.avg_latency_ms)}ms` : "n/a"}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
