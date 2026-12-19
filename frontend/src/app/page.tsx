"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { motion } from "framer-motion";
import { apiFetch, ApiError } from "@/lib/api";
import { useAuthStore, AuthUser } from "@/store/auth";

interface TokenResponse {
  access_token: string;
  user: AuthUser;
}

type PreviewTab = "ledger" | "reckoning" | "monograph";

const PREVIEW_CONTENT: Record<
  PreviewTab,
  {
    kicker: string;
    status: string;
    quote: string;
    sublabel: string;
    detail: string;
    footerLeft: string;
    footerRight: string;
  }
> = {
  ledger: {
    kicker: "01 / SOURCE REGISTER · 2026 PERSONAL",
    status: "2 PRIVATE LOCKED",
    quote:
      "August carried 114 calendar hours and a 26-day silence gap in your personal journal.",
    sublabel: "SILENCE & COVERAGE STRIP",
    detail: "08 AUG · THIN NARRATIVE (< 3 ENTRIES) · PRIVATE THERAPY NOTES EXCLUDED",
    footerLeft: "4 SOURCES INDEXED · 142 ATOMS",
    footerRight: "LOCAL PRIVACY LOCK",
  },
  reckoning: {
    kicker: "BLIND SPOT / Q3 / STRONG EVIDENCE",
    status: "V1 → REVISED",
    quote:
      "Recurring Tuesday/Thursday syncs consumed 38% of deep-work mornings while stated priority was product craft.",
    sublabel: "CITED RECORD ATOMS",
    detail: "[EV-014] AUG CALENDAR · [EV-019] Q3 RETRO · [EV-031] JOURNAL SILENCE",
    footerLeft: "RECORD ↔ CHALLENGE",
    footerRight: "THIN-EVIDENCE HONESTY",
  },
  monograph: {
    kicker: "ANNUAL MONOGRAPH · VELLUM EDITION",
    status: "0 LEAKS DETECTED",
    quote:
      "A quieter year of fewer commitments, anchored by auditing recurring meetings before January 15.",
    sublabel: "PRIVACY AUDIT STAMP",
    detail: "12 PRIVATE ATOMS EXCLUDED · 3 REDACTED TERMS BLOCKED · PUBLIC SLUG READY",
    footerLeft: "AUDIENCE / CLOSE CIRCLE",
    footerRight: "SHAREABLE /S/[SLUG]",
  },
};

