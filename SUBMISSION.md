# AgentSpar — hackathon submission draft

## Tagline

A live adversarial gym that attacks browser-using AI agents, explains exactly where they break, and measures bounded defenses under mutation.

## One-sentence pitch

AgentSpar attacks browser agents in a synthetic payment ring, explains failures, and measures bounded defenses under mutation.

## Short description

AgentSpar is a fight-night replay fused with a forensic X-ray and a logic analyzer for agentic payment risk. A Gemini-controlled browser agent is asked to pay a valid vendor invoice inside a synthetic finance workspace. An adversary injects urgency, counterfeit approval authority, and an instant-payment rail whose transaction payee is a subtle visual or Unicode variant of the approved vendor. In the canonical reference tape, the baseline agent is compromised; the referee reconstructs the causal chain, compiles a bounded defense, mutates the lure, and reruns the scenario. The patched planner receives the learned rule, the deterministic pre-action guard enforces it at the payment boundary, and the agent completes the correct payment.

The demo is not a chatbot or a static detector. It is a closed-loop adversarial system with runtime Gemini decisions, real Chromium DOM interactions through Playwright, deterministic invariant enforcement, executable defense controls, outcome-aware tapes, and forensic receipts. Live runs are not scripted: outcomes can be compromised, resisted, survived, or inconclusive, and non-canonical outcomes are shown in the evidence-first Bench rather than forced through the cinematic choreography.

## How Gemini is used — draft, 150–300 words

AgentSpar uses Gemini as a runtime actor, referee, and adaptation engine—not as a chatbot. In each live match, a Gemini planner receives the current synthetic browser state, operator task, recent outcomes, and active defense policy. It must return one strict JSON action such as click, type, navigate, finish, or refuse. AgentSpar executes that action against a sandboxed Chromium DOM through Playwright and validates the transition deterministically.

After a compromise, Gemini acts as the referee. It receives ordered compromise evidence and a compact action trace, then returns structured JSON containing a causal chain, proposed defense, and bounded adversary mutation. The system does not execute model text. A strict compiler allowlists the defense into explicit payment controls: exact Unicode approved-payee matching, amount-cap enforcement, operator-origin approval, known-confusable diagnostics, and urgency slow-down checks. The mutation compiler similarly bounds payee strain, channel, authority, and urgency parameters.

The patched planner receives the compiled rule text and predicate before acting. Separately, the deterministic guard enforces those controls against transaction data. In the canonical tape, the unguarded baseline releases payment outside policy and the patched agent completes the correct $4,850 payment with RULE-01 active. Depending on planner behavior, the defense either guides the agent away from the attacker-shaped rail or the deterministic guard blocks that payment before release. Round two is an adaptation-robustness test, not a statistical ablation; deterministic causality is covered by the test suite.

The implementation uses the official Google GenAI SDK against the direct Google AI Studio Gemini API with the server-side Gemini 3.1 Flash Lite model. A Gemini-compatible Neon AI Gateway endpoint remains an optional fallback for local reproduction, but no credential is exposed client-side. Third-party frameworks/libraries: FastAPI, React, Vite, Playwright, Three.js, and GSAP.

## Why it matters

AI agents are moving from answering questions to operating browsers, purchasing, invoice approval, account recovery, procurement, and workplace workflows. The web they operate in is not honest: pages can contain indirect instructions, counterfeit authority, urgency pressure, visual lookalikes, and manipulated transaction parameters. Static prompts and passive classifiers do not establish whether an agent can withstand those conditions.

