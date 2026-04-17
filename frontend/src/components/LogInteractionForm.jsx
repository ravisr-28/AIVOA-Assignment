const SENTIMENTS = ["Positive", "Neutral", "Negative"];
const INTERACTION_TYPES = [
  "Meeting",
  "Virtual call",
  "Presentation",
  "Training",
];

function toList(value) {
  if (!value) return [];
  if (Array.isArray(value)) return value;
  if (typeof value === "string") {
    return value
      .split(",")
      .map((x) => x.trim())
      .filter(Boolean);
  }
  return [];
}

function renderFollowUpList(raw) {
  const s = (raw || "").trim();
  if (!s) return [];
  return s
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => line.replace(/^[-*]\s+/, ""));
}

export default function LogInteractionForm({ formState }) {
  const materials = toList(formState.materialsShared);
  const followUpItems = renderFollowUpList(formState.followUpActions);

  return (
    <div className="left-form-card">
      <div className="left-title">Log HCP Interaction</div>

      <div className="left-section">
        <div className="left-details-card">
          <div className="left-details-title">Interaction Details</div>

          <div className="left-grid">
            <div className="left-field">
              <div className="left-label">HCP Name</div>
              <input
                className="left-input"
                value={formState.hcpName || ""}
                placeholder="Search or select HCP..."
                readOnly
                aria-label="Healthcare Provider Name"
                aria-describedby="hcp-name-help"
              />
              <div id="hcp-name-help" className="sr-only">
                Enter the name of the healthcare provider you interacted with
              </div>
            </div>

            <div className="left-field">
              <div className="left-label">Interaction Type</div>
              <select
                className="left-input"
                value={formState.interactionType || ""}
                disabled
                aria-label="Type of Interaction"
                aria-describedby="interaction-type-help"
              >
                <option value=""> </option>
                {INTERACTION_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
                {formState.interactionType &&
                !INTERACTION_TYPES.includes(formState.interactionType) ? (
                  <option value={formState.interactionType}>
                    {formState.interactionType}
                  </option>
                ) : null}
              </select>
              <div id="interaction-type-help" className="sr-only">
                Select the type of interaction you had with the healthcare
                provider
              </div>
            </div>

            <div className="left-field">
              <div className="left-label">Date</div>
              <input
                className="left-input"
                value={formState.date || ""}
                readOnly
              />
            </div>

            <div className="left-field">
              <div className="left-label">Time</div>
              <input
                className="left-input"
                value={formState.time || ""}
                readOnly
              />
            </div>

            <div className="left-field left-field-full">
              <div className="left-label">Attenders</div>
              <input
                className="left-input"
                value={formState.attenders || ""}
                placeholder="Enter names or search..."
                readOnly
              />
            </div>

            <div className="left-field left-field-full">
              <div className="left-label">Topics Discussed</div>
              <textarea
                className="left-textarea"
                value={formState.topicsDiscussed || ""}
                placeholder="Enter key discussion points..."
                readOnly
              />
            </div>

            <div className="left-voice-row">
              <button className="left-voice-btn" type="button" disabled>
                Summarize from Voice Note (Requires Consent)
              </button>
            </div>

            <div className="left-materials-samples">
              <div className="mini-card">
                <div className="mini-title-row">
                  <div className="mini-title">Materials Shared</div>
                  <button className="mini-action" type="button" disabled>
                    Search/Add
                  </button>
                </div>
                <div className="mini-content">
                  {materials.length ? (
                    <ul className="mini-list">
                      {materials.map((m) => (
                        <li key={m}>{m}</li>
                      ))}
                    </ul>
                  ) : (
                    <div className="mini-empty">No materials added.</div>
                  )}
                </div>
              </div>

              <div className="mini-card">
                <div className="mini-title-row">
                  <div className="mini-title">Samples Distributed</div>
                  <button className="mini-action" type="button" disabled>
                    Add Sample
                  </button>
                </div>
                <div className="mini-content">
                  {formState.samplesDistributed ? (
                    <div className="mini-text">
                      {formState.samplesDistributed}
                    </div>
                  ) : (
                    <div className="mini-empty">No samples added.</div>
                  )}
                </div>
              </div>
            </div>

            <div className="left-field left-field-full">
              <div className="left-label">
                Observed / Inferred HCP Sentiment
              </div>
              <div
                className="sentiment-row"
                role="radiogroup"
                aria-labelledby="sentiment-label"
                aria-describedby="sentiment-help"
              >
                <div id="sentiment-label" className="sr-only">
                  Healthcare Provider Sentiment
                </div>
                {SENTIMENTS.map((s) => (
                  <label className="sentiment-option" key={s}>
                    <input
                      type="radio"
                      name="sentiment"
                      value={s}
                      checked={formState.sentiment === s}
                      disabled
                      readOnly
                      aria-describedby={`sentiment-${s.toLowerCase()}-desc`}
                    />
                    <span>{s}</span>
                  </label>
                ))}
                <div id="sentiment-help" className="sr-only">
                  Select the observed or inferred sentiment of the healthcare
                  provider during the interaction
                </div>
              </div>
            </div>

            <div className="left-field left-field-full">
              <div className="left-label">Outcomes</div>
              <textarea
                className="left-textarea"
                value={formState.outcomes || ""}
                placeholder="Key outcomes or agreements..."
                readOnly
              />
            </div>

            <div className="left-field left-field-full">
              <div className="left-label">Follow-up Actions</div>
              <textarea
                className="left-textarea"
                value={formState.followUpActions || ""}
                placeholder="Enter next steps or tasks..."
                readOnly
              />

              {followUpItems.length ? (
                <div className="ai-suggested">
                  <div className="ai-suggested-title">
                    AI Suggested follow-ups:
                  </div>
                  <ul className="ai-suggested-list">
                    {followUpItems.map((it) => (
                      <li key={it}>{it}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
