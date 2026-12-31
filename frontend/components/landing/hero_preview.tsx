/** Decorative product preview for the marketing hero (static, no agent logic). */

export function HeroPreview() {
    return (
        <div className="relative mx-auto w-full max-w-2xl lg:flex-1">
            <div className="pointer-events-none absolute -inset-x-8 top-1/4 h-2/3 rounded-full bg-[radial-gradient(ellipse_at_center,rgba(200,245,59,0.12),transparent_68%)] blur-2xl" aria-hidden />
            <span className="pointer-events-none absolute -right-4 -top-8 select-none text-[clamp(5rem,15vw,11rem)] font-bold leading-none tracking-[-0.09em] text-white/[0.025]" aria-hidden>
                CORA
            </span>
            <svg className="pointer-events-none absolute -inset-8 z-0 h-[calc(100%+4rem)] w-[calc(100%+4rem)] text-primary/25" viewBox="0 0 640 500" fill="none" aria-hidden>
                <path d="M38 365 176 215l88 60 128-156 202 86" stroke="currentColor" strokeWidth="1" strokeDasharray="4 8" />
                <circle cx="176" cy="215" r="4" fill="currentColor" />
                <circle cx="392" cy="119" r="4" fill="currentColor" />
                <circle cx="594" cy="205" r="4" fill="currentColor" />
            </svg>

            <div className="absolute left-0 top-[17%] z-0 w-[61%] -rotate-[7deg] overflow-hidden rounded-2xl border border-border bg-card/90 p-4 shadow-2xl shadow-black/40 backdrop-blur-md sm:p-5" aria-hidden>
                <div className="mb-5 flex items-center gap-2 border-b border-border pb-3">
                    <span className="size-2 rounded-full bg-primary/80" />
                    <span className="size-2 rounded-full bg-muted-foreground/30" />
                    <span className="size-2 rounded-full bg-muted-foreground/30" />
                </div>
                <div className="space-y-3">
                    <div className="h-2 w-1/3 rounded-full bg-primary/25" />
                    <div className="h-2 w-4/5 rounded-full bg-muted" />
                    <div className="h-2 w-2/3 rounded-full bg-muted" />
                    <div className="mt-6 grid grid-cols-3 gap-2">
                        <div className="h-16 rounded-lg border border-border bg-background/70" />
                        <div className="h-16 rounded-lg border border-border bg-background/70" />
                        <div className="h-16 rounded-lg border border-border bg-background/70" />
                    </div>
                </div>
            </div>

            <div className="relative z-10 ml-auto w-[83%] rotate-[2deg] overflow-hidden rounded-2xl border border-border bg-card shadow-2xl shadow-black/50 ring-1 ring-white/[0.04]">
                <div className="flex items-center gap-2 border-b border-border px-4 py-3">
                    <span className="size-2 rounded-full bg-primary" />
                    <span className="size-2 rounded-full bg-muted-foreground/40" />
                    <span className="size-2 rounded-full bg-muted-foreground/40" />
                    <span className="ml-2 text-xs text-muted-foreground">Workspace</span>
                </div>
                <div className="space-y-4 p-4 sm:p-5">
                    <div className="rounded-xl border border-border bg-background p-3.5">
                        <p className="text-[11px] font-medium text-muted-foreground">Prompt</p>
                        <p className="mt-1.5 text-sm leading-relaxed text-foreground">
                            Wireless headphones under $200 on allowed stores — links only.
                        </p>
                    </div>
                    <div className="space-y-2">
                        <div className="flex flex-wrap gap-2">
                            <span className="rounded-full bg-primary px-2.5 py-1 text-[11px] font-semibold text-primary-foreground">
                                Searching
                            </span>
                            <span className="rounded-full border border-border px-2.5 py-1 text-[11px] text-muted-foreground">
                                Step 3 · Best Buy
                            </span>
                        </div>
                        <p className="text-xs leading-relaxed text-muted-foreground">
                            Collecting product titles and outbound links…
                        </p>
                    </div>
                    <ul className="space-y-2 border-t border-border pt-3">
                        {[
                            { title: "Sony WH-CH720N", site: "bestbuy.com" },
                            { title: "JBL Tune 770NC", site: "newegg.com" },
                        ].map((item) => (
                            <li
                                key={item.title}
                                className="flex items-center justify-between gap-3 rounded-lg border border-border bg-background px-3 py-2"
                            >
                                <span className="truncate text-sm text-foreground">{item.title}</span>
                                <span className="shrink-0 font-mono text-[10px] text-muted-foreground">{item.site}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            </div>
        </div>
    );
}