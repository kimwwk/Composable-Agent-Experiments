# 📝 Technical Architecture Document (TAD) –oC Memory System

## 1. Overview

This PoC implements a **multi-layer memory system** for conversational AI agents, balancing short-term context, structured episodic memory, and long-term semantic retrieval. The architecture integrates **AutoGen**, **mem0**, and **Pinecone**.

---

## 2. Memory Layers

### 2.1 Session Memory

* **Implementation:** `AutoGen ListMemory`
* **Scope:**

  * Holds transient conversational state within a single interaction cycle.
  * Discarded at end of session.
* **Use Case:**

  * Multi-turn reasoning inside one conversation.
  * Avoids repeated grounding.

### 2.2 Episode Memory

* **Implementation:** `mem0`
* **Scope:**

  * Stores structured, fact-like entries (preferences, attributes, decisions).
  * Persistent across sessions.
* **Use Case:**

  * User preferences (e.g., “prefers metric units”).
  * Identity/role alignment (e.g., “sprinter, PB 11.00s”).
  * Episodic facts (e.g., “injury status: Achilles tendonitis”).
* **Retrieval:**

  * Hybrid: semantic similarity + metadata filter.
  * Exact lookup for system logic (`category=location`).

### 2.3 Semantic Memory

* **Implementation:** Pinecone vector DB
* **Scope:**

  * Stores long-form knowledge (docs, notes, KB).
  * Optimized for semantic search.
* **Use Case:**

  * Training plans, scientific references, detailed documents.
  * Retrieval-Augmented Generation (RAG).

---

## 3. Integration Flow

1. **User query → AutoGen agent**
2. **Check session memory** (ListMemory) for immediate context.
3. **Check episode memory** (mem0) for user attributes/preferences.
4. **If knowledge required → semantic retrieval** (Pinecone RAG).
5. **Agent composes response** with merged results.

---

## 4. Design Decisions

* **ListMemory** chosen for transient state → simple, lightweight.
* **mem0** chosen for episodic memory → supports structured fact retrieval and user personalization.
* **Pinecone** chosen for semantic memory → scalable, production-ready vector search.

---

## 5. Risks / Considerations

* **Schema drift in mem0** → mitigate with consistent categories + tagging strategy.
* **Memory growth** → plan for pruning/archiving in Pinecone.
* **Latency trade-off** → Pinecone queries slower than mem0 lookups; consider caching.

---

## 6. Next Steps

* Define schema for mem0 categories (`location`, `pb_100m`, `injury_status`, `training_pref`).
* Establish chunking strategy for Pinecone ingestion.
* Add evaluation harness to benchmark retrieval accuracy across layers.

---

⚡ **Concise takeaway:**
This architecture separates **short-term session state (ListMemory)**, **persistent episodic identity (mem0)**, and **long-term semantic knowledge (Pinecone RAG)**. It ensures context retention, personalization, and scalable knowledge retrieval in a layered design.
