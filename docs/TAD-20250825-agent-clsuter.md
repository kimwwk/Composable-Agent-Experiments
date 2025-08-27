## Local plus remote agents from different providers (Dynamic routing & load balancing)

* **Strategy:** Use a **two-mode approach** for “Local + remote agents from different providers.”

  * **Proxy mode (LiteLLM):** When you need routing/load-balancing, fallback, rate/budget governance, and centralized keys—AutoGen points its OpenAI-compatible client at the LiteLLM proxy. LiteLLM handles the fan-out.
  * **Direct mode (native AutoGen clients):** When routing isn’t needed (or when you want maximum feature parity/minimal moving parts), bind agents directly to provider-specific clients (OpenAI, Azure, local Ollama/OpenAI-compatible endpoint).

* **Why this fits the framework:** It satisfies your “local + remote” requirement without building custom routers: you either **delegate routing to LiteLLM** or **go straight to providers** via AutoGen’s native clients.

* **Implementation notes:**

  * Agents receive a `model_client`; in proxy mode set `base_url` to LiteLLM; in direct mode instantiate provider clients.
  * Keep **one caching layer** (either LiteLLM or AutoGen) to avoid odd cache hits; enable basic logging/metrics early.

* **Guardrails / caveats:**

  * Validate tool-calling/JSON/streaming through LiteLLM for parity; if anything is finicky, use direct mode for that flow.
  * Configure LiteLLM health checks/fallbacks and budgets; ensure correct OpenAI-compatible path (`/v1`) if applicable.

