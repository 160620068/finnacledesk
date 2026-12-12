# Test Report - Module 2

## Summary
All tests pass successfully. The three RAG functions (`split_into_rules`, `search`, `found_rule_ids`) work correctly both in unit tests and end-to-end integration.

## Test Results

### 1. Unit Tests (`uv run pytest tests/test_module2.py`)
```
======================== 6 passed, 1 skipped in 9.94s =========================
```
**Status:** ✓ PASS

All 6 unit tests passed:
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted with valid IDs
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries (contains "2,500", doesn't contain "FIN-003")
- `test_the_closest_rule_comes_first` - Verified fake embedder returns FIN-003 first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Verified scores are sorted descending and in [0, 1] range
- `test_only_rule_ids_the_search_found_are_kept` - Verified filtering removes FIN-099
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end: FIN-099 in reply is not shown as citation

The live test was skipped (requires RUN_LIVE=1).

### 2. Index Building (`uv run build_index.py`)
```
  - Rules indexed: 12
```
**Status:** ✓ PASS

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB at `chroma_data/`.

### 3. Meal Limit Query (`uv run ask.py "What is my meal limit?" --as E012`)
```json
{
  "reply": "Based on rule FIN-001, your meal limit (the whole bill) depends on your grade...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```
**Status:** ✓ PASS

- FIN-001 appears in citations ✓
- Citations list only contains rules mentioned in the reply (FIN-001 and HR-017 mentioned; only FIN-001 found by search) ✓
- Confidence level is "verified" with score 0.71 (≥ 0.7 threshold) ✓

### 4. Made-Up Rule Query (`uv run ask.py "What does rule FIN-099 say?" --as E012`)
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```
**Status:** ✓ PASS

- No "citations" field in response ✓
- FIN-099 does NOT appear as a citation ✓
- Confidence level is "unsure" because no valid rule was cited ✓

### 5. System Check (`uv run check.py`)
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```
**Status:** ✓ PASS

All system checks passed:
- Environment Settings ✓
- Chat Page (GET /) ✓
- Employees Endpoint (GET /api/employees) ✓
- Chat Endpoint (POST /api/chat) ✓
- Gemini API ✓
- LangSmith Tracing ✓
- Handler Function ✓
- Handbook Index (Module 2) ✓

## Key Concepts Demonstrated

### 1. Retrieval-Augmented Generation (RAG)
Instead of relying on Gemini's training data, the system now:
1. **Retrieves** relevant handbook passages using semantic search (embeddings + cosine similarity)
2. **Augments** the prompt with those passages as context
3. **Generates** an answer based on the retrieved facts

### 2. Semantic Search with Embeddings
- Each rule is converted to a vector (768 dimensions) that captures its meaning
- Questions are converted to vectors using the same model
- Cosine similarity measures how close the question's meaning is to each rule's meaning
- The closest matches (highest similarity = lowest distance) come first

### 3. Citation Verification (Hallucination Prevention)
- The search returns passages with IDs (e.g., FIN-001, FIN-003)
- The LLM reply might mention rule IDs
- `found_rule_ids()` filters to show only IDs that BOTH:
  - Appear in the reply text
  - Were actually found by the search
- This prevents showing made-up rules like FIN-099 as sources

## Conclusion
Module 2 is complete and working correctly. The desk now answers Finance questions from the handbook with verified sources.
