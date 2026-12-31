import Link from "next/link";

import { HeroPreview } from "@/components/landing/hero_preview";
import { SiteFooter } from "@/components/site_footer";
import { SiteHeader } from "@/components/site_header";
import { CORE_SOURCE_DOMAINS, EXTENDED_SOURCE_HINT } from "@/lib/sources";

const STEPS = [
  {
    title: "Ask in plain language",
    body: "Pick a category — news, products, travel, references — and describe what you need.",
  },
  {
    title: "Watch the browser work",
    body: "The agent opens real pages on allowlisted sites and streams progress to your dashboard.",
  },
  {
    title: "Open links you trust",
    body: "You get titles, short notes, and URLs. No cart, checkout, or payments in the agent.",
  },
];

const TRUST = [
  {
    title: "Allowlist only",
    body: "Navigation stays on approved hosts — not the open web.",
  },
  {
    title: "Links, not purchases",
    body: "The agent never checks out. You decide what to open elsewhere.",
  },
  {
    title: "Pause when needed",
    body: "Sign-in walls and CAPTCHA pause the run until you continue.",
  },
];

export default function Home() {
  return (
      <div className="min-h-screen overflow-hidden bg-background text-foreground">
        <SiteHeader tone="dark" />

        <main>
          <section className="relative overflow-hidden border-b border-border">
            <div
                aria-hidden
                className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_65%_55%_at_77%_42%,rgba(81,103,23,0.2),transparent_70%),radial-gradient(ellipse_55%_45%_at_0%_0%,rgba(200,245,59,0.055),transparent_72%)]"
            />

            <div className="relative mx-auto flex max-w-7xl flex-col gap-12 px-4 py-16 sm:px-6 sm:py-20 lg:min-h-[640px] lg:flex-row lg:items-center lg:gap-10 lg:py-24">
              <div className="relative z-10 max-w-2xl lg:flex-1">
                <p className="eyebrow text-[11px] font-semibold uppercase tracking-[0.14em] text-primary">
                  Browser agent · Curated sources
                </p>
                <h1 className="mt-5 max-w-xl text-5xl font-bold leading-[1.04] tracking-[-0.055em] text-foreground sm:text-6xl lg:text-[4.25rem]">
                  Research on trusted sites.
                  <span className="mt-3 block text-[#7E828A]">Bring back links, not checkout.</span>
                </h1>
                <div className="mt-9 flex flex-wrap items-center gap-3">
                  <Link
                      href="/app"
                      className="inline-flex items-center justify-center rounded-full bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition hover:bg-primary/90"
                  >
                    Open workspace
                  </Link>
                  <a
                      href="#sources"
                      className="inline-flex items-center justify-center rounded-full border border-border px-6 py-3 text-sm font-medium text-foreground transition hover:border-primary/40 hover:bg-muted"
                  >
                    View allowlist
                  </a>
                </div>
                <dl className="mt-10 flex flex-wrap gap-x-8 gap-y-5 border-t border-border pt-6 sm:gap-x-10">
                  <div className="flex items-center gap-3">
                    <dd className="flex size-10 items-center justify-center rounded-full border border-primary/30 bg-primary/10 text-base font-bold tabular-nums text-primary">5</dd>
                    <div>
                      <dt className="text-[11px] uppercase tracking-[0.1em] text-muted-foreground">Core domains</dt>
                      <dd className="mt-0.5 text-sm font-semibold tabular-nums text-foreground">5</dd>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="flex size-10 items-center justify-center rounded-full border border-border bg-card text-sm font-semibold text-primary" aria-hidden>↗</span>
                    <div>
                      <dt className="text-[11px] uppercase tracking-[0.1em] text-muted-foreground">Output</dt>
                      <dd className="mt-0.5 text-sm font-semibold text-foreground">Links</dd>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="flex size-10 items-center justify-center rounded-full border border-border bg-card text-sm font-semibold text-primary" aria-hidden>—</span>
                    <div>
                      <dt className="text-[11px] uppercase tracking-[0.1em] text-muted-foreground">Checkout</dt>
                      <dd className="mt-0.5 text-sm font-semibold text-foreground">Never</dd>
                    </div>
                  </div>
                </dl>
                <div className="mt-7 flex max-w-lg items-center gap-4 border-t border-border/70 pt-6">
                  <span className="flex size-11 shrink-0 items-center justify-center rounded-full bg-primary text-xl font-bold text-primary-foreground" aria-hidden>↗</span>
                  <p className="text-sm leading-relaxed text-muted-foreground">
                    An autonomous assistant that browses allowlisted stores and publishers, then
                    returns recommendation links with clear limits built in.
                  </p>
                </div>
              </div>
              <div className="relative w-full lg:flex-1">
                <HeroPreview />
              </div>
            </div>
          </section>

          <section className="border-b border-border bg-[#16181A] py-20 sm:py-24">
            <div className="mx-auto max-w-7xl px-4 sm:px-6">
              <div className="grid gap-5 md:grid-cols-2 md:items-end">
                <div>
                  <p className="eyebrow mb-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-primary">From question to links</p>
                  <h2 className="text-3xl font-bold leading-[1.12] tracking-[-0.04em] text-foreground sm:text-4xl">
                    How it <span className="text-[#7E828A]">works</span>
                  </h2>
                </div>
                <p className="max-w-xl text-sm leading-relaxed text-muted-foreground md:justify-self-end">
                  Three steps from question to a link list you can verify yourself.
                </p>
              </div>
              <ol className="mt-12 grid gap-4 md:grid-cols-3">
                {STEPS.map((step, index) => (
                    <li
                        key={step.title}
                        className={`relative flex min-h-56 flex-col rounded-2xl border p-6 sm:p-7 ${index === 1 ? "-translate-y-0 border-primary bg-primary text-primary-foreground shadow-[0_20px_60px_rgba(200,245,59,0.12)] md:-translate-y-3" : "border-border bg-card"}`}
                    >
                      <span className={`text-xs font-semibold tabular-nums tracking-[0.12em] ${index === 1 ? "text-primary-foreground/60" : "text-primary"}`}>
                        {String(index + 1).padStart(2, "0")}.
                      </span>
                      <h3 className={`mt-8 text-xl font-semibold tracking-tight ${index === 1 ? "text-primary-foreground" : "text-foreground"}`}>{step.title}</h3>
                      <p className={`mt-3 text-sm leading-relaxed ${index === 1 ? "text-primary-foreground/75" : "text-muted-foreground"}`}>{step.body}</p>
                      {index === 1 && (
                        <a href="#sources" className="mt-auto inline-flex pt-6 text-sm font-semibold text-primary-foreground underline-offset-4 hover:underline">
                          Learn More →
                        </a>
                      )}
                    </li>
                ))}
              </ol>
            </div>
          </section>

          <section className="relative overflow-hidden border-b border-border py-20 sm:py-24">
            <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_40%_60%_at_18%_50%,rgba(200,245,59,0.06),transparent)]" aria-hidden />
            <div className="relative mx-auto grid max-w-7xl items-center gap-14 px-4 sm:px-6 lg:grid-cols-[1.1fr_0.9fr] lg:gap-20">
              <div className="relative mx-auto min-h-[330px] w-full max-w-xl">
                <svg className="absolute inset-0 h-full w-full overflow-visible" viewBox="0 0 600 340" fill="none" aria-hidden>
                  <defs>
                    <linearGradient id="trust-line" x1="60" y1="250" x2="540" y2="72" gradientUnits="userSpaceOnUse">
                      <stop stopColor="#52641d" />
                      <stop offset="1" stopColor="#C8F53B" />
                    </linearGradient>
                    <filter id="trust-glow" x="-20%" y="-30%" width="140%" height="160%">
                      <feGaussianBlur stdDeviation="8" result="blur" />
                      <feComposite in="SourceGraphic" in2="blur" operator="over" />
                    </filter>
                  </defs>
                  <path d="M42 278C142 262 170 188 261 204s120-88 190-87 74-43 112-66" stroke="#C8F53B" strokeOpacity=".12" strokeWidth="18" filter="url(#trust-glow)" />
                  <path d="M42 278C142 262 170 188 261 204s120-88 190-87 74-43 112-66" stroke="url(#trust-line)" strokeWidth="2" />
                  <circle cx="126" cy="250" r="7" fill="#121315" stroke="#C8F53B" strokeWidth="2" />
                  <circle cx="261" cy="204" r="7" fill="#121315" stroke="#C8F53B" strokeWidth="2" />
                  <circle cx="451" cy="117" r="7" fill="#121315" stroke="#C8F53B" strokeWidth="2" />
                </svg>
                <div className="absolute left-0 top-[9%] rounded-xl border border-border bg-card/90 px-4 py-3 shadow-xl backdrop-blur-md">
                  <p className="text-[10px] font-medium uppercase tracking-[0.12em] text-muted-foreground">Core domains</p>
                  <p className="mt-1 text-2xl font-bold tabular-nums text-foreground">5</p>
                </div>
                <div className="absolute right-[2%] top-[5%] rounded-xl border border-primary/25 bg-card/95 px-4 py-3 shadow-xl shadow-primary/5 backdrop-blur-md">
                  <p className="text-[10px] font-medium uppercase tracking-[0.12em] text-muted-foreground">Output</p>
                  <p className="mt-1 text-lg font-semibold text-primary">Links</p>
                </div>
                <div className="absolute bottom-[2%] left-[28%] rounded-xl border border-border bg-card/90 px-4 py-3 shadow-xl backdrop-blur-md">
                  <p className="text-[10px] font-medium uppercase tracking-[0.12em] text-muted-foreground">Checkout</p>
                  <p className="mt-1 text-lg font-semibold text-foreground">Never</p>
                </div>
              </div>
              <div>
                <p className="eyebrow mb-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-primary">Trust by design</p>
                <h2 className="text-3xl font-bold leading-[1.12] tracking-[-0.04em] text-foreground sm:text-4xl">
                  Built with <span className="text-[#7E828A]">clear boundaries</span>
                </h2>
                <ul className="mt-8 space-y-5">
                  {TRUST.map((item) => (
                    <li key={item.title} className="flex gap-4 border-b border-border pb-5 last:border-0">
                      <span className="mt-1 flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-bold text-primary" aria-hidden>✓</span>
                      <div>
                        <h3 className="text-sm font-semibold text-foreground">{item.title}</h3>
                        <p className="mt-1 text-sm leading-relaxed text-muted-foreground">{item.body}</p>
                      </div>
                    </li>
                  ))}
                </ul>
                <div className="mt-8 flex flex-wrap items-center gap-5">
                  <Link href="/app" className="inline-flex items-center justify-center rounded-full bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition hover:bg-primary/90">
                    Open workspace
                  </Link>
                  <a href="#sources" className="text-sm font-medium text-muted-foreground underline-offset-4 transition hover:text-primary hover:underline">
                    View allowlist
                  </a>
                </div>
              </div>
            </div>
          </section>

          <section id="sources" className="border-b border-border bg-[#16181A] py-16 sm:py-20">
            <div className="mx-auto max-w-7xl px-4 sm:px-6">
              <div className="max-w-2xl">
                <p className="eyebrow mb-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-primary">Curated destinations</p>
                <h2 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
                  Allowlisted <span className="text-[#7E828A]">sources</span>
                </h2>
                <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
                  Five core domains from the product spec — two trusted sites each. Extended categories
                  use the same allowlist model.
                </p>
              </div>
              <ul className="mt-9 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {CORE_SOURCE_DOMAINS.map((domain) => (
                    <li
                        key={domain.id}
                        className="rounded-2xl border border-border bg-card p-5 transition hover:border-primary/30"
                    >
                      <p className="text-[11px] font-semibold uppercase tracking-[0.12em] text-primary">{domain.label}</p>
                      <h3 className="mt-2 text-base font-semibold text-foreground">{domain.description}</h3>
                      <p className="mt-3 font-mono text-xs text-muted-foreground">
                        {domain.primary}
                        <span className="text-border"> · </span>
                        {domain.secondary}
                      </p>
                    </li>
                ))}
                <li className="flex flex-col justify-center rounded-2xl border border-dashed border-border bg-background p-5">
                  <h3 className="text-base font-semibold text-foreground">Extended</h3>
                  <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{EXTENDED_SOURCE_HINT}</p>
                </li>
              </ul>
              <div className="mt-12 flex flex-col items-start justify-between gap-6 rounded-2xl border border-border bg-card p-6 sm:flex-row sm:items-center sm:p-8">
                <div>
                  <p className="text-lg font-semibold text-foreground">Try a search</p>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Live preview, history, exports, and run settings — all in the workspace.
                  </p>
                </div>
                <Link
                    href="/app"
                    className="inline-flex shrink-0 rounded-full bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition hover:bg-primary/90"
                >
                  Go to app
                </Link>
              </div>
            </div>
          </section>
        </main>

        <SiteFooter tone="dark" />
      </div>
  );
}