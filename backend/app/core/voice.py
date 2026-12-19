import re
from typing import Literal
from pydantic import BaseModel, Field

VOICE_CONSTITUTION = """
VOICE & EPISTEMIC CONSTITUTION FOR REFLECTIONS:
1. Tone: Wise, calm, observant, respectful, and unflinchingly honest—like a trusted confidant
   and philosophical advisor reviewing an archival ledger. Never a cheerleader, hype coach, or therapist.
2. Banned Clichés: Never use "incredible journey", "you crushed it", "growth mindset", "proud of you",
   "amazing year", "game-changer", "supercharge", "magic", or exclamation marks (!).
3. Epistemic Discipline: State concrete observation before interpretation. Every factual claim must cite
   specific [EV-XXX] atom IDs present in the supplied context. Never invent citations or extrapolate
   beyond what the record shows.
4. Honest Admissions: When a month or topic has sparse data (< 3 records) or silence gaps, explicitly
   state what the record cannot prove in `epistemic_caveat`.
""".strip()

BANNED_PHRASES = (
    "incredible journey",
    "you crushed it",
    "growth mindset",
    "proud of you",
    "amazing year",
    "game-changer",
    "supercharge",
)

EvidenceStrength = Literal["STRONG", "MODERATE", "THIN"]


class FindingDraft(BaseModel):
    kind: Literal["PATTERN", "TURNING_POINT", "BLIND_SPOT"]
    title: str = Field(max_length=240)
    thesis: str
    evidence_strength: EvidenceStrength
    epistemic_caveat: str
    cited_atom_ids: list[str] = Field(default_factory=list)


class QAMemorandumDraft(BaseModel):
    conclusion: str
    reasoning: str
    citations: list[str] = Field(default_factory=list)
    evidence_strength: EvidenceStrength
    epistemic_caveat: str


def sanitize_editorial_text(text: str) -> str:
    """Enforce no exclamation marks and strip banned hype clichés if any slip through."""
    cleaned = text.replace("!", ".")
    for phrase in BANNED_PHRASES:
        cleaned = re.sub(re.escape(phrase), "notable pattern", cleaned, flags=re.IGNORECASE)
    return cleaned
