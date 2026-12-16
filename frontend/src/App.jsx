import { useState } from "react";

const API_URL = "http://127.0.0.1:8000";
const MAX_LENGTH = 2000;

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setResult(null);

    if (!text.trim()) {
      setError("Please describe your enquiry.");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/enquiries`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });

      if (!response.ok) {
        setError("Sorry, we could not accept that enquiry. Please check it and try again.");
        return;
      }

      setResult(await response.json());
      setText("");
    } catch {
      setError("Could not reach the server. Please try again later.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>CivicFlow AI</h1>
      <p className="note">
        Demo only. Do not enter real personal information.
      </p>

      <form onSubmit={handleSubmit}>
        <label htmlFor="enquiry">Describe your problem</label>
        <textarea
          id="enquiry"
          rows={6}
          maxLength={MAX_LENGTH}
          value={text}
          onChange={(event) => setText(event.target.value)}
        />
        <div className="count">
          {text.length} / {MAX_LENGTH}
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "Sending..." : "Submit enquiry"}
        </button>
      </form>

      {error && <p className="error" role="alert">{error}</p>}

      {result && (
        <p className="success" role="status">
          Thank you. Your enquiry has been received and will be reviewed.
          Reference: <code>{result.id}</code>
        </p>
      )}
    </main>
  );
}
