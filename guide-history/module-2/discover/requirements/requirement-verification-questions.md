# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When a rule's text is extracted, should it include the rule's own heading (e.g., "### FIN-001 Meals") or only the content that follows?

**Options:**
- A. Include the heading in the `text` field
- B. Exclude the heading from `text` (only the paragraph after it)
- C. Include it in `full_content` but not in `text`
- **D. The heading should not be in `text`; `full_content` = f"{rule_id} {title}\n\n{text}"** ← Recommended

**Why:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`, which shows `text` is just the paragraph, and the heading is reconstructed in `full_content`.

[Answer]: D D - Exclude the heading from text. Extract the content from the end of its heading to the next rule heading or to the end of the handbook. Construct full_content as specified in the docstring.

---

## Question 2: Whitespace in rule text
Should leading/trailing whitespace be preserved, or should each rule's text be stripped?

**Options:**
- **A. Strip leading and trailing whitespace** ← Recommended
- B. Preserve all whitespace exactly as it appears
- C. Strip only leading whitespace
- D. Other (please describe)

**Why:** Clean text is easier to work with and test. The docstring says "with spaces trimmed."

[Answer]: A A - Strip leading and trailing whitespace from each rule's text while preserving its internal content.

---

## Question 3: Empty or malformed rules
If the handbook has a heading that matches RULE_ID_PATTERN but has no text (empty content before the next heading), should it still be included?

**Options:**
- **A. Include it with empty text ("")** ← Recommended
- B. Skip it entirely
- C. Raise an error
- D. Other (please describe)

**Why:** Including empty rules is safer (they can be filtered later if needed), and the tests expect exactly 12 rules from the saved handbook.

[Answer]: A A - Include a rule with empty text if it has a valid rule ID. Skip any section that does not contain a valid rule ID.

---

## Question 4: Score clamping
When calculating score = 1 - distance, should negative scores (if distance > 1) be clamped to 0?

**Options:**
- **A. Clamp to [0, 1] range** ← Recommended
- B. Allow negative scores
- C. Raise an error if distance > 1
- D. Other (please describe)

**Why:** The requirement says "score from 0 to 1", and cosine distance can theoretically exceed 1 with floating-point errors.

[Answer]: A A - Calculate the score as 1 minus the cosine distance and clamp it between 0 and 1. Return passages best first, in the order Chroma returns them. Return an empty list only when the search finds nothing. If the index has not been built, let the error from open_collection() propagate, asking the user to run build_index.py. Do not catch this error in search().

---

## Question 5: Rule ID matching in found_rule_ids()
Should the matching be case-sensitive when finding rule IDs in the reply?

**Options:**
- **A. Case-sensitive (FIN-001 matches, fin-001 does not)** ← Recommended
- B. Case-insensitive
- C. Other (please describe)

**Why:** The handbook uses uppercase rule IDs consistently, and the RULE_ID pattern requires capital letters.

[Answer]: A A - Match rule IDs case-sensitively and exactly, using the given RULE_ID pattern in handbook_search.py.

---

## Question 6: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and also FIN-001..."), should it appear once or twice in the result?

**Options:**
- **A. Once (deduplicate, keep first occurrence order)** ← Recommended
- B. Multiple times (every mention)
- C. Other (please describe)

**Why:** Sources are shown as a list; repeating the same source is redundant. The test shows a list of unique IDs.

[Answer]: A A - Return each rule ID only once, in the order it first appears in the reply. Include only IDs that were returned by the search. Use plain Python without any additional AI call.

---

## Assumptions

1. **The saved handbook in `handbook/finance-policy.md` is the source of truth** for testing and has exactly 12 rules.

2. **Chroma's cosine distance metric is already configured** in the collection (metadata `{"hnsw:space": "cosine"}`), so the query will return cosine distances.

3. **The RULE_ID_PATTERN regex correctly matches all rule headings** in the handbook (format: `### **RULE-ID Title**`).

4. **TOP_K is sufficient** to return all relevant passages; we don't need to handle cases where more than TOP_K passages exist.

5. **The embeddings are deterministic** for the same input text, so testing with a fake embedder is reliable.

6. **Empty passages are allowed** in the search results (a passage might theoretically have empty text, though unlikely).
