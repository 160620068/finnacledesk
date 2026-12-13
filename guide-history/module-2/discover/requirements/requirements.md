# Requirements - Module 2: RAG over the Finance Handbook

## Goal
Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. The Finance team must be able to verify every answer, so the desk shows only rules that the search actually found—never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into indexed passages
**What:** Parse the Finance handbook into 12 separate rules, each with its rule ID (e.g., FIN-001), title, text content, and a combined full_content field for embedding.

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from after its heading to the start of the next heading (or end of file), with whitespace stripped.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that the saved handbook produces exactly 12 rules with correct structure.

### FR2: Search by semantic similarity
**What:** Given a question, find the TOP_K (5) most relevant handbook passages using embeddings and cosine similarity.

**How:** The `search()` function converts the question to a vector using `embed_question()`, queries the Chroma collection via `open_collection()`, and returns passages sorted by relevance (best first). Each passage includes rule_id, title, text, source, and a score from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify correct ordering and score calculation using a fake embedder.

### FR3: Show only verified sources
**What:** Extract rule IDs that the reply mentions AND that the search actually found, preventing hallucinated citations like FIN-099.

**How:** The `found_rule_ids()` function scans the reply text for rule IDs matching the `RULE_ID` pattern, filters them to keep only IDs present in the search passages, maintains the order they first appear in the reply, and deduplicates them.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify filtering and integration with handler.py.

## Guardrails

### G1: No rule text overlap
**Protection:** Each rule's text stops exactly at the next heading, so FIN-001's text never includes FIN-003's content.

**How enforced:** The regex splitting in `split_into_rules()` uses heading positions to define boundaries.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" but not "FIN-003".

### G2: Never cite unfound rules
**Protection:** A rule ID that the search didn't return (like a made-up FIN-099) never appears in the citations list shown to users.

**How enforced:** `found_rule_ids()` filters the reply's mentioned IDs against the passages list from the search.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that FIN-099 mentioned in a reply is not shown as a citation when only FIN-001 was found.

### G3: Score accuracy
**Protection:** Similarity scores stay in the valid 0-1 range, even with floating-point errors.

**How enforced:** Explicit clamping with `max(0, min(1, score))` in the search function.

**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies all scores satisfy `0.0 <= s <= 1.0`.

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` completes with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
