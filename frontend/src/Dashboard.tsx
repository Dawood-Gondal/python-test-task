import { useEffect, useState } from "react";
import { fetchAnalytics, fetchTraces } from "./api";
import type { Analytics, Trace } from "./api";

function truncate(text: string, max = 80): string {
  if (text.length <= max) return text;
  return text.slice(0, max) + "…";
}

export function Dashboard() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | undefined>();
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadData(category?: string) {
    setLoading(true);
    setError(null);
    try {
      const [a, t] = await Promise.all([
        fetchAnalytics(),
        fetchTraces(category),
      ]);
      setAnalytics(a);
      setTraces(t);
    } catch (err: any) {
      setError(err.message || "Failed to load data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  function onFilterChange(category?: string) {
    setSelectedCategory(category);
    loadData(category);
  }

  return (
    <div className="panel">
      <div className="panel-header">
        <h2>Observability Dashboard</h2>
        <button onClick={() => loadData(selectedCategory)} disabled={loading}>
          Refresh
        </button>
      </div>
      {error && <div className="error">{error}</div>}
      {analytics && (
        <>
          <div className="stats-row">
            <div className="stat-card">
              <div className="stat-label">Total Traces</div>
              <div className="stat-value">{analytics.total_traces}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Avg Response Time</div>
              <div className="stat-value">
                {analytics.average_response_time_ms} ms
              </div>
            </div>
          </div>

          <div className="categories-section">
            <div className="categories-header">
              <span className="section-title">By Category</span>
              <div className="category-filters">
                <button
                  className={!selectedCategory ? "chip chip-active" : "chip"}
                  onClick={() => onFilterChange(undefined)}
                >
                  All
                </button>
                {analytics.breakdown.map((b) => (
                  <button
                    key={b.category}
                    className={
                      selectedCategory === b.category ? "chip chip-active" : "chip"
                    }
                    onClick={() => onFilterChange(b.category)}
                  >
                    {b.category} ({b.count}, {b.percentage}
                    %)
                  </button>
                ))}
              </div>
            </div>
          </div>
        </>
      )}

      <div className="table-container">
        <div className="table-header">
          <span className="section-title">Traces</span>
          {loading && <span className="loading-indicator">Loading…</span>}
        </div>
        <table>
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>User Message</th>
              <th>Bot Response</th>
              <th>Category</th>
              <th>Response Time</th>
            </tr>
          </thead>
          <tbody>
            {traces.length === 0 && !loading && (
              <tr>
                <td colSpan={5} className="empty-row">
                  No traces yet. Send a message in the chatbot to generate one.
                </td>
              </tr>
            )}
            {traces.map((trace) => {
              const isExpanded = expandedId === trace.id;
              return (
                <tr
                  key={trace.id}
                  className={isExpanded ? "row-expanded" : ""}
                  onClick={() =>
                    setExpandedId((prev) => (prev === trace.id ? null : trace.id))
                  }
                >
                  <td>{new Date(trace.timestamp).toLocaleString()}</td>
                  <td>{truncate(trace.user_message)}</td>
                  <td>{truncate(trace.bot_response)}</td>
                  <td>
                    <span className={`badge badge-${trace.category.replace(" ", "-")}`}>
                      {trace.category}
                    </span>
                  </td>
                  <td>{trace.response_time_ms} ms</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {expandedId && (
          <div className="trace-detail">
            {traces
              .filter((t) => t.id === expandedId)
              .map((t) => (
                <div key={t.id}>
                  <h3>Trace Detail</h3>
                  <p>
                    <strong>Category:</strong> {t.category}
                  </p>
                  <p>
                    <strong>User message:</strong>
                  </p>
                  <p className="detail-text">{t.user_message}</p>
                  <p>
                    <strong>Bot response:</strong>
                  </p>
                  <p className="detail-text">{t.bot_response}</p>
                </div>
              ))}
          </div>
        )}
      </div>
    </div>
  );
}

