# PRD: Business Analyst Copilot with Memory & Structured Tooling

## 1. Vision & Goal

Build a lightweight **Business Analyst Copilot agent** using AutoGen framework that can take a messy requirement input and generate a **bounded backlog bundle** of artifacts (stories, AC, prioritization, Jira-ready drafts).

The app must leverage **memory layers** (working, semantic, durable) and a set of **deterministic tools** (not LLM tools) for predictable structured outputs.

---

## 2) Alignment — Separation of Task, Agent, and Tools

**Task (variable, self-contained):**

* Usually **plain text** that states the goal, inputs, constraints, and any success criteria; may include optional knobs (e.g., mode, bounds).
* JSON envelope is **optional** when upstream systems need programmatic fields; not required for human use. The task defines **what** to achieve, not **how**. ([OpenAI Platform][2])

**Agent (static role & policies):**

* Single `AssistantAgent` with a **static system prompt** (role, responsibilities, priorities, limits).
* **Autonomy:** the agent decides tool usage/order/retries and when to finalize. ([microsoft.github.io][1])

**Tools (deterministic, optional):**

* Small set of deterministic tools for schema validation, normalization, linting, scoring, packaging, and retrieval—**not** LLM-like parsing.
* We define **capabilities/contracts**, not execution order; the **agent chooses** when/if to use them. (Tool/function calling is model-selected at runtime.) ([OpenAI Platform][10])

---

## 3. Scope

### In-Scope

* Single `AssistantAgent` orchestrating deterministic tools and memory retrieval.
* Three memory layers:
  1. **Working memory (`ListMemory`)** – transient session notes.
  2. **Semantic memory (`ChromaDBVectorMemory`)** – vector DB for KB docs and prior artifacts.
* Deterministic tools for validation, normalization, scoring, linting, packaging.
* Clear I/O schema: **Input = messy requirement bundle**; **Output = backlog bundle JSON + human-readable summary**.
* Bounded outputs: `max_stories` and `max_ac_per_story`.

### Out-of-Scope

* Multi-agent orchestration (teams).
* Full Jira API integration (stub tool outputs JSON only).
* Rich UI; initial version is CLI or console stream.
* Mem0

---

## 4. Task Contract

> **Sample Task:** “From a raw requirement, autonomously produce a bounded backlog bundle (≤N stories, ≤M AC per story) including: user stories (INVEST-aligned), Gherkin AC, RICE prioritization, policy/dependency/risk checks, Jira-ready JSON drafts, and persistence of artifacts to semantic memory.”


### 4.1 Task Form

* **Default:** free-text requirement + optional knobs (e.g., `mode`, `max_stories`, `max_ac_per_story`, `stakeholder`, `known_fields`).
* **Optional:** JSON envelope for programmatic callers (`task_type`, `inputs`, `constraints`, `success_criteria`). **Not required** for human use. ([OpenAI Platform][2])

### 4.2 Success-Criteria Menu (toggle per task)

* Require **Gherkin lint** pass for AC. ([Cucumber][4])
* Require **INVEST** pass rate ≥ 5/6 per story. ([XP123][5])
* Require **RICE** present & computed. ([Intercom][6])
* Enforce strict schema via **Structured Outputs** / validator & short repair loop (≤2). ([Microsoft Learn][3])

### 4.3 Bounds & Modes

* `max_stories` (default 3), `max_ac_per_story` (default 4).
* `mode`:

  * **scoping** — tolerant gates; broader risks; concise descriptions.
  * **ticketing** — strict schema & lint; fuller descriptions; enforce labels/components if provided.

---

## 5. Inputs

### Required

* `raw_requirement: str` – messy requirement text.

### Optional (for control knobs)

* `mode: "scoping" | "ticketing"` (default `"scoping"`).

  * **scoping:** exploratory; lighter INVEST gate; include broader risks; description can be concise.
  * **ticketing:** stricter INVEST checks; fuller AC; ensure labels/components if provided; description is fuller Markdown.
* `max_stories: int` – default 3.
* `max_ac_per_story: int` – default 4.
* `stakeholder: str` – stakeholder ID/name.
* `known_fields: Dict` – labels, components, dates, etc.

---

## 6. Outputs

### JSON Bundle Schema

```json
{
  "summary": "string",
  "stories": [
    {
      "id": "S1",
      "title": "string",
      "as_a": "string",
      "i_want": "string",
      "so_that": "string",
      "labels": ["..."],
      "component": "string",
      "links": { "depends_on": ["S2"], "relates_to": [] }
    }
  ],
  "acceptance_criteria": [
    { "id": "AC1", "story_id": "S1", "gherkin": "string" }
  ],
  "checks": {
    "policy": [{ "rule":"string", "target":"S1", "status":"pass|fail", "message":"string" }],
    "dependencies": [{ "from":"S1", "to":"S2", "reason":"string" }],
    "risk": [{ "target":"S1", "level":"Low|Medium|High", "reasons":["..."] }],
    "invest": [
      { "story_id":"S1",
        "independent":true, "negotiable":true, "valuable":true,
        "estimable":true, "small":true, "testable":true,
        "notes":["..."] }
    ],
    "gherkin_lint": [
      { "ac_id":"AC1", "story_id":"S1", "pass":true, "issues":[] }
    ]
  },
  "prioritization": [
    { "story_id":"S1", "reach":int, "impact":int, "confidence":float, "effort":int, "rice":float }
  ],
  "jira_drafts": [
    {
      "story_id":"S1",
      "payload": {
        "fields": {
          "summary":"...",
          "description":"... (MVP uses Markdown; ADF conversion is external)",
          "labels":["..."],
          "components":[{"name":"..."}]
        }
      }
    }
  ],
  "similar_artifacts": [
    { "story_id":"S1", "refs":[{"id":"STORY-123","relevance":0.82}] }
  ],
  "persistence": { "saved": true, "memory_ids": ["prior_story:S1"] }
}
```