export default function EntryCoverPage() {
  const router = useRouter();
  const setSession = useAuthStore((s) => s.setSession);
  const [activeTab, setActiveTab] = useState<PreviewTab>("reckoning");
  const [demoLoading, setDemoLoading] = useState(false);
  const [demoError, setDemoError] = useState<string | null>(null);

  const handleDemoLogin = async () => {
    setDemoLoading(true);
    setDemoError(null);
    try {
      const res = await apiFetch<TokenResponse>("/api/v1/auth/demo", {
        method: "POST",
        skipAuth: true,
      });
      setSession(res.access_token, res.user);
      router.push("/ledger");
    } catch (err) {
      const message =
        err instanceof ApiError
          ? err.message
          : "Backend unavailable. Start the API and seed the demo workspace.";
      setDemoError(message);
    } finally {
      setDemoLoading(false);
    }
  };

  const preview = PREVIEW_CONTENT[activeTab];

  return (
    <div className="min-h-screen bg-ink text-paper flex flex-col justify-between">
      {/* Top editorial bar */}
      <header className="w-full border-b border-line">
        <div className="max-w-[1440px] mx-auto px-6 md:px-12 lg:px-20 h-[72px] flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3 group">
            <span className="w-7 h-7 border border-line bg-ink-raised flex items-center justify-center font-serif text-sm text-seal-light">
              R
            </span>
            <span className="font-serif text-lg tracking-tight text-paper">
              Reflections
            </span>
          </Link>

          <nav className="flex items-center gap-6 md:gap-8">
            <Link
              href="/login"
              className="app-kicker text-muted hover:text-paper transition-colors"
            >
              Sign In
            </Link>
            <Link
              href="/signup"
              className="app-kicker text-muted hover:text-paper transition-colors"
            >
              Sign Up
            </Link>
            <button
              type="button"
              onClick={handleDemoLogin}
              disabled={demoLoading}
              className="seal-action"
            >
              {demoLoading ? "Opening..." : "Demo Workspace →"}
            </button>
          </nav>
        </div>
      </header>

      {/* Single-viewport editorial hero */}
      <main className="flex-1 flex items-center">
        <div className="w-full max-w-[1440px] mx-auto px-6 md:px-12 lg:px-20 py-10 lg:py-12">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-16 items-center">
            {/* Left thesis column */}
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.45 }}
              className="lg:col-span-6 space-y-7"
            >
              <div className="flex items-center gap-2.5">
                <span className="w-1.5 h-1.5 rounded-full bg-seal inline-block" />
                <span className="app-kicker text-muted">
                  Honest reflection, grounded in the record
                </span>
              </div>

              <h1 className="app-display text-5xl sm:text-6xl xl:text-[76px] text-paper">
                An honest
                <br />
                <span className="italic text-seal-light">account</span> of the
                <br />
                year you lived.
              </h1>

              <p className="text-base md:text-[17px] leading-relaxed text-muted max-w-xl">
                Bring calendars, journals, CSVs, and retrospectives. Uncover
                patterns and silence gaps tied to evidence, challenge conclusions
                where memory and record diverge, and leave with a grounded plan
                and private-safe monograph.
              </p>

              <div className="flex flex-wrap items-center gap-4 pt-1">
                <Link href="/signup" className="seal-action">
                  Begin Your Ledger →
                </Link>
                <button
                  type="button"
                  onClick={handleDemoLogin}
                  disabled={demoLoading}
                  className="ghost-action"
                >
                  {demoLoading ? "Opening Demo..." : "Open Demo Workspace →"}
                </button>
              </div>

              {demoError && (
                <p
                  role="alert"
                  className="border-l-2 border-danger pl-3 text-xs font-mono text-danger"
                >
                  {demoError}
                </p>
              )}

              <div className="pt-4 border-t border-line flex flex-wrap items-center gap-x-8 gap-y-2">
                <span className="app-kicker text-muted">
                  <span className="text-success mr-2">✓</span>
                  Private by design · 0 leaks
                </span>
                <span className="app-kicker text-muted">
                  Record → Reckoning → Monograph
                </span>
              </div>
            </motion.div>

            {/* Right editorial specimen panel */}
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.08 }}
              className="lg:col-span-6"
            >
              <div className="editorial-panel">
                {/* Panel window bar */}
                <div className="px-4 py-3 border-b border-line flex items-center justify-between">
                  <div className="flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-seal" />
                    <span className="w-2 h-2 rounded-full bg-paper/20" />
                    <span className="w-2 h-2 rounded-full bg-paper/20" />
                  </div>
                  <span className="app-kicker text-muted">
                    Reflections / Desk
                  </span>
                </div>

                {/* Three-surface tabs */}
                <div className="grid grid-cols-3 border-b border-line">
                  {(
                    [
                      { key: "ledger", label: "01 Ledger" },
                      { key: "reckoning", label: "02 Reckoning" },
                      { key: "monograph", label: "03 Monograph" },
                    ] as const
                  ).map((tab) => {
                    const isActive = activeTab === tab.key;
                    return (
                      <button
                        key={tab.key}
                        type="button"
                        onClick={() => setActiveTab(tab.key)}
                        className={`py-3 px-3 app-kicker text-center transition-colors border-r last:border-r-0 border-line cursor-pointer ${
                          isActive
                            ? "bg-seal text-[#fffaf0]"
                            : "bg-ink-raised text-muted hover:text-paper"
                        }`}
                      >
                        {tab.label}
                      </button>
                    );
                  })}
                </div>

                {/* Panel body */}
                <div className="p-6 md:p-8 space-y-6 bg-ink-soft">
                  <div className="flex items-center justify-between gap-4">
                    <span className="app-kicker text-seal-light">
                      {preview.kicker}
                    </span>
                    <span className="app-kicker px-2 py-1 border border-line text-muted">
                      {preview.status}
                    </span>
                  </div>

                  <p className="font-serif text-xl md:text-2xl leading-snug text-paper border-b border-line pb-6">
                    {preview.quote}
                  </p>

                  <div className="space-y-2">
                    <span className="app-kicker text-muted block">
                      {preview.sublabel}
                    </span>
                    <p className="font-mono text-xs text-paper/80 tracking-wide leading-relaxed">
                      {preview.detail}
                    </p>
                  </div>

                  <div className="pt-4 border-t border-line flex items-center justify-between gap-4">
                    <span className="app-kicker text-muted">
                      {preview.footerLeft}
                    </span>
                    <span className="app-kicker text-muted">
                      {preview.footerRight}
                    </span>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </main>

      {/* Quiet bottom rule */}
      <footer className="w-full border-t border-line">
        <div className="max-w-[1440px] mx-auto px-6 md:px-12 lg:px-20 py-4 flex flex-wrap items-center justify-between gap-4">
          <span className="app-kicker text-muted">
            © 2026 Reflections · Personal & Team Reckoning
          </span>
          <span className="app-kicker text-muted">
            Grounded in evidence · Honest where silent
          </span>
        </div>
      </footer>
    </div>
  );
}
