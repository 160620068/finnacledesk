# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules()` function (currently raises NotImplementedError).

**Why:** This function parses the cleaned handbook text into individual rule passages that will be embedded and stored in Chroma.

**How:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, slice the text from after its heading to the start of the next heading (or end of file)
- Strip whitespace from the extracted text
- Build the dict with keys: `rule_id`, `title`, `text`, `full_content` (formatted as `f"{rule_id} {title}\n\n{text}"`)
- Return the list of rule dicts in handbook order

**Lines affected:** Lines 54-66 (the function body)

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search()` function (currently raises NotImplementedError).

**Why:** This function performs the semantic search to find relevant handbook passages for a question.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
- Extract the results: ids, distances, and metadatas from the query response
- For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Build a list of passage dicts with keys: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
- Return the list (already sorted by Chroma, best first)

**Lines affected:** Lines 50-59 (the function body)

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids()` function (currently raises NotImplementedError).

**Why:** This function ensures only rule IDs that the search actually found appear as citations, preventing hallucinations.

**How:**
- Create a set of rule_ids from the passages list for fast lookup
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- Filter to keep only IDs that exist in the passages set
- Deduplicate while preserving first-occurrence order (using a seen set or dict.fromkeys())
- Return the filtered, ordered list

**Lines affected:** Lines 62-68 (the function body)

## Tests to Write

### Unit tests (already provided in `tests/test_module2.py`)
All required tests are already written and locked:
- `test_the_handbook_splits_into_its_12_rules()` - verifies 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - verifies structure and boundaries
- `test_the_closest_rule_comes_first()` - verifies search ordering
- `test_passages_are_best_first_with_all_their_fields()` - verifies scores and fields
- `test_only_rule_ids_the_search_found_are_kept()` - verifies filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source()` - verifies end-to-end integration
- `test_live_the_meal_question_finds_fin_001()` - live test (skipped without RUN_LIVE=1)

**No new test files needed** - the provided tests are comprehensive.

## Integration Points

### How the functions work together:
1. **Build time:** `build_index.py` calls `split_into_rules()` → embeds each rule → stores in Chroma
2. **Query time:** `handler.py` calls `search()` from `handbook_search.py` → passes results to Gemini → calls `found_rule_ids()` to filter citations

### Data flow:
```
Handbook text
    ↓ split_into_rules()
12 rule dicts with full_content
    ↓ embed_passages() [given]
Embeddings in Chroma
    ↓ search(question)
Top 5 passages with scores
    ↓ handler.py sends to Gemini
Reply text
    ↓ found_rule_ids(reply, passages)
Verified citation IDs
```

## What Will NOT Be Done

1. **No changes to given functions:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`
2. **No changes to given functions:** `open_collection()`, `embed_question()` in `handbook_search.py`
3. **No changes to `handler.py`:** It already uses `search()` and `found_rule_ids()` correctly
4. **No changes to `tests/test_module2.py`:** Tests are locked
5. **No changes to `main.py`, `ui/`, or other modules:** Out of scope
6. **No changes to dependencies:** `chromadb==1.5.9` stays pinned as specified
7. **No optimization or refactoring:** Only implement the three required functions

## Order of Implementation

1. **First:** `split_into_rules()` in `build_index.py` - foundational, needed to create the index
2. **Second:** `search()` in `handbook_search.py` - retrieval mechanism
3. **Third:** `found_rule_ids()` in `handbook_search.py` - citation filtering

This order allows incremental testing: split → index → search → filter.
