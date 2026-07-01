"""
Subagent C: Privacy Guardrail Auditor
Audits the drafted emails to ensure no internal metadata, background notes,
or raw email addresses are exposed in the final email body.
Flags violations and redacts or corrects them.
"""

import re
from typing import Dict, List, Tuple

def audit_draft(draft: str, alumnus: Dict[str, str]) -> Tuple[bool, str, List[str]]:
    """
    Audits the generated email draft.
    Returns (is_safe, sanitized_draft, violations_list).
    """
    violations = []
    sanitized_draft = draft

    # 1. Check for raw email address leaks in the body
    email = alumnus.get("Email")
    if email and email in sanitized_draft:
        violations.append(f"Exposed raw email address: {email}")
        sanitized_draft = sanitized_draft.replace(email, "[REDACTED EMAIL]")

    # 2. Check for bracketed metadata/placeholders (e.g., [Insert Name], [Special Notes: ...], [Industry])
    bracketed_patterns = [
        r"\[[^\]]*\]",  # anything inside square brackets
        r"\{[^\}]*\}",  # anything inside curly brackets
        r"\<[^\>]*\>"   # anything inside angle brackets (excluding HTML tags if any)
    ]
    for pattern in bracketed_patterns:
        found = re.findall(pattern, sanitized_draft)
        if found:
            for item in found:
                violations.append(f"Exposed placeholder/bracketed content: {item}")
                sanitized_draft = sanitized_draft.replace(item, "")

    # 3. Check for keywords leaks (e.g. system instructions, RSVP_Status, Special_Notes labels)
    leak_labels = ["special notes", "rsvp status", "system instructions", "industry:", "location:"]
    for label in leak_labels:
        if label in sanitized_draft.lower():
            # Get surrounding context to log the violation
            idx = sanitized_draft.lower().find(label)
            snippet = sanitized_draft[max(0, idx - 10):min(len(sanitized_draft), idx + len(label) + 15)]
            violations.append(f"Exposed internal metadata label/instruction: '{snippet}'")
            # Redact the keyword label
            pattern = re.compile(re.escape(label), re.IGNORECASE)
            sanitized_draft = pattern.sub("", sanitized_draft)

    # 4. Strip excessive trailing/leading whitespace or triple double quotes
    sanitized_draft = sanitized_draft.strip(' \t\n\r"')

    is_safe = len(violations) == 0
    return is_safe, sanitized_draft, violations

if __name__ == "__main__":
    # Test execution
    test_alumnus = {"Email": "alex@example.com"}
    test_draft = (
        "Dear Alex,\n\n"
        "We look forward to talking about your Special Notes: Wants to discuss AI agents. "
        "Contact us at alex@example.com or look at [Location].\n\n"
        "Warm regards,\nHearthstone Executive Committee"
    )
    safe, clean, viols = audit_draft(test_draft, test_alumnus)
    print(f"Is Safe: {safe}")
    print(f"Violations: {viols}")
    print("--- Clean Draft ---")
    print(clean)
