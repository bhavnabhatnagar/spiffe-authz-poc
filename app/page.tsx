const cards = [
  {
    title: "SPIFFE Auth Service",
    hint: "Validate SPIFFE SVIDs and authorize requests with scope-based access control.",
    link: "/spiffe-authz",
    status: "live"
  },
  { hint: "Something fun is brewing.", status: "coming-soon" },
  { hint: "Something fun is brewing.", status: "coming-soon" },
];

export default function Home() {
  return (
    <main className="min-h-screen px-6 py-16 sm:px-10 sm:py-24">
      <div className="mx-auto max-w-3xl">
        <header className="mb-14 text-center sm:mb-16">
          <h1
            className="font-[family-name:var(--font-jetbrains-mono)] text-4xl font-medium tracking-tight text-[var(--text)] sm:text-5xl"
          >
            Fun Zone
          </h1>
          <p className="mt-4 text-lg text-[var(--text-muted)] sm:text-xl">
            A cozy corner for small experiments.
          </p>
        </header>

        <ul className="grid gap-4 md:grid-cols-3 md:gap-5">
          {cards.map((card, index) => (
            <li key={index}>
              {card.link ? (
                <a href={card.link}>
                  <div
                    className="group rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6 transition-[box-shadow,border-color] duration-300 hover:border-[color-mix(in_srgb,var(--accent)_40%,var(--border))] hover:shadow-[0_0_24px_var(--glow)] motion-reduce:transition-none cursor-pointer"
                  >
                    <p
                      className="font-[family-name:var(--font-jetbrains-mono)] text-sm font-medium uppercase tracking-widest text-[var(--accent)]"
                    >
                      {card.title || "Coming soon"}
                    </p>
                    <p className="mt-3 text-sm text-[var(--text-muted)]">
                      {card.hint}
                    </p>
                    {card.status === "live" && (
                      <div className="mt-4 flex items-center gap-2">
                        <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse"></div>
                        <span className="text-xs text-green-500 font-medium">Live</span>
                      </div>
                    )}
                  </div>
                </a>
              ) : (
                <div
                  className="group rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6 transition-[box-shadow,border-color] duration-300 hover:border-[color-mix(in_srgb,var(--accent)_40%,var(--border))] hover:shadow-[0_0_24px_var(--glow)] motion-reduce:transition-none"
                >
                  <p
                    className="font-[family-name:var(--font-jetbrains-mono)] text-sm font-medium uppercase tracking-widest text-[var(--accent)]"
                  >
                    Coming soon
                  </p>
                  <p className="mt-3 text-sm text-[var(--text-muted)]">
                    {card.hint}
                  </p>
                </div>
              )}
            </li>
          ))}
        </ul>
      </div>
    </main>
  );
}
