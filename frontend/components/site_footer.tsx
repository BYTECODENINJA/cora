import Link from "next/link";

type SiteFooterProps = {
    tone?: "dark" | "light";
};

export function SiteFooter({ tone = "light" }: SiteFooterProps) {
    const isDark = tone === "dark";

    return (
        <footer
            className={
                isDark
                    ? "border-t border-border bg-background"
                    : "border-t border-border bg-card"
            }
        >
            <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-12 sm:flex-row sm:items-center sm:justify-between sm:px-6">
                <div>
                    <p className="text-sm font-medium text-primary">
                        cora
                    </p>
                    <p className="mt-1 text-sm text-muted-foreground">
                        Recommendations and links only — no checkout in the agent.
                    </p>
                </div>
                <div className="flex flex-wrap gap-6 text-sm font-medium">
                    <Link
                        href="https://github.com"
                        className={
                            "text-muted-foreground underline-offset-4 transition hover:text-primary hover:underline"
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                    >
                        GitHub
                    </Link>
                    <a
                        href="#"
                        className={
                            "text-muted-foreground underline-offset-4 transition hover:text-primary hover:underline"
                        }
                    >
                        Documentation
                    </a>
                </div>
            </div>
        </footer>
    );
}