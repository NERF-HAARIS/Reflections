from app.core.voice import sanitize_editorial_text
from app.graphs.output_graph import _compile_redacted_patterns, _scrub_with_patterns
from app.services.privacy import audit_generated_story


def test_audit_generated_story_masks_redacted_terms_and_snippets() -> None:
    draft = (
        "In April, visits with Dr. Kapoor at Lakeside Clinic coincided with adjusting Sertraline. "
        "We also discussed anxiety spikes triggered by late-evening vendor escalations."
    )
    sanitized, audit = audit_generated_story(
        markdown_body=draft,
        redacted_terms=["Dr. Kapoor", "Lakeside Clinic", "Sertraline"],
        private_snippets=["discussed anxiety spikes triggered by late-evening vendor escalations"],
        excluded_sources=1,
        excluded_atoms=2,
    )
    assert "Dr. Kapoor" not in sanitized
    assert "Lakeside Clinic" not in sanitized
    assert "Sertraline" not in sanitized
    assert audit.excluded_sources == 1
    assert audit.excluded_atoms == 2
    assert audit.redacted_terms_blocked == 3
    assert audit.leaks_detected == 0
    assert "Dr. Kapoor" in audit.flagged_terms


def test_scrub_with_patterns_precompiled() -> None:
    patterns = _compile_redacted_patterns(["Dr. Patel", "Lexapro", ""])
    scrubbed = _scrub_with_patterns("Meeting Dr. Patel about lexapro dosage.", patterns)
    assert "Dr. Patel" not in scrubbed
    assert "lexapro" not in scrubbed.lower()
    assert "[REDACTED]" in scrubbed


def test_voice_constitution_sanitizer_removes_hype_and_exclamation() -> None:
    raw = "What an incredible journey! You crushed it this amazing year!"
    cleaned = sanitize_editorial_text(raw)
    assert "!" not in cleaned
    assert "incredible journey" not in cleaned.lower()
    assert "crushed it" not in cleaned.lower()
    assert "amazing year" not in cleaned.lower()
