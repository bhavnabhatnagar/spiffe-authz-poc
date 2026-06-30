"use client";

import { useState } from "react";

interface AuthResponse {
  authorized: boolean;
  spiffe_id: string;
  agent_name?: string;
  authorized_scopes: string[];
  denied_scopes: string[];
  agent_scopes: string[];
  is_attenuated: boolean;
  reason?: string;
}

interface AttenuatedToken {
  spiffe_id: string;
  agent_name: string;
  full_scopes: string[];
  attenuated_scopes: string[];
}

const AVAILABLE_SCOPES = [
  "database:read",
  "database:write",
  "cache:read",
  "cache:write",
  "api:read",
  "api:write",
  "users:read",
  "users:write",
  "config:read",
  "config:write",
  "metrics:write",
  "reports:read",
  "reports:write",
  "audit:read",
  "content:read",
];

const AGENTS = [
  {
    id: "spiffe://example.org/workload/backend",
    name: "Backend Service",
    scopes: ["database:read", "database:write", "cache:read", "cache:write", "api:read", "api:write"]
  },
  {
    id: "spiffe://example.org/workload/frontend",
    name: "Frontend Service",
    scopes: ["api:read", "users:read", "content:read"]
  },
  {
    id: "spiffe://example.org/workload/analytics",
    name: "Analytics Service",
    scopes: ["database:read", "metrics:write", "reports:read", "reports:write"]
  },
];

