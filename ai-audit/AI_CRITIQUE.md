# AI Critique (200–300 words)

<!-- TODO(student): drafted by Claude Code from the audit tables in REPORT.md. Rewrite it in your own words, check every claim, then delete this line. -->

**Where the AI was wrong.** Some cases asserted rules the spec does not contain. R-28 expected a 400 when `confirmPassword` is missing, but that field belongs to the registration form in the UI, not to `POST /api/register`. R-04 tested a 255-character limit on the user name that was really borrowed from the product-name rule in FR-15. Both looked plausible. The mistakes only showed when each expected result was traced back to a requirement.

**Where it was biased.** The AI filled gaps in the spec with "typical REST" defaults instead of flagging them. It expected 429 for rate limiting and 415 for a wrong content type, although the spec defines neither. That is why 28 of the 141 audited cases ended up INCOMPLETE. Its invalid inputs were also textbook values: empty strings, a missing @, negative numbers.

**What it missed.** The bigger gaps were cross-endpoint and stack-specific. It treated each endpoint in isolation, so it never chained a self-registered `role=admin` account into creating a product (P-51). It also never checked whether a deleted user's token still works on the cart (C-51), or what `GET /api/users/me` exposes after registration (R-50). It skipped JavaScript boundaries such as 2^53, `__proto__` keys and integer overflow.

**Why.** The model only sees the prompt: one endpoint, with no runtime, no seed data and no knowledge of the Node/Express stack. It optimises for covering the techniques it was asked for, not for how this particular system can fail.

**Principle learned.** AI output is a draft hypothesis. Every expectation must cite a requirement or be labelled an assumption. The most valuable tests come from thinking across endpoints and about the technology stack, and that still needs a human reviewer.
