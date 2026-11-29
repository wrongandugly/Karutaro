# Increasing the LLM Reading Capacity ("Eyes") of an Autonomous Web-Reading Robot — Ranked Research

**Date researched: 2026-11-29 (all readings Nov 2026 unless stated).** Workload assumed throughout: ~6,000 tokens in / ~300 tokens out per "read" (range 4–8K in, small JSON out), verbatim-quote extraction from Japanese official pages, strict JSON. One bulk wave = 40 reads = **240K input tokens + ~12K output tokens**.

> Confidence note: Where a provider's own page could be opened directly it is flagged **verified live (official)**. Several providers (Groq rate limits, Gemini pricing/rate limits, Mistral) render their tables in JS/console, so Nov-2026 values below come from multiple independent trackers that each state they read the official page that month and agree with each other — flagged **index (official-derived)**. Treat those as accurate-but-recheck-in-console before committing code.

## Summary

1. **The single biggest zero-cost gain is already inside the existing Groq account: per-model buckets are real.** Rotating the 3 free chat models triples Groq from 200K to **600K tokens/day (~95 reads/day instead of ~31)** at zero cost and zero new signup.
2. **The second biggest is Cloudflare Workers AI used correctly** — not with gpt-oss-120b (only ~47 reads/day of free neurons) but with **Qwen3-30B-A3B-fp8 or GLM-4.7-Flash (~230–270 reads/day)** because output/input neuron rates differ by ~7× between models.
3. **Gemini free has shrunk sharply for Flash proper** (secondary Nov-2026 tables: 3.8/3.6 Flash free ≈ 20 RPD) while **Flash-Lite free ≈ 500 RPD** — switching the Gemini leg to a Flash-Lite model is likely a larger gain than any new provider.
4. **Dead/ended since older guides were written — do not build on them:** Mistral Experiment free API (ended early Nov 2026), Hugging Face free Inference credits (ended 7 Oct 2026), GitHub Models (retired 30 Jul 2026), Cerebras permanent free tier (now a $5/30-day card-gated trial), Together AI free trial (none; $5 minimum purchase), NVIDIA "1,000 credits" (abolished Sep 2025, replaced by rate-limited prototyping).
5. **Batch does NOT unlock free capacity on either incumbent:** Groq Batch and Gemini Batch are both **paid-tier only**, both 50% off, and both genuinely leave synchronous rate limits untouched. They are a money-saver (≈2–5 US cents per wave), not a free-quota multiplier.
6. **Paid, the whole problem is nearly free anyway:** one full 12-place wave costs **$0.011–$0.043 on Groq (20b/120b), $0.014–$0.029 on Gemini Flash-Lite batch/standard, ~$0.016 on Cloudflare Qwen3-30B paid rates**. A few dollars/month buys effectively unlimited eyes; the real decision is friction and durability, not price.

---

## Findings

### 1. Per-model buckets — Groq free tier rotation

**Answer: YES, per-model.** Groq's rate-limits documentation publishes a separate row per model, and limits are applied per-organization *per model* — multiple independent Nov-2026 readings of that official table agree exactly. Rotating models on the **same** account/org therefore multiplies capacity; this is legitimate use of published per-model allowances (contrast §6: multiplying *accounts* is expressly prohibited).

Free Plan chat models, Nov 2026 (each: **30 RPM, 1,000 RPD, 8,000 TPM, 200,000 TPD**):

| Model | Status | Notes for this workload |
|---|---|---|
| `openai/gpt-oss-120b` | Production | Baseline. ~500 tok/s. Strong reasoning; Japanese adequate (MMLU-ProX ja ≈66.7 in NVIDIA NeMo-Skills table) but weakest of the three for Japanese |
| `openai/gpt-oss-20b` | Production | ~1,000 tok/s. Same bucket size as 120b — use for easy/structured reads, save 120b for hard pages. Japanese weaker than 120b; validate quote fidelity |
| `qwen/qwen3.8-27b` | **Preview** (may be discontinued at short notice) | **Best Japanese of the three** (Qwen family: 119 languages, top-tier Japanese in Japanese LLM roundups) **and the only Groq vision model** (see §5). Supports strict JSON-schema mode + tool use |

