### 1. Clarifying episodic vs semantic memory

* **Episodic memory** = a logbook of *events over time* (meetings, decisions, stories created).

  * **Primary key** = **when/who/where** something happened.
  * **Retrieval strategy** = filter by metadata (date, sprint, actors, project) → optionally semantic re-rank if too many results.
  * Example: *“What did we decide in the Payments meeting last Friday?”*

* **Semantic memory** = a knowledge base organized by *meaning* (glossaries, SOPs, templates, definitions).

  * **Primary key** = **concept/topic**.
  * **Retrieval strategy** = vector similarity (cosine, dot product) → optionally tag filters.
  * Example: *“What is our Definition of Done?”*

Both can use the same backend (like ChromaDB), but they differ in **what is stored** and **how queries are structured**.

---

### 2. Why the confusion happens

* Because **both layers may live in the same vector DB**.
* The distinction is not in the storage engine, but in the **schema and query flow**:

  * Episodic → metadata-first, then semantic ranking if needed.
  * Semantic → semantic ranking first, metadata optional.

---

### 3. Semantic memory ≠ semantic ranking

* **Semantic memory** = a type of memory layer (conceptual knowledge in cognitive science & AI analogies).
* **Semantic ranking** = the *method of retrieval* (embedding + distance calculation).
* Semantic ranking can be applied to *any* memory type (episodic, semantic, or even working memory if you need to pick most relevant context under token budget).

---

✅ **Key takeaway**:

* **Episodic** is *time/event anchored*.
* **Semantic** is *concept/meaning anchored*.
* **Semantic ranking** is just the similarity calculation method — it can operate inside *any* memory type.
