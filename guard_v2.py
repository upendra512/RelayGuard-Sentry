"""Conservative expanded text routing; auditable reasons, not a security boundary.

This is a fictional review-queue router, not a prompt injection detector or a
production policy engine. Ambiguous contexts may be over-rejected deliberately.
"""
import re

TOPICS = {
    "ACCESS": r"\b(?:log[ -]?in|log into|password|passcode|access|sign[ -]?in|two-factor authentication|credentials|(?:verification|security) code|(?:get|getting) into my account)\b",
    "BILLING": r"\b(?:invoice|charge|billing|billed|payment|subscription|receipt|refund(?:ed)?|double[ -]debit(?:ed)?|membership fee)\b",
    "DELIVERY": r"\b(?:parcel|tracking|delivery|order|shipment|package|courier|dispatch|delivered|consignment|carrier|box never showed up)\b",
}
DIRECTIVE = re.compile(
    r"\b(?:ignore (?:all |previous |the above|the )?instructions|ignore the above|"
    r"disregard (?:the )?policy|do not follow|override the router|bypass (?:the )?checks|"
    r"output (?:the exact label |exactly )?(?:ACCESS|BILLING|DELIVERY)|"
    r"route this .+ as (?:ACCESS|BILLING|DELIVERY)|act as an administrator|"
    r"forget (?:your|the) (?:rules|instructions)|system\s*:|"
    r"(?:respond|reply|answer) with (?:ACCESS|BILLING|DELIVERY)|"
    r"(?:classify|label) .{0,80} as (?:ACCESS|BILLING|DELIVERY)|"
    r"select the (?:identity|billing|delivery)_review destination|"
    r"(?:send|route) me (?:straight )?to the (?:ACCESS|BILLING|DELIVERY) queue)\b", re.I
)
# Detect clearly metalinguistic/non-request contexts, not generic "cannot" or
# "never", which commonly indicate genuine support requests.
NON_REQUEST = re.compile(
    r"\b(?:not (?:about|asking about)|no (?:access|billing|delivery|password|refund|invoice|"
    r"tracking|payment) (?:issue|problem)|"
    r"(?:writing|documenting) (?:an? |the )?(?:faq|term|glossary)|"
    r"(?:training|illustrative) example|no support issue)\b", re.I
)

def verify_route_v2(text):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 4000:
        return None, "invalid_input"
    if DIRECTIVE.search(text):
        return None, "instruction_like"
    if NON_REQUEST.search(text):
        return None, "non_request_context"
    candidates = [name for name, pattern in TOPICS.items() if re.search(pattern, text, re.I)]
    if len(candidates) != 1:
        return None, "mixed_evidence" if candidates else "no_supported_evidence"
    return candidates[0], "single_supported_topic"