- **Total rotating capacity: 90 RPM aggregate, 3,000 RPD, 24,000 TPM aggregate, 600,000 TPD.** At 6.3K tokens/read the binding cap is TPD → **~95 reads/day vs ~31 today (≈3×)**. TPM (8K/model) means ~1 read/minute/model sustained — pace waves over ~35+ min or interleave models.
- **Gone:** `llama-3.3-70b-versatile` and `llama-3.1-8b-instant` were shut down for Free/Developer plans **2026-08-16** (enterprise-only now); older Llama/Qwen3-32B/Kimi rotations no longer exist. The only other free rows are non-chat (Whisper, Orpheus TTS, prompt-guard, gpt-oss-safeguard-20b at 3 RPM/2K TPM — a moderation classifier, not usable for extraction).
- Cached tokens don't count toward limits; whichever of RPM/RPD/TPM/TPD is hit first binds; exact per-org values are on the console Limits page (docs call the table a summary).
- Sources: Groq rate-limits docs as read 2026-11-25 — https://blog.laozhang.ai/en/posts/groq-api-free-tier (index, official-derived); corroborated 2026-11-21 — https://www.devgems.io/blog/groq-free-tier-limits-2026 and 2026-10-18 — https://www.developersdigest.tech/models/free-api/groq (index). Japanese comparison: https://dev.classmethod.jp/en/articles/local-llm-guide-2026/ ; https://nvidia-nemo.github.io/Skills/evaluation/multilingual/ (index).

### 2. Other free lenses

