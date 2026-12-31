import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const nav = [
    { href: "/", label: "Home" },
    { href: "/app", label: "App" },
    { href: "/history", label: "History" },
];

type SiteHeaderProps = {
    tone?: "dark" | "light";
    className?: string;
};

export function SiteHeader({ tone = "light", className }: SiteHeaderProps) {
    return (
        <header
            data-tone={tone}
            className={cn(
                "sticky top-0 z-50 border-b border-border bg-card/90 backdrop-blur-xl supports-[backdrop-filter]:bg-opacity-90",
                className,
            )}
        >
            <div className="relative mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">
                <Link
                    href="/"
                    className={cn(
                        "flex items-center gap-2 font-semibold tracking-tight text-primary",
                    )}
                >
          <span
        className="flex size-8 items-center justify-center rounded-lg border border-primary/30 bg-primary/10 text-xs font-semibold tracking-tight text-primary"
          >
            AW
          </span>
                    <span className="hidden font-medium sm:inline">cora</span>
                </Link>
                <nav className="absolute left-1/2 hidden -translate-x-1/2 items-center gap-1 sm:flex" aria-label="Main">
                    {nav.map((item) => (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={cn(
                                buttonVariants({ variant: "ghost", size: "sm" }),
                                "rounded-full px-3 text-muted-foreground hover:bg-muted hover:text-foreground",
                            )}
                        >
                            {item.label}
                        </Link>
                    ))}
                </nav>
                <Link
                    href="/app"
                    className={cn(
                        buttonVariants({ size: "sm", variant: "default" }),
                        "h-9 rounded-full px-4 text-primary-foreground",
                    )}
                >
                    Open app
                </Link>
            </div>
        </header>
    );
}