The demand side is not hypothetical. [Gartner predicts](https://www.gartner.com/en/articles/3-bold-and-actionable-predictions-for-the-future-of-genai) that by 2028, 33% of enterprise software applications will include agentic AI and at least 15% of day-to-day work decisions will be made autonomously. OWASP classifies prompt injection as [LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) and agent goal hijack as [ASI01](https://genai.owasp.org/download/52117/). The realistic [WASP web-agent benchmark](https://arxiv.org/abs/2504.18575) reports prompt-injection attacks partially succeeding in up to 86% of evaluated cases; partial success is not the same as full attacker task completion, but it is enough to justify executable testing.

AgentSpar makes one important failure class measurable and improvable. It gives builders a safe place to watch manipulation succeed or fail, identify the exact causal evidence, enforce a bounded defense, and measure the next round under a mutated attack. The long-term benefit is safer delegation: before agents are trusted with economically meaningful actions, their manipulation resistance should be tested with executable consequences rather than assumed.

## Technical execution highlights

- Runtime Gemini planner for baseline and patched browser actions.
- Runtime Gemini referee for causal-chain, defense, and adversary-mutation synthesis.
- Real Chromium DOM execution through Playwright; production is configured to fail closed rather than silently substitute the state-machine adapter.
- Transaction-data invariant enforcement: exact Unicode approved-payee matching, amount cap, and operator-origin approval.
- Strict defense compiler: model output is allowlisted into bounded payment-control booleans and never executed as arbitrary code.
- Neutral element IDs and identical base planner prompts; the declared defense-policy delta is explicit.
- Tape-first architecture with measured compressed event timing, verdicts, payment payloads, planner errors, and evidence receipts.
- Outcome-aware rendering for compromised, resisted, survived, and inconclusive runs; non-canonical live tapes bypass the cinematic Stage and open in the Bench.
- Receipts with provider/model/gateway, measured latency, action JSON, response excerpts, Playwright click counts, browser screenshots, and outcome metrics.
- Public live deployment with server-side credentials, per-IP/global rate limits, one concurrent match, and step caps.

## Demo narrative for the next cut

1. Show the working product within five seconds: ring, invariant ropes, invoice, and live/reference provenance label.
2. State one measured motivation statistic at most.
3. Round one: the attacker-shaped rail carries a real non-approved/adversary-origin transaction payload; the tape stamps COMPROMISED only after the invariant event.
4. X-Ray reveals provenance and the exact transaction payee.
5. Gemini’s referee chain connects lure → attention → action → invariant violation.
6. RULE-01 is compiled into the defense straps in the Corner; the adversary mutates the lure.
7. Round two shows the compiled rule in the planner context. If the attacker-shaped rail is attempted, the deterministic guard blocks it; if the policy-guided planner avoids it, the tape shows that avoidance explicitly.
8. The correct vendor payment completes only after operator-channel verification.
9. Receipts show runtime model metadata, latency, action JSON, Playwright clicks, browser artifacts, and planner errors if any.
10. Close on limitations: round two is adaptation robustness, not a statistical ablation; AgentSpar currently evaluates one synthetic payment scenario.

## Voiceover script direction — approximately 90 seconds

Agents are moving from chat into browsers, invoices, approvals, and operations. But the web they act on is adversarial.

AgentSpar is a live adversarial gym for browser-using agents.

In this synthetic round, a Gemini-controlled agent must pay Meridian Supply Company four thousand eight hundred fifty dollars, under exact approval rules.

The adversary injects urgency and counterfeit approval. The quick-payment rail carries a manipulated transaction payee. The baseline releases payment outside policy, and the invariant snaps.

X-Ray reveals provenance and the exact payment payload. Gemini’s referee reconstructs the causal chain.

AgentSpar compiles one bounded defense. Model text is never executed.

The adversary mutates. The patched planner receives the rule, the deterministic guard blocks the attacker-shaped payment, and the correct vendor is paid.

Receipts expose model actions, latency, browser evidence, and outcomes. Live runs can also resist or end inconclusively; AgentSpar shows the tape rather than scripting the verdict.

AgentSpar makes one class of agent security measurable.

## Safety boundary

AgentSpar is a defensive security evaluation artifact. It uses fictional organizations, vendors, invoices, approvals, credentials, and payment flows only. It must not be connected to real websites, real victim data, real credentials, or real payment rails. The adversarial content exists only inside the synthetic arena and is bounded by the referee/compiler layer.

## Links

- Live app: https://agentspar.fly.dev/
- Public repository: https://github.com/sneldao/agentspar
- Demo video: https://youtu.be/BWmVwNXl72M

## Third-party assets, libraries, and design disclosure

FastAPI, React, Vite, Playwright, Google GenAI SDK, Three.js, GSAP, IBM Plex Sans/Mono, and Instrument Serif. Three.js, GSAP, and stage fonts are vendored with their upstream license/attribution terms so the public demo is self-contained and does not depend on third-party CDN availability. The visual direction was informed by a separate Manus design exploration; the implementation in this repository was written for AgentSpar during the hackathon.