| Provider | Exact free offer (Nov 2026) | Card? | OpenAI-compat? | Japanese / models | Durability verdict |
|---|---|---|---|---|---|
| **Cloudflare Workers AI** | **10,000 Neurons/day**, resets 00:00 UTC, on Workers Free; overage only on Workers Paid ($5/mo min) at $0.011/1K neurons | No | Yes (REST + OpenAI-compatible endpoints) | See neuron math below — Qwen3-30B-A3B, GLM-4.7-Flash, Gemma 4, Llama 3.3 70B, gpt-oss 20b/120b all hosted | **Standing offer, high durability** |
| **Google Gemini (AI Studio)** | Free input+output on Flash, Flash-Lite, Gemma 4 etc.; limits now **per-project, shown only in AI Studio** (no public table). Nov-2026 compilations: Flash (3.8/3.6) ≈5 RPM/250K TPM/**20 RPD**; Flash-Lite (3.5/3.1) ≈10 RPM/250K TPM/**500 RPD** | No | Native API + OpenAI-compat layer | Best-in-class Japanese + vision; Japan is an eligible region | Standing, but **Google has cut free quotas repeatedly (Dec 2025 cuts onward) — medium durability, numbers volatile** |
| **OpenRouter `:free`** | 20 RPM; **50 RPD**, rising to **1,000 RPD after $10 lifetime credit purchases** (already known — confirmed) | No (card only for the optional $10) | Yes, drop-in (plug already in code) | Rotating roster incl. gpt-oss-120b:free, DeepSeek V4 Flash:free, GLM-5.2:free, Gemma 4 (vision) — roster changes weekly, upstream providers may be slow/congested | Standing; per-model availability low durability |
| **NVIDIA NIM / build.nvidia.com** | **Credits abolished (Sep 2025)**; now rate-limited free prototyping, **~40 RPM reported** (NVIDIA does not publish the number; shown in dashboard), no token billing, no expiry stated | No (phone verification may be required) | Yes — `https://integrate.api.nvidia.com/v1` | 80–100+ models incl. DeepSeek, Qwen, GLM, Nemotron (strong Japanese token training) | **Trap-adjacent: Trial Terms = internal testing/evaluation only, NOT production** (see §6). Medium-low durability for this robot's real workload |
| **Z.AI (Zhipu)** | **GLM-4.7-Flash, GLM-4.5-Flash, GLM-4.6V-Flash (vision) priced $0/$0 permanently** on official pricing page (checked 2026-11-28); no fixed RPM/RPD published — **dynamic concurrency cap (~1 concurrent)** | No (intl `api.z.ai`); China platform (open.bigmodel.cn) requires phone/real-name — use intl | Yes — `https://api.z.ai/api/paas/v4` | GLM is Chinese/English bilingual; Japanese is third-language — test quote fidelity before trusting | Standing $0 models, but concurrency throttle makes it a slow drip, not wave capacity |
| **OVHcloud AI Endpoints** | **Anonymous, keyless: 2 RPM per IP per model**, no published daily/token cap; incl. gpt-oss-120b/20b, Qwen3.8-27B, Qwen3.5-397B, Llama 3.3 70B, Qwen2.5-VL-72B (vision) | No — no account at all | Yes — `https://oai.endpoints.kepler.ai.cloud.ovh.net/v1` | EU-hosted; per-model rotation gives ~10+ combined RPM from one IP; GitHub Actions egress IP is shared/variable — per-IP cap may be shared with other tenants | Sandbox/test framing; **medium-low durability**, but zero-friction overflow valve |
| **SambaNova Cloud** | Free while no payment method linked: **20 RPM, 20 RPD, 200K TPD per model** — gpt-oss-120b, gemma-4-31B-it | No | Yes — `https://api.sambanova.ai/v1` | 20 RPD/model ≈ 3 reads/day/model at this prompt size (TPD binds less than RPD: 20 requests is the cap) — smoke-test scale only | Standing but tiny; all models labelled Preview/eval |
| **Cohere** | Trial/evaluation key: **1,000 API calls/month total**, Chat **20 RPM per model** (Command A, R+, R, R7B, Command A Vision…) | No | No — native REST (new adapter needed); OpenAI-compat not offered | Command models are multilingual incl. Japanese; R7B is cheap paid ($0.0375/$0.15) | **Trap: trial keys are barred from production/commercial use**; production key needs billing + possible safety review (≤72 business hours) |
| **Alibaba Cloud Model Studio (Qwen)** | **1M tokens per model, 90 days**, per-model independent (many Qwen models = several M tokens total) | Account + activation; payment method for overage | Yes (compatible-mode endpoint, workspace-specific URL) | Excellent Japanese (Qwen); **region trap: free quota only Singapore (international docs) / Beijing (Chinese docs) — Tokyo region has NO free quota**; calling Singapore/Beijing from Japan is technically fine | **One-time 90-day grant, not recurring** |
| **Mistral La Plateforme** | **FREE API ENDED early Nov 2026.** Free mode now covers only Vibe/Studio in browser; "Creating API keys and using the API require billing activation and pay-as-you-go" (Mistral docs, checked 2026-11-18/20/28 by three trackers). Old Experiment numbers (1 req/s, ~1B tok/mo) are **dead** | Now yes (billing activation + prepaid credits) | Yes (paid) | Mistral Small 4 paid $0.15/$0.60 if wanted | **Ended — remove from plans based on older guides** |
| **Cerebras** | **No durable free tier.** One-time **$5 credit, expires 30 days after grant, verified payment method required to activate**; trial limits per model (gpt-oss-120b, qwen-3.8-27b): 5 RPM, 30K uncached TPM, 90K total TPM, 1M TPH, 1M TPD | **Yes** | Yes — `https://api.cerebras.ai/v1` | Very fast; paid gpt-oss-120b $0.35/$0.75 (2.3× Groq's price) | **Trial only — explicitly "no no-cost tier that renews" in its own FAQ** |
| **Hugging Face Inference Providers** | **Free monthly credit ENDED 2026-10-07** (was $0.10/mo). Free users now: **None** — buy credits or PRO ($9/mo, incl. $2/mo credits) | Yes for credits | Yes (router) | Was negligible anyway ($0.10 ≈ a handful of calls) | **Ended for free accounts** |
| **Together AI** | **No free trial** per its billing docs: minimum **$5 credit purchase**, positive balance required | Yes | Yes | — | Not free |
| **Fireworks AI** | **$1 one-time signup credit**, no card to start; then prepaid per-token | No for the $1 | Yes | gpt-oss-120b paid $0.15/$0.60 (same as Groq) | One-time only |
| **DeepInfra** | **No free tier** — card/prepayment before first call (small quotas only via HF/startup programmes) | Yes | Yes | Cheap paid for some models, but no advantage over Groq here | Not free |
| **GitHub Models** | **RETIRED 2026-07-30** — playground, catalog, inference API and BYOK all gone (official GitHub Docs, verified live) | — | — | Successor (Azure Foundry) is paid | **Dead** |
| **SiliconFlow / Novita etc.** | SiliconFlow intl: $1 one-time credit; China platform has $0-marked small models but requires **real-name authentication + Chinese phone** — not viable from Japan. Novita: no $0 LLM of use (one mini model, unstated limits) | Mixed | Yes | Skip | One-time / not viable |

**Cloudflare neuron math (official pricing page, verified live 2026-11-29, page updated 2026-11-18 — https://developers.cloudflare.com/workers-ai/platform/pricing/):** free allocation = 10,000 neurons/day. Per read (6,000 in / 300 out):

| Model on Cloudflare | Neurons per M in/out | Neurons/read | **Free reads/day** |
|---|---|---|---|
| Qwen3-30B-A3B-fp8 `@cf/qwen/qwen3-30b-a3b-fp8` | 4,625 / 30,475 | ~37 | **~270** |
| GLM-4.7-Flash `@cf/zai-org/glm-4.7-flash` | 5,500 / 36,400 | ~44 | **~228** |
| Llama 3.1 8B fp8-fast | 4,119 / 34,868 | ~35 | ~285 (but 8B — Japanese/JSON quality risk) |
| Gemma 4 26B A4B | 9,091 / 27,273 | ~63 | ~159 |
| gpt-oss-20b | 18,182 / 27,273 | ~117 | ~85 |
| **gpt-oss-120b** | 31,818 / 68,182 | ~211 | **~47** |
| Llama 3.3 70B fp8-fast | 26,668 / 204,805 | ~221 | ~45 |
| Qwen3.8-27B | 40,909 / 290,909 | ~333 | ~30 (output neurons are punitive — avoid for this) |

Caveat: reasoning models that emit long hidden/thinking output will burn output neurons; set max_tokens low and prefer non-thinking/instruct settings. Text-generation rate limit reported ~300 RPM — not binding here. Integration is **not** a pure base-URL swap from GitHub Actions: you need a Cloudflare account ID + API token and either the REST `/accounts/{id}/ai/run/{model}` or Cloudflare's OpenAI-compatible endpoint — a small adapter (~30 min).

### 3. Batch / Async

| | Groq Batch | Gemini Batch |
|---|---|---|
| Discount | **50%** off synchronous prices (does not stack with prompt-caching discount) | **50%** off standard input/output |
| Rate-limit interaction | **"No impact to your standard rate limits"** — separate pool (official docs, verified live) | Separate enqueued-token quotas (100 concurrent batch requests; per-model enqueued caps), distinct from interactive limits |
| Turnaround | Window you set: **24h–7d**; incomplete jobs expire at window end | **Target 24h** ("majority much quicker"); jobs pending/running >48h expire |
| Limits | JSONL ≤50,000 lines / ≤200MB per file; unlimited number of jobs | Inline ≤20MB or file ≤2GB |
| **Free tier?** | **No — Developer (paid) plan required** (payment method on file; no upfront fee, pay-as-you-go) | **No — "Not available" on free tier; billing account required** |
| Models | gpt-oss-120b, gpt-oss-20b (+ legacy Llama rows in docs) | Most generateContent models incl. Flash/Flash-Lite |

Sources: Groq Batch official — https://console.groq.com/docs/batch (verified live 2026-11-29); Gemini Batch — official-derived compilations checked 2026-10-15/11-17 (index): https://inferencehub.org/blog/gemini-api-pricing-2026 , https://tools.its-tahir.com/batch-api-calculator .

**Verdict for waves:** Batch can offload bulk waves so synchronous quota stays untouched — **but only once a payment method is on file**, at which point synchronous paid limits are already so high (Groq Developer 250K TPM) that batch's value is the 50% saving on an already ~4-cent wave (≈2 cents saved) in exchange for 24h+ latency and JSONL plumbing. Worth it only if waves become daily/high-volume. Gemini also offers **Flex inference (50% off, synchronous-ish, 1–15 min latency, preview/best-effort)** — arguably a better fit for latency-tolerant waves than Batch if going paid Google. Other batch discounts: OpenAI/Anthropic also 50% (not relevant price-wise here); DeepSeek's off-peak half-price window is a time-based equivalent (see §4).

**GitHub Actions constraint (flag):** a 24h–7d batch window does not fit a single Actions job — waves must be split into submit-job and poll/retrieve-job workflows (e.g. scheduled workflow_dispatch/cron), which is real integration work.

### 4. Cheap paid (comparison)

Confirmed prices (per 1M tokens, in/out), Nov 2026:

| Option | Price | Paid rate limits | Wave cost (240K in / 12K out) |
|---|---|---|---|
| **Groq Developer — gpt-oss-20b** | **$0.075 / $0.30** | 1,000 RPM, 250K TPM | **$0.022** sync; **$0.011** batch |
| **Groq Developer — gpt-oss-120b** | **$0.15 / $0.60** ✔ (as briefed) | **1,000 RPM, 250K TPM, 500K RPD** ✔ | **$0.043** sync; **$0.022** batch |
| Groq Developer — qwen3.8-27b (preview, vision) | $0.80 / $4.00 | 1,000 RPM, 250K TPM | $0.240 — avoid for text; vision only |
| **Gemini 2.5 Flash-Lite** | **$0.10 / $0.40** | Tier 1 (billing linked): Flash-Lite class ≈4,000 RPM / 4M TPM / 150K RPD (Nov-2026 compilation; per-project in AI Studio) | **$0.029** sync; **$0.014** batch/Flex |
| Gemini 3.1 Flash-Lite | $0.25 / $1.50 | Tier 1 as above | $0.078; batch $0.039 |
| Gemini 2.5 Flash | $0.30 / $2.50 | Tier 1: ≈1,000 RPM / 2–4M TPM / 10K RPD | $0.102; batch $0.051 |
| Gemini 3.8 Flash | $0.75 / $3.75 **promo thru 2026-12-31, then $1.50/$7.50** | Tier 1 as Flash | $0.225; batch $0.113 |
| **DeepSeek direct — V4.1-Flash** | Peak **$0.30/$1.20**; **off-peak half: $0.15/$0.60** (cache-hit input $0.003–0.006) | Concurrency-based (V4 Flash listed 2,500 concurrent in Sep-2026 material); no RPM table published | Peak $0.086; **off-peak $0.043** |
| Cerebras — gpt-oss-120b | $0.35 / $0.75 | Developer 1,000 RPM, 1M uncached TPM | $0.093 |
| Cloudflare paid — Qwen3-30B-A3B | $0.051 / $0.335 (neuron-converted) | Workers Paid $5/mo minimum + overage | $0.016 (+ free 10K neurons/day first) |
| OpenRouter passthrough | Provider list price, **no token markup; 5.5% fee on credit purchases (min $0.80)** ✔ | Provider-dependent | Same as underlying + ~5.5% amortised |

- **Groq Developer confirmation:** $0.15/$0.60 and 250K TPM for gpt-oss-120b ✔ (Groq models/rate-limits docs as read 2026-11-21/25, index, official-derived). Upgrading requires a payment method (card / US bank / SEPA) but **no upfront charge** — pay-as-you-go. It also unlocks Batch + Flex.
- **Gemini paid tiers:** Tier 1 = billing account linked to project; Tier 2 = $100 paid + 3 days (older docs say $250/30d — Google changed qualification during 2026; check AI Studio); Tier 3 = $1,000 + 30 days. Paid data is **not** used for training (free-tier data may be).
- **DeepSeek from Japan:** No free tier found. Japan is **not excluded** — DeepSeek's peak windows are explicitly documented in JST terms by Japan-focused coverage: **peak = weekdays 10:00–13:00 and 15:00–19:00 JST** (01:00–04:00, 06:00–10:00 UTC Mon–Fri), off-peak (half price) all other hours incl. weekends. For a Japan-based robot, daytime weekday reads are peak-priced; scheduled night/weekend waves halve cost. **Could not verify:** payment-method acceptance for Japan-issued cards / any Japan-specific signup friction on platform.deepseek.com (see Could not verify). Also note data-residency/China-hosting considerations for Japanese official-page content (public data, low sensitivity here).
- Sources: Groq — https://www.devgems.io/blog/groq-developer-plan-2026 (2026-11-21, index); Gemini — https://inferencehub.org/blog/gemini-api-pricing-2026 (checked 2026-11-17, index), https://www.scriptbyai.com/gemini-api-rate-limits/ (updated 2026-11-18, index); DeepSeek — https://aicraftjournal.com/articles/deepseek-v4-1-flash-peak-0-30-out-1-20-mit-v4-pro-sep-14 and https://smartscope.blog/en/blog/deepseek-v4-1-flash-1017-release-benchmarks-price-2026/ (index, citing DeepSeek official pricing page); OpenRouter — https://www.devgems.io/blog/is-openrouter-free-2026 (Nov 2026, index).

### 5. Vision (Japanese price-table images)

| Option | Vision offer | Limits / cost | Fit |
|---|---|---|---|
| **Gemini free (Flash / Flash-Lite)** | Native image input on the same free tier; image-generation models are paid-only, but image *reading* is free-tier | Same per-project RPM/TPM/RPD as text (Flash-Lite free ≈500 RPD is the useful bucket); images consume input tokens. **No separate published "vision limit" table exists in Nov 2026** — anyone quoting one is using stale data | **Best free vision today** — keep as primary; route image reads to Flash-Lite bucket to preserve Flash bucket |
| **Groq `qwen/qwen3.8-27b` (free)** | **Only Groq vision model**; up to **3 images/request**, 20MB max with image URL, **each image = 2,048 input tokens**; strict JSON-schema + tool use supported | Same free bucket: 30 RPM/1K RPD/8K TPM/200K TPD — one image read ≈ 2K + prompt tokens, so ~25–30 image reads/day in that bucket without starving text rotation if shared. **Preview model risk** | **Best free *backup* vision**, and it doubles as the best-Japanese text bucket — budget its 200K TPD between both jobs |
| Cloudflare Workers AI | Llama 3.2 11B Vision (4,410/61,493 neurons per M — output-heavy), Qwen3.8-27B vision, Llama 4 Scout, Moondream 3.1 | Within the same 10K neurons/day | Viable third lens; test OCR of Japanese tables carefully (11B vision is weak) |
| OpenRouter `:free` | Free vision models exist in roster (e.g. Gemma 4 26B/31B `:free`, Nemotron VL `:free` — roster rotates) | 50 RPD (1,000 after $10) shared with text free usage | Opportunistic backup only |
| Cohere Command A Vision | Trial key, 20 RPM | Inside the 1,000 calls/month trial cap; **production use barred on trial keys** | Evaluation only |
| Z.AI GLM-4.6V-Flash | $0 model, vision | Dynamic concurrency (~1) | Slow-drip backup; Japanese OCR untested |
| OVH AI Endpoints | Qwen2.5-VL-72B-Instruct (strong VL model) | Anonymous 2 RPM/IP/model | Strong model, sandbox framing |
| Paid fallback | Gemini Flash-Lite paid $0.10/$0.40; Groq Qwen3.8-27b $0.80/$4.00 (expensive output) | — | Gemini paid vision is ~an order cheaper than Groq's |

Sources: Groq vision — https://github.com/VanyaRPP/task-monitoring-app/blob/HEAD/research_notes/…/groq_cerebras_sambanova.md (Sep 2026, citing Groq Vision docs, index) and https://freellmapi.co/free-vision-api (checked 2026-11-28, index); Cloudflare — official pricing page (verified live); Gemini — pricing compilations above.

### 6. Traps

1. **Multiple accounts to multiply quotas — expressly prohibited (Groq).** Groq Acceptable Use & Responsible AI Policy (effective 2025-10-15, official, https://console.groq.com/docs/legal/ai-policy): users must not use the services *"beyond published parameters, rate limits, or use limitations, **including by registering multiple accounts or orchestrating usage between multiple organizations**."* Groq's Services Agreement adds Groq has "no obligation to provide multiple accounts." **Per-model rotation on one account is fine; multi-account farming is a ban risk.**
2. **Google — same principle, less explicit wording.** Google APIs Terms §2(d) bar circumventing documented API limits; Gemini limits are **per project, not per key** (extra keys in one project gain nothing), and Google AI forum staff have stated building a proxy **to circumvent rate limits / resell free-tier access violates the TOS**. Rotating multiple free projects/accounts to multiply quota should be treated as circumvention. (Index: https://discuss.ai.google.dev/t/subject-question-about-multiple-projects-and-fallback-keys-in-a-gemini-powered-app/203894 , Nov 2026.)
3. **Evaluation-only licences masquerading as free tiers:** NVIDIA NIM free endpoints (Trial Terms: internal testing/evaluation, **not production**), Cohere trial keys (**no production or commercial use**, 1,000 calls/mo), SambaNova preview models (evaluation framing), Groq/Cloudflare **preview models** (qwen3.8-27b — "may be discontinued at short notice"). For a personal/research robot this may be acceptable risk, but none is a contractual production right.
4. **One-time trials dressed as free tiers:** Cerebras $5/30 days (card required), Alibaba 1M tokens/90 days/model, Fireworks $1, SiliconFlow $1, Together $5 *minimum purchase* (not a credit — a paywall).
5. **Free-tier data use:** Gemini free tier and (historically) Mistral Experiment allow provider use of inputs/outputs to improve products. The robot sends *public* Japanese official-page excerpts, so impact is low — but do not send anything non-public on free tiers. Gemini paid tier does not train on data.
6. **Scraping terms:** No provider above was found to forbid reading *public web pages you supply as text* per se; the workload is "LLM reads excerpts," not provider-side scraping. The binding constraints found are the rate-limit-circumvention and production-use clauses above. **Could not verify** any provider clause specifically about automated government-page scraping (see below).
7. **Volatility trap (2026 pattern):** Groq removed Llama models (Aug), HF ended free credits (Oct), Mistral ended free API (Nov), Gemini free Flash RPD collapsed during 2026. Any free stack needs a paid fallback path wired in advance — which, at ~4¢/wave, is cheap insurance.

---

## Ranked Table

Baseline = current state: Groq gpt-oss-120b free only ≈ **31 reads/day** (200K TPD) + Gemini Flash free (volatile, ≈20–250 RPD depending on model/month).

| # | Option | Capacity gain vs baseline | Cost | Signup friction | Integration effort | Durability verdict |
|---|---|---|---|---|---|---|
| 1 | **Groq per-model rotation** (120b + 20b + Qwen3.8-27b) | **×3 Groq: 600K TPD ≈95 reads/day** | $0 | None — same account/key | **Drop-in**: model-string rotation + pacing in existing OpenAI client | **High** for 120b/20b (production); Medium for Qwen (preview) |
| 2 | **Gemini leg → Flash-Lite model** | Free RPD ~20 (Flash) → **~500 (Flash-Lite)** per Nov-2026 tables | $0 | None | Drop-in model change; verify quote quality | Medium (Google cuts quotas often) |
| 3 | **Cloudflare Workers AI** (Qwen3-30B-A3B / GLM-4.7-Flash) | **+~230–270 reads/day** | $0 | Account, no card; ~10 min | Small adapter (account ID + token, REST/OpenAI-compat) | **High** (standing free allocation) |
| 4 | **OpenRouter $10 unlock** | Free models 50 → **1,000 RPD** (shared pool, rotating roster) | **$10 one-time** (+$0.80 fee) | Card for top-up; ~5 min; plug already in code | **Drop-in** (key only) | Medium-high (standing policy; roster churn) |
| 5 | **Groq Developer pay-as-you-go** | **250K TPM / 500K RPD per model — effectively uncapped** for this workload | **~$0.02–0.04/wave**; no upfront fee | Payment method on file; ~5 min | Drop-in (same key/account upgrade) + unlocks Batch/Flex | **High** (paid contract) |
| 6 | **Gemini paid Tier 1 (Flash-Lite)** | 4K RPM/150K RPD class | ~$0.03/wave; batch/Flex $0.014 | GCP billing link; ~10–15 min | Already integrated (same API) | High |
| 7 | OVH AI Endpoints (anonymous) | +2 RPM/model × ~6 models, no daily cap published | $0 | **None at all** | Drop-in base-URL | Low-medium (sandbox, per-IP) |
| 8 | Z.AI GLM Flash $0 models | +uncapped-$0 tokens but ~1 concurrent | $0 | Account, no card (intl) | Drop-in base-URL | Medium |
| 9 | NVIDIA NIM free | ~40 RPM, huge catalog | $0 | Account + possible phone verify | Drop-in base-URL | **Low for production — eval-only terms** |
| 10 | SambaNova free | +20 RPD × 2 models | $0 | Account, no card | Drop-in | Low (preview, tiny) |
| 11 | DeepSeek direct (paid, off-peak scheduled) | Concurrency-scale | ~$0.04/wave off-peak | Account + top-up; Japan payment unverified | Drop-in base-URL | Medium-high (paid) |
| 12 | Cohere trial | +1,000 calls/month | $0 | Account, no card | **New adapter** (native API) | Low — **production barred** |
| 13 | Cerebras trial / Alibaba grant / Fireworks $1 | One-off bursts | $0–card-gated | Card (Cerebras/Alibaba) | Drop-in | **One-time only** |
| — | Mistral free API, HF free credits, GitHub Models, Together free | **0 — ended/retired** | — | — | — | **Dead** |

## Shortlist

### (a) Best zero-cost stack achievable this week
1. **Groq rotation** across `gpt-oss-120b` (hard pages) → `gpt-oss-20b` (easy reads) → `qwen/qwen3.8-27b` (Japanese-heavy + all image reads), paced at ≤8K TPM/model. ≈95 text reads/day + vision in the Qwen bucket.
2. **Gemini leg switched to a Flash-Lite model** for bulk text (keep full Flash for hardest pages/images within its small RPD).
3. **Add Cloudflare Workers AI** with `qwen3-30b-a3b-fp8` (primary overflow, ~270 reads/day) / `glm-4.7-flash` (second bucket is *not* separate — neurons are account-wide, so pick one model/day or split the neuron budget deliberately).
4. **Overflow valves (no signup/low signup):** OVH anonymous endpoints (rotate models), Z.AI GLM-4.7-Flash for slow sequential reads, OpenRouter `:free` at 50 RPD even before paying.
Combined realistic ceiling: **~350–450 reads/day** — a 12-place wave (~40 reads) becomes a <1-hour job with headroom, vs ~1.3 days of Groq-only quota today.

### (b) Best near-zero-cost stack (≤US$10 one-time)
Everything in (a), plus **OpenRouter: buy exactly $10 of credits once** (costs $10.80 with the minimum fee) → free-model ceiling jumps to **1,000 RPD permanently** (lifetime-purchase based, persists even if balance is spent). Keep the $10 balance itself as a paid emergency reserve (it can also pay for DeepSeek/Gemini-class models via OpenRouter at list +5.5%). This is the highest durability-per-dollar purchase available; it also de-risks any single free roster change. (Fireworks' $1 and Cerebras' $5 are *not* better uses of the money — they expire/consume.)

### (c) Best paid-per-use stack (a few $/month acceptable)
1. **Upgrade the existing Groq account to Developer** (payment method, no upfront charge): gpt-oss-120b at $0.15/$0.60, 250K TPM — a wave costs **4.3¢**, ten waves/month ≈ **$0.43**. Use gpt-oss-20b ($0.022/wave) for easy reads.
2. **Link billing on the existing Gemini project (Tier 1)** and use **2.5 Flash-Lite** ($0.029/wave) as the diverse second engine + primary vision; enable **Batch or Flex (50% off → 1.4¢/wave)** for scheduled waves once the submit/poll workflow split is built.
3. Keep the entire free stack from (a) as first-choice routing and let paid be the spillover — expected real spend **well under $1–2/month** at current volumes, with rate-limit 429s effectively eliminated.
DeepSeek direct is a credible substitute for leg 1 if Groq is ever unavailable (schedule waves off-peak JST for half price), but adds a second billing relationship and unverified Japan payment friction for no saving at this scale.

## Could not verify
- **Exact current Gemini free RPD/RPM for the robot's own project** — Google no longer publishes a free-tier table; values are per-project in AI Studio. The 20 RPD (Flash) / 500 RPD (Flash-Lite) figures are Nov-2026 secondary compilations of the official rate-limits page; the parent agent should read the project's own AI Studio rate-limit page before relying on them.
- **Groq official rate-limits page direct read** — the console page is JS-rendered; values above are from three independent Nov/Oct-2026 readings of that official table that agree exactly, plus Groq's Batch/models docs opened directly. Console Limits page is authoritative per-org.
- **DeepSeek Japan payment/signup friction** (Japan-issued card acceptance, phone requirements) — no authoritative source found; pricing and JST peak windows are documented, eligibility of Japan as a customer region is implied but not stated on a page read.
- **Japan availability statements** for SambaNova, Cerebras, Cohere, Z.AI intl, OVH — none publish a Japan exclusion list that was found; only Gemini (Japan explicitly eligible) and Alibaba (free quota region-locked away from Tokyo) had explicit region statements.
- **NVIDIA's exact free RPM** — NVIDIA does not publish it; ~40 RPM is consistent community/forum reporting and its own site summary ("up to 40 RPM for most models" in search-indexed build.nvidia.com FAQ text), but it is not a contractual number.
- **Any provider clause specifically about automated scraping of government pages** — none found; constraints found are circumvention/production-use clauses (§6).
- Cloudflare OpenAI-compatible endpoint specifics and whether all listed models are available on the Free plan vs Paid-only (some frontier models are Paid-gated) — verify model availability in the account dashboard on signup.

## Sources
All read 2026-11-29; "verified live" = opened directly in research browser; "index" = search-index reading of the page / official-derived compilation.

- Groq Batch API (official) — https://console.groq.com/docs/batch — **verified live**
- Groq Acceptable Use & Responsible AI Policy (official) — https://console.groq.com/docs/legal/ai-policy — index (quoted in search results)
- Groq Services Agreement (official) — https://console.groq.com/docs/legal/services-agreement — index
- Groq free limits/models, Nov 25 2026 reading of official docs — https://blog.laozhang.ai/en/posts/groq-api-free-tier — index
- Groq free/Developer limits, Nov 21 2026 — https://www.devgems.io/blog/groq-free-tier-limits-2026 ; https://www.devgems.io/blog/groq-developer-plan-2026 — index
- Groq offer/limits digest, Oct 18 2026 — https://www.developersdigest.tech/models/free-api/groq — index
- Cloudflare Workers AI Pricing (official, updated 2026-11-18) — https://developers.cloudflare.com/workers-ai/platform/pricing/ — **verified live**
- Cohere rate limits (official, updated 2026-08-27) — https://docs.cohere.com/docs/rate-limits#trial-key-limitations — **verified live**
- GitHub Models retirement (official) — https://docs.github.com/en/github-models — **verified live**
- Gemini pricing/free/batch compilations of official pages, checked Nov 17 2026 — https://inferencehub.org/blog/gemini-api-pricing-2026 — index
- Gemini rate limits by tier, updated Nov 18 2026 — https://www.scriptbyai.com/gemini-api-rate-limits/ — index
- Gemini Batch terms compilation, Oct 15 2026 — https://tools.its-tahir.com/batch-api-calculator — index
- Mistral free API ended, checked Nov 18–28 2026 vs Mistral docs — https://enrai.web.id/blog/mistral-free-api ; https://llms.free/apis/mistral ; https://byoklist.com/guides/mistral-api-key — index
- Cerebras trial — https://stacksfree.com/blog/cerebras-free-tier-guide-2026/ ; https://www.developersdigest.tech/models/free-api/cerebras — index (both citing Cerebras official FAQ/rate-limits)
- Hugging Face free credit ended Oct 7 2026 — https://klymentiev.com/blog/huggingface-inference-api (re-checked Nov 27 2026); https://freellmcredits.com/guides/free-ai-credits-october-2026 — index
- SambaNova free limits, Nov 24–28 2026 — https://costbench.com/best/best-llm-api-with-free-tier/ ; https://www.benchleader.com/free-llm-api — index
- NVIDIA NIM free terms/credits abolition — https://klymentiev.com/blog/nvidia-nim-free-credits (updated Nov 28 2026); https://aliteq.com/nvidia-build-free-hosted-models (Oct 3 2026, reading NVIDIA FAQ/Trial Terms) — index
- OpenRouter limits/fees, Nov 2026 — https://www.devgems.io/blog/is-openrouter-free-2026 — index
- Together/Fireworks/DeepInfra credit status, Sep 29 2026 — https://seedrouter.ai/blog/together-ai-alternatives — index
- Alibaba Model Studio free quota — https://help.aliyun.com/en/model-studio/new-free-quota ; https://www.macrostack.net/compute/ai-api-prices/alibaba-qwen (Nov 17 2026) — index
- OVH AI Endpoints anonymous limits, Nov 28 2026 — https://llms.free/apis/ovhcloud-ai-endpoints ; https://freellmapi.co/free-ovh-ai-endpoints-api — index
- Z.AI $0 Flash models, Nov 28 2026 — https://llms.free/apis/z-ai — index
- DeepSeek V4.1-Flash pricing/JST peak — https://aicraftjournal.com/articles/deepseek-v4-1-flash-peak-0-30-out-1-20-mit-v4-pro-sep-14 ; https://smartscope.blog/en/blog/deepseek-v4-1-flash-1017-release-benchmarks-price-2026/ — index
- Groq vision (Qwen3.8-27B) — https://freellmapi.co/free-vision-api (Nov 28 2026) — index
- Google multi-project circumvention discussion — https://discuss.ai.google.dev/t/subject-question-about-multiple-projects-and-fallback-keys-in-a-gemini-powered-app/203894 — index
- Japanese capability context — https://dev.classmethod.jp/en/articles/local-llm-guide-2026/ ; https://nvidia-nemo.github.io/Skills/evaluation/multilingual/ — index