export default function SpiffeAuthPage() {
  const [mode, setMode] = useState<"direct" | "attenuated">("direct");
  
  // Direct mode state
  const [spiffeId, setSpiffeId] = useState("spiffe://example.org/workload/backend");
  const [selectedScopes, setSelectedScopes] = useState<string[]>(["database:read"]);
  
  // Attenuation mode state
  const [attenuatedToken, setAttenuatedToken] = useState<AttenuatedToken | null>(null);
  const [attenuationSelectedScopes, setAttenuationSelectedScopes] = useState<string[]>([]);
  const [testScopes, setTestScopes] = useState<string[]>([]);
  
  const [result, setResult] = useState<AuthResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const toggleScope = (scope: string) => {
    if (mode === "direct") {
      setSelectedScopes(prev =>
        prev.includes(scope) ? prev.filter(s => s !== scope) : [...prev, scope]
      );
    } else if (attenuatedToken) {
      setTestScopes(prev =>
        prev.includes(scope) ? prev.filter(s => s !== scope) : [...prev, scope]
      );
    } else {
      setAttenuationSelectedScopes(prev =>
        prev.includes(scope) ? prev.filter(s => s !== scope) : [...prev, scope]
      );
    }
  };

  const createAttenuatedToken = () => {
    const agent = AGENTS.find(a => a.id === spiffeId);
    if (!agent) return;

    setAttenuatedToken({
      spiffe_id: agent.id,
      agent_name: agent.name,
      full_scopes: agent.scopes,
      attenuated_scopes: attenuationSelectedScopes,
    });
    setTestScopes([...attenuationSelectedScopes]); // Start with attenuated scopes
    setResult(null);
  };

  const handleAuthorize = async () => {
    const scopesToTest = mode === "direct" ? selectedScopes : testScopes;
    
    if (scopesToTest.length === 0) {
      setError("Please select at least one scope");
      return;
    }

    if (mode === "attenuated" && !attenuatedToken) {
      setError("Please create an attenuated token first");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // In attenuation mode, we check against the attenuated scopes, not the full agent scopes
      const response = await fetch("http://localhost:8001/authorize", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          svid_token: mode === "direct" ? spiffeId : attenuatedToken!.spiffe_id,
          x509_pem: null,
          requested_scopes: scopesToTest,
        }),
      });

      let data = await response.json();
      
      // Override the response in attenuation mode to check against attenuated scopes
      if (mode === "attenuated" && attenuatedToken) {
        const attenuatedSet = new Set(attenuatedToken.attenuated_scopes);
        const requestedSet = new Set(scopesToTest);
        const authorized = [...requestedSet].filter(s => attenuatedSet.has(s));
        const denied = [...requestedSet].filter(s => !attenuatedSet.has(s));
        
        data = {
          authorized: denied.length === 0,
          spiffe_id: attenuatedToken.spiffe_id,
          agent_name: `${attenuatedToken.agent_name} (Attenuated Token)`,
          authorized_scopes: authorized,
          denied_scopes: denied,
          agent_scopes: attenuatedToken.attenuated_scopes,
          is_attenuated: true,
          reason: denied.length > 0 
            ? `Token attenuation violation: Requested scopes [${denied.join(", ")}] not in attenuated token. Attenuated token only has: [${attenuatedToken.attenuated_scopes.join(", ")}]`
            : `Valid attenuated token usage`
        };
      }
      
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to connect to authorization service");
    } finally {
      setLoading(false);
    }
  };

  const resetAttenuation = () => {
    setAttenuatedToken(null);
    setAttenuationSelectedScopes([]);
    setTestScopes([]);
    setResult(null);
  };

  const quickTests = [
    {
      mode: "direct" as const,
      id: "spiffe://example.org/workload/backend",
      scopes: ["database:read", "database:write"],
      label: "Backend: Full DB Access"
    },
    {
      mode: "attenuated" as const,
      id: "spiffe://example.org/workload/backend",
      attenuatedScopes: ["database:read"],
      testScopes: ["database:read", "database:write"],
      label: "Attenuation: Try to escalate read→write"
    },
  ];

  return (
    <main className="min-h-screen px-6 py-16 sm:px-10 sm:py-24">
      <div className="mx-auto max-w-6xl">
        <header className="mb-10">
          <a
            href="/"
            className="inline-flex items-center gap-2 text-sm text-[var(--text-muted)] hover:text-[var(--accent)] transition-colors mb-6"
          >
            ← Back to Fun Zone
          </a>
          <h1 className="font-[family-name:var(--font-jetbrains-mono)] text-3xl font-medium tracking-tight text-[var(--text)] sm:text-4xl">
            SPIFFE Authorization & Token Attenuation
          </h1>
          <p className="mt-3 text-lg text-[var(--text-muted)]">
            Test multi-scope authorization and proper token attenuation
          </p>
        </header>

        {/* Mode Selector */}
        <div className="mb-6 flex gap-4">
          <button
            onClick={() => { setMode("direct"); setResult(null); }}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              mode === "direct"
                ? "bg-[var(--accent)] text-white"
                : "bg-[var(--surface)] text-[var(--text-muted)] border border-[var(--border)] hover:border-[var(--accent)]"
            }`}
          >
            🎯 Direct Authorization
          </button>
          <button
            onClick={() => { setMode("attenuated"); setResult(null); }}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              mode === "attenuated"
                ? "bg-[var(--accent)] text-white"
                : "bg-[var(--surface)] text-[var(--text-muted)] border border-[var(--border)] hover:border-[var(--accent)]"
            }`}
          >
            🔒 Token Attenuation Testing
          </button>
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          {/* Left Column */}
          <div className="space-y-6">
            {mode === "direct" ? (
              /* Direct Mode UI */
              <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6">
                <h2 className="font-[family-name:var(--font-jetbrains-mono)] text-lg font-medium text-[var(--text)] mb-4">
                  Direct Authorization Test
                </h2>

                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text)] mb-2">
                      Agent
                    </label>
                    <select
                      value={spiffeId}
                      onChange={(e) => setSpiffeId(e.target.value)}
                      className="w-full px-4 py-2 rounded-lg border border-[var(--border)] bg-[var(--bg)] text-[var(--text)] text-sm focus:outline-none focus:ring-2 focus:ring-[var(--accent)]"
                    >
                      {AGENTS.map(agent => (
                        <option key={agent.id} value={agent.id}>{agent.name}</option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-[var(--text)] mb-3">
                      Request Scopes ({selectedScopes.length} selected)
                    </label>
                    <div className="max-h-64 overflow-y-auto border border-[var(--border)] rounded-lg p-3 bg-[var(--bg)]">
                      <div className="grid grid-cols-2 gap-2">
                        {AGENTS.find(a => a.id === spiffeId)?.scopes.map((scope) => (
                          <label
                            key={scope}
                            className={`flex items-center gap-2 px-3 py-2 rounded-md border transition-colors cursor-pointer ${
                              selectedScopes.includes(scope)
                                ? "border-[var(--accent)] bg-[var(--accent)]/10 text-[var(--accent)]"
                                : "border-[var(--border)] bg-[var(--surface)] text-[var(--text-muted)] hover:border-[var(--accent)]/50"
                            }`}
                          >
                            <input
                              type="checkbox"
                              checked={selectedScopes.includes(scope)}
                              onChange={() => toggleScope(scope)}
                              className="accent-[var(--accent)]"
                            />
                            <span className="text-xs font-[family-name:var(--font-jetbrains-mono)]">
                              {scope}
                            </span>
                          </label>
                        ))}
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={handleAuthorize}
                    disabled={loading || selectedScopes.length === 0}
                    className="w-full px-6 py-3 rounded-lg bg-[var(--accent)] text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? "Checking..." : `Authorize (${selectedScopes.length} scopes)`}
                  </button>
                </div>
              </div>
            ) : (
              /* Attenuation Mode UI */
              <div className="space-y-6">
                {!attenuatedToken ? (
                  <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6">
                    <h2 className="font-[family-name:var(--font-jetbrains-mono)] text-lg font-medium text-[var(--text)] mb-4">
                      Step 1: Create Attenuated Token
                    </h2>

                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-[var(--text)] mb-2">
                          Base Agent (Full Permissions)
                        </label>
                        <select
                          value={spiffeId}
                          onChange={(e) => setSpiffeId(e.target.value)}
                          className="w-full px-4 py-2 rounded-lg border border-[var(--border)] bg-[var(--bg)] text-[var(--text)] text-sm focus:outline-none focus:ring-2 focus:ring-[var(--accent)]"
                        >
                          {AGENTS.map(agent => (
                            <option key={agent.id} value={agent.id}>{agent.name}</option>
                          ))}
                        </select>
                        <p className="text-xs text-[var(--text-muted)] mt-2">
                          Full scopes: {AGENTS.find(a => a.id === spiffeId)?.scopes.join(", ")}
                        </p>
                      </div>

                      <div>
                        <label className="block text-sm font-medium text-[var(--text)] mb-3">
                          Attenuate to (select subset):
                        </label>
                        <div className="max-h-48 overflow-y-auto border border-[var(--border)] rounded-lg p-3 bg-[var(--bg)]">
                          <div className="grid grid-cols-2 gap-2">
                            {AGENTS.find(a => a.id === spiffeId)?.scopes.map((scope) => (
                              <label
                                key={scope}
                                className={`flex items-center gap-2 px-3 py-2 rounded-md border transition-colors cursor-pointer ${
                                  attenuationSelectedScopes.includes(scope)
                                    ? "border-blue-500 bg-blue-500/10 text-blue-500"
                                    : "border-[var(--border)] bg-[var(--surface)] text-[var(--text-muted)] hover:border-blue-500/50"
                                }`}
                              >
                                <input
                                  type="checkbox"
                                  checked={attenuationSelectedScopes.includes(scope)}
                                  onChange={() => toggleScope(scope)}
                                  className="accent-blue-500"
                                />
                                <span className="text-xs font-[family-name:var(--font-jetbrains-mono)]">
                                  {scope}
                                </span>
                              </label>
                            ))}
                          </div>
                        </div>
                      </div>

                      <button
                        onClick={createAttenuatedToken}
                        disabled={attenuationSelectedScopes.length === 0}
                        className="w-full px-6 py-3 rounded-lg bg-blue-500 text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        🔒 Create Attenuated Token ({attenuationSelectedScopes.length} scopes)
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="rounded-xl border border-blue-500/20 bg-blue-500/10 p-6">
                      <div className="flex items-start justify-between mb-4">
                        <div>
                          <h3 className="font-[family-name:var(--font-jetbrains-mono)] text-sm font-medium text-blue-500 mb-2">
                            🔒 Attenuated Token Created
                          </h3>
                          <p className="text-xs text-blue-400">{attenuatedToken.agent_name}</p>
                        </div>
                        <button
                          onClick={resetAttenuation}
                          className="text-xs text-blue-400 hover:text-blue-300 underline"
                        >
                          Reset
                        </button>
                      </div>
                      <div className="space-y-2 text-xs">
                        <div>
                          <span className="text-blue-400">Full Scopes ({attenuatedToken.full_scopes.length}):</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {attenuatedToken.full_scopes.map(s => (
                              <span key={s} className="px-2 py-0.5 bg-[var(--surface)] rounded text-[var(--text-muted)] font-[family-name:var(--font-jetbrains-mono)]">
                                {s}
                              </span>
                            ))}
                          </div>
                        </div>
                        <div>
                          <span className="text-blue-500 font-medium">Attenuated To ({attenuatedToken.attenuated_scopes.length}):</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {attenuatedToken.attenuated_scopes.map(s => (
                              <span key={s} className="px-2 py-0.5 bg-blue-500/20 rounded text-blue-500 font-[family-name:var(--font-jetbrains-mono)]">
                                {s}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6">
                      <h2 className="font-[family-name:var(--font-jetbrains-mono)] text-lg font-medium text-[var(--text)] mb-4">
                        Step 2: Test Token Usage
                      </h2>

                      <div className="space-y-4">
                        <div>
                          <label className="block text-sm font-medium text-[var(--text)] mb-3">
                            Try to request ({testScopes.length} selected):
                          </label>
                          <div className="max-h-48 overflow-y-auto border border-[var(--border)] rounded-lg p-3 bg-[var(--bg)]">
                            <div className="grid grid-cols-2 gap-2">
                              {attenuatedToken.full_scopes.map((scope) => (
                                <label
                                  key={scope}
                                  className={`flex items-center gap-2 px-3 py-2 rounded-md border transition-colors cursor-pointer ${
                                    testScopes.includes(scope)
                                      ? "border-[var(--accent)] bg-[var(--accent)]/10 text-[var(--accent)]"
                                      : "border-[var(--border)] bg-[var(--surface)] text-[var(--text-muted)] hover:border-[var(--accent)]/50"
                                  }`}
                                >
                                  <input
                                    type="checkbox"
                                    checked={testScopes.includes(scope)}
                                    onChange={() => toggleScope(scope)}
                                    className="accent-[var(--accent)]"
                                  />
                                  <span className="text-xs font-[family-name:var(--font-jetbrains-mono)]">
                                    {scope}
                                    {!attenuatedToken.attenuated_scopes.includes(scope) && " ⚠️"}
                                  </span>
                                </label>
                              ))}
                            </div>
                          </div>
                          <p className="text-xs text-[var(--text-muted)] mt-2">
                            ⚠️ = Not in attenuated token (will be denied)
                          </p>
                        </div>

                        <button
                          onClick={handleAuthorize}
                          disabled={loading || testScopes.length === 0}
                          className="w-full px-6 py-3 rounded-lg bg-[var(--accent)] text-white font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          {loading ? "Checking..." : `Test Authorization (${testScopes.length} scopes)`}
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Right Column - Results */}
          <div className="space-y-6">
            {error && (
              <div className="rounded-xl border border-red-500/20 bg-red-500/10 p-6">
                <p className="text-sm font-medium text-red-500 mb-2">Error</p>
                <p className="text-sm text-red-400">{error}</p>
              </div>
            )}

            {result && (
              <div
                className={`rounded-xl border p-6 ${
                  result.authorized
                    ? "border-green-500/20 bg-green-500/10"
                    : "border-red-500/20 bg-red-500/10"
                }`}
              >
                <div className="flex items-center gap-3 mb-4">
                  <div
                    className={`text-3xl ${
                      result.authorized ? "text-green-500" : "text-red-500"
                    }`}
                  >
                    {result.authorized ? "✅" : "❌"}
                  </div>
                  <div>
                    <p
                      className={`text-lg font-bold ${
                        result.authorized ? "text-green-500" : "text-red-500"
                      }`}
                    >
                      {result.authorized ? "AUTHORIZED" : "DENIED"}
                    </p>
                    <p className="text-sm text-[var(--text-muted)] mt-0.5">
                      {result.agent_name}
                    </p>
                  </div>
                </div>

                {result.is_attenuated && (
                  <div className="mb-4 px-3 py-2 rounded-lg bg-blue-500/10 border border-blue-500/20">
                    <p className="text-sm font-medium text-blue-500">🔒 Attenuated Token</p>
                  </div>
                )}

                <div className="space-y-3 font-[family-name:var(--font-jetbrains-mono)] text-sm">
                  {result.authorized_scopes.length > 0 && (
                    <div>
                      <span className="text-[var(--text-muted)] text-xs">Authorized:</span>
                      <div className="flex flex-wrap gap-1.5 mt-2">
                        {result.authorized_scopes.map((scope) => (
                          <span
                            key={scope}
                            className="px-2 py-1 rounded text-xs bg-green-500/20 text-green-500 border border-green-500/30"
                          >
                            ✓ {scope}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {result.denied_scopes.length > 0 && (
                    <div>
                      <span className="text-[var(--text-muted)] text-xs">Denied:</span>
                      <div className="flex flex-wrap gap-1.5 mt-2">
                        {result.denied_scopes.map((scope) => (
                          <span
                            key={scope}
                            className="px-2 py-1 rounded text-xs bg-red-500/20 text-red-500 border border-red-500/30"
                          >
                            ✗ {scope}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {result.reason && (
                    <div className="pt-3 border-t border-[var(--border)]">
                      <span className="text-[var(--text-muted)] text-xs">Details:</span>
                      <p className="text-[var(--text)] mt-1 text-xs">{result.reason}</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6">
              <h3 className="font-[family-name:var(--font-jetbrains-mono)] text-sm font-medium text-[var(--text)] mb-3">
                How Token Attenuation Works
              </h3>
              <div className="space-y-3 text-xs text-[var(--text-muted)]">
                <div>
                  <strong className="text-[var(--text)]">Step 1:</strong> Create an attenuated token by selecting a SUBSET of the agent's full scopes
                </div>
                <div>
                  <strong className="text-[var(--text)]">Step 2:</strong> Try to use that token to request scopes
                </div>
                <div>
                  <strong className="text-[var(--text)]">Result:</strong>
                  <ul className="list-disc list-inside mt-1 space-y-1">
                    <li>✅ Requests within attenuated scopes = Allowed</li>
                    <li>❌ Requests beyond attenuated scopes = Denied</li>
                  </ul>
                </div>
                <div className="pt-2 border-t border-[var(--border)] mt-3">
                  <strong className="text-[var(--accent)]">Example:</strong> Backend has [read, write]. Create token with only [read]. Try to use [write] → Denied!
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
