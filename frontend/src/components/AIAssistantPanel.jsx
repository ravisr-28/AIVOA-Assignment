import { useMemo, useState } from "react";

export default function AIAssistantPanel({ messages, isLoading, onSend }) {
  const [draft, setDraft] = useState("");

  const visibleMessages = useMemo(() => messages.slice(-40), [messages]);

  const showExample = visibleMessages.length === 0;

  function handleSend() {
    const trimmed = draft.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setDraft("");
  }

  return (
    <div className="right-ai-card">
      <div className="right-ai-title">AI Assistant</div>

      <div className="right-ai-body">
        {showExample ? (
          <div className="ai-example">
            <div className="ai-example-title">AI Assistant</div>
            <div className="ai-example-text">
              Log interaction details here (e.g. &quot;Met Dr. Smith, discussed
              product X efficiency, positive sentiment, shared brochure&quot;)
              or ask for help.
            </div>
          </div>
        ) : null}

        <div className="right-ai-messages" role="log" aria-live="polite">
          {visibleMessages.map((m, idx) => (
            <div
              key={`${m.role}-${idx}`}
              className={`right-ai-row ${m.role === "user" ? "right-ai-row-user" : ""}`}
            >
              <div
                className={`right-ai-bubble ${m.role === "user" ? "right-ai-bubble-user" : ""}`}
              >
                {m.content}
              </div>
            </div>
          ))}

          {isLoading ? (
            <div className="right-ai-typing">AI is updating the form...</div>
          ) : null}
        </div>
      </div>

      <div className="right-ai-input-row">
        <input
          className="right-ai-input"
          value={draft}
          placeholder="Describe interaction..."
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              handleSend();
            }
          }}
        />
        <button
          className="right-ai-log-btn"
          type="button"
          onClick={handleSend}
          disabled={isLoading}
        >
          Log
        </button>
      </div>
    </div>
  );
}
