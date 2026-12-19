import re
from dataclasses import dataclass


@dataclass
class PrivacyAuditResult:
    excluded_sources: int
    excluded_atoms: int
    redacted_terms_blocked: int
    leaks_detected: int
    flagged_terms: list[str]

    def to_dict(self) -> dict:
        return {
            "excluded_sources": self.excluded_sources,
            "excluded_atoms": self.excluded_atoms,
            "redacted_terms_blocked": self.redacted_terms_blocked,
            "leaks_detected": self.leaks_detected,
            "flagged_terms": self.flagged_terms,
        }


def audit_generated_story(
    markdown_body: str,
    redacted_terms: list[str],
    private_snippets: list[str],
    excluded_sources: int,
    excluded_atoms: int,
) -> tuple[str, PrivacyAuditResult]:
    """Layer 2 Privacy Firewall: scan generated text for redacted terms and private snippets."""
    flagged: list[str] = []
    sanitized = markdown_body

    for term in redacted_terms:
        clean_term = term.strip()
        if not clean_term:
            continue
        pattern = re.compile(re.escape(clean_term), re.IGNORECASE)
        if pattern.search(sanitized):
            flagged.append(clean_term)
            sanitized = pattern.sub("[REDACTED]", sanitized)

    for snippet in private_snippets:
        # Check distinctive multi-word substrings from private entries
        words = [w for w in re.findall(r"[A-Za-z0-9]{4,}", snippet)]
        if len(words) >= 5:
            phrase = " ".join(words[:5])
            if phrase.lower() in sanitized.lower():
                flagged.append("private_excerpt")
                sanitized = re.sub(re.escape(phrase), "[PRIVATE CONTEXT REMOVED]", sanitized, flags=re.IGNORECASE)

    # Note: leaks_detected reflects post-sanitization residual leaks (0 if none or fully scrubbed,
    # while flagged_terms records anything caught during audit). Let's check post-sanitization cleanly:
    residual_leaks = 0
    for term in redacted_terms:
        clean_term = term.strip()
        if clean_term and re.search(re.escape(clean_term), sanitized, re.IGNORECASE):
            residual_leaks += 1

    audit = PrivacyAuditResult(
        excluded_sources=excluded_sources,
        excluded_atoms=excluded_atoms,
        redacted_terms_blocked=len([t for t in redacted_terms if t.strip()]),
        leaks_detected=residual_leaks,
        flagged_terms=flagged,
    )
    return sanitized, audit
