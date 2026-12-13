# Code Generation Plan - Module 2

## Implementation Steps

### Part 1: Implement `split_into_rules()` in `build_index.py`

- [x] **Step 1.1:** Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
  - Store match objects in a list to access their positions (`.start()` and `.end()`)
  - Each match has group(1) = rule_id, group(2) = title

- [x] **Step 1.2:** Extract text boundaries for each rule
  - For each rule, text starts after the heading ends (match.end())
  - Text ends at the start of the next heading, or end of text if it's the last rule
  - Use string slicing: `text[start:end]`

- [x] **Step 1.3:** Build rule dictionaries
  - Extract rule_id from match.group(1)
  - Extract title from match.group(2)
  - Strip whitespace from the sliced text: `text[start:end].strip()`
  - Create full_content: `f"{rule_id} {title}\n\n{text}"`
  - Append dict to results list with keys: rule_id, title, text, full_content

- [x] **Step 1.4:** Return the list of rule dicts
  - Verify the list maintains handbook order (order of matches)

### Part 2: Implement `search()` in `handbook_search.py`

- [x] **Step 2.1:** Convert question to embedding vector
  - Call `embed_question(question)` - returns List[float]
  - Store the result in a variable (e.g., `embedding`)

- [x] **Step 2.2:** Get Chroma collection
  - Call `open_collection()` - returns Chroma collection object
  - Store in a variable (e.g., `collection`)

- [x] **Step 2.3:** Query Chroma for similar passages
  - Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
  - Chroma returns a dict with keys: 'ids', 'distances', 'metadatas', 'documents'
  - Each value is a list of lists: outer list has 1 item (our single query), inner list has up to TOP_K results

- [x] **Step 2.4:** Extract results from Chroma response
  - Get the first (and only) query's results: `ids[0]`, `distances[0]`, `metadatas[0]`
  - Iterate through results using `zip(ids[0], distances[0], metadatas[0])`

- [x] **Step 2.5:** Build passage dicts with scores
  - For each result, calculate score: `max(0.0, min(1.0, 1.0 - distance))`
  - Extract from metadata: rule_id, title, text, source
  - Create dict with keys: rule_id, title, text, source, score
  - Append to results list

- [x] **Step 2.6:** Return passages list
  - Chroma already sorts by relevance (best first), so no additional sorting needed
  - Return the list of passage dicts

### Part 3: Implement `found_rule_ids()` in `handbook_search.py`

- [x] **Step 3.1:** Build set of rule IDs from passages
  - Extract rule_id from each passage dict: `{p["rule_id"] for p in passages}`
  - Store in a variable (e.g., `found_ids`)

- [x] **Step 3.2:** Find all rule IDs mentioned in reply
  - Use `RULE_ID.findall(reply)` - returns list of ID strings found in text
  - Store in a variable (e.g., `mentioned_ids`)

- [x] **Step 3.3:** Filter to keep only IDs that search found
  - Iterate through mentioned_ids
  - Keep only IDs that exist in found_ids set
  - Maintain order of first appearance

- [x] **Step 3.4:** Deduplicate while preserving order
  - Use dict.fromkeys() trick: `list(dict.fromkeys(filtered_ids))`
  - Or manually track seen IDs with a set

- [x] **Step 3.5:** Return the filtered, ordered list
  - Return list of verified rule ID strings

### Part 4: Verification

- [x] **Step 4.1:** Run unit tests
  - Execute `uv run pytest tests/test_module2.py`
  - Verify all tests pass (live test skipped)
  - Quote the summary line from pytest output

- [x] **Step 4.2:** Build the index
  - Execute `uv run build_index.py`
  - Verify it completes with "Rules indexed: 12"
  - Check that chroma_data/ directory is created

- [x] **Step 4.3:** Test meal limit question
  - Execute `uv run ask.py "What is my meal limit?" --as E012`
  - Verify response includes FIN-001 in citations
  - Verify citations list only contains rules that reply mentions

- [x] **Step 4.4:** Test made-up rule
  - Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Verify FIN-099 does NOT appear in citations (even if reply mentions it)

- [x] **Step 4.5:** Run full system check
  - Execute `uv run check.py`
  - Verify all checks pass

## Implementation Notes

**Why this order?**
The three functions form a pipeline: split → embed & store → search → filter. Implementing in this order allows testing each piece before building the next.

**Key concepts explained:**

1. **Regex matching with positions:** `finditer()` gives us match objects with `.start()` and `.end()`, so we can find where each heading is in the text and slice the content between headings.

2. **Cosine distance vs similarity:** Chroma returns distance (0 = identical, 2 = opposite). We convert to similarity score (1 = identical, 0 = unrelated) by subtracting from 1, then clamp to [0,1] range.

3. **Filtering citations:** We only show rule IDs that appear in BOTH the reply text AND the search results. This prevents showing hallucinated rules like FIN-099.

4. **Order preservation:** When extracting IDs from the reply, we keep the order they first appear (using dict.fromkeys() or tracking with a seen set), so the most prominent citations come first.