**Notes:**

* **Gherkin** AC (Given/When/Then), **INVEST** quality gate for stories, **RICE** = Reach × Impact × Confidence ÷ Effort. 

### Human-readable Output

* Executive summary paragraph.
* Story list (INVEST callouts).
* AC per story (Gherkin).
* Prioritization summary table.
* Jira payload preview.

---

## 7. Tools (deterministic)

| Tool                    | Why it exists (deterministic)                                         | Notes / evidence                                                                                                                                               |
| ----------------------- | --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `schema_guard`          | Enforce JSON Schema for the whole bundle; emit repair hints           | Use Structured Outputs or validate+repair loop with JSON Schema/Guardrails. ([platform.openai.com][1], [openai.com][2], [Microsoft Learn][3], [guardrails][4]) |
| `normalize_dates`       | Canonicalize to ISO-8601                                              | Simple parser; ensures Jira date fields are valid.                                                                                                             |
| `kb_retriever`          | Chroma query with **metadata filters** (type, stakeholder, component) | Deterministic retrieval surface, LLM consumes the results. ([Chroma Docs][5], [cookbook.chromadb.dev][6])                                                      |
| `gherkin_lint`          | Check Given/When/Then presence; basic linting                         | Deterministic lint; content remains LLM-authored. ([cucumber.io][7])                                                                                           |
| `rice_score`            | Compute RICE = (Reach×Impact×Confidence)/Effort                       | Pure math; configurable scales. ([intercom.com][8], [ProductPlan][9], [productschool.com][10])                                                                 |
| `policy_check`          | Rule DSL (YAML) → pass/fail with messages                             | Deterministic business rules (PII, compliance, naming).                                                                                                        |
| `dependency_heuristics` | Lightweight heuristics (shared components/tags)                       | Deterministic signals; LLM explains/adjusts.                                                                                                                   |
| `jira_payload_builder`  | Stable JSON draft builder                                             | No ADF; just a clean payload preview.                                                                                                                          |
| `persist_artifact`      | Save to Chroma (artifacts, embeddings); write durable prefs to Mem0   | Use Chroma for artifacts; Mem0 for stakeholder/org style. ([Chroma Docs][11], [docs.mem0.ai][12])                                                              |


---

## 8. Agent Policies & Capabilities

**Autonomy**

* The agent decides sequencing, tool usage, retries, and termination based on the **Task Contract**; no prescribed “happy path.” ([microsoft.github.io][1])

**Decision Heuristics (non-binding)**

* Prefer to draft the **backlog bundle** first; call validators (schema, lint, RICE) when required by the task or when confidence is low.
* Use `kb_retriever` when prior work or glossary grounding is likely to improve quality; keep retrieval bounded to maintain context. ([Chroma Docs][7])

**Guardrails**

* When strict structure is required, enable **Structured Outputs** / schema validation with a short repair loop (≤2). Otherwise, the agent may finalize without validation if the task does not require it. ([Microsoft Learn][3])

**Stop Rules**

* Must stop when: (a) success criteria satisfied; (b) bounds exceeded; or (c) schema repair loop exhausted.

---

## 9. Memory Usage

* **ListMemory**: session-only context (meeting notes, short-lived prefs).
* **ChromaDBVectorMemory**: KB docs, past stories, artifacts. Use metadata (`type`, `date`, `stakeholder`).

---

## 10. Traceability Enablement

* **Requirement hash**: `sha256(raw_requirement)` → `provenance.requirement_hash`.
* **Tool versions**: every tool returns `version`; aggregate under `provenance.tools`.
* **Memory lineage**: store `vector_store`, `embedding_model`, `top_k`, `min_similarity`, plus per-query `{doc_id, score, meta}`. (Aligns with common RAG practices and Chroma usage.) ([Chroma Docs][2])
* **Per-artifact linkage**: `story_id` referenced by AC, checks, prioritization, and Jira draft.

---

## 10. Config Defaults (per your request)

```yaml
retrieval:
  top_k: 5
  min_similarity: 0.75        # cosine similarity threshold for Chroma results
  collection: "backlog_artifacts"
  embedding_model: "text-embedding-3-large"

ids:
  story_prefix: "S"
  ac_prefix: "AC"
  # Deterministic IDs: "S{1..N}" and "AC{1..M}" per story;
  # optional stable hash suffix from hash(requirement + title) for re-runs.

bounds:
  max_stories: 3
  max_ac_per_story: 4

modes:
  default: "scoping"          # "ticketing" tightens gates as described above
```

---
