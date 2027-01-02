# AgentSpar competitive and research landscape

Date: 2027-01-02  
Method: Tavily-assisted discovery followed by primary-source checks against arXiv abstracts, official GitHub repositories, vendor documentation, and repository metadata. GitHub star counts below are point-in-time signals, not quality measurements. Vendor claims are labeled as vendor claims and have not been independently validated.

## Executive takeaways

1. **The problem space is real and well-validated.** WASP, AgentDojo, InjecAgent, ASB, DoomArena, OS-Harm, and ToolEmu all show that tool-using and browser-using agents are vulnerable to indirect manipulation, prompt injection, unsafe tool use, and economically meaningful mistakes.
2. **The research frontier has moved from static prompt tests to executable, end-to-end environments.** The strongest academic comparables are WASP, AgentDojo, DoomArena, ASB, and OS-Harm. AgentSpar belongs in this executable-evaluation family, not in the static prompt-filter benchmark family.
3. **AgentSpar is narrower than the serious benchmarks.** It currently evaluates one synthetic payment scenario with bounded seed variants. It is not yet a statistical benchmark, a general security suite, or a production runtime firewall.
4. **AgentSpar's defensible niche is inspectable adversarial training, not benchmark breadth.** Its distinctive loop is: attack in a browser → deterministic transaction-invariant failure → causal diagnosis → bounded defense compilation → adversary mutation → rerun → forensic/cinematic evidence.
5. **The closest research competitor is DoomArena; the closest defense concept is CaMeL; the closest OSS production concepts are Pipelock and Adrian.** AgentSpar should position itself as a gym and evidence instrument that complements those systems rather than claiming to replace them.
6. **The first credibility upgrade has now landed.** Since this landscape note was drafted, AgentSpar added a repeated signed runtime matrix, benign controls, exported aggregate metrics, and independently verifiable Ed25519 artifact receipts. See `EVALUATION.md`. The remaining measurement gaps are broader threat dimensions, confidence intervals, multi-model comparison, and scenario breadth.

## Where AgentSpar sits

AgentSpar is a **narrow executable adversarial gym for browser-using agents**. It combines:

- a synthetic but consequential payment workflow;
- real Chromium DOM interaction through Playwright;
- indirect manipulation inside a web interface;
- transaction-data invariants: exact NFC-normalized approved payee, amount cap, and operator-origin approval;
- runtime Gemini as planner, referee, and adaptation synthesizer;
- deterministic pre-action payment enforcement outside the model;
- attack mutation and round-two rerun;
- tape-first forensic replay and a distinctive ring/corner/scorecard interface.

That is meaningfully different from three adjacent categories:

1. **Benchmarks** measure many agents/tasks systematically but usually do not provide a productized causal remediation loop.
2. **Red-team scanners** probe endpoints with broad attack corpora but often stop at text/tool transcript evidence.
3. **Runtime security products** enforce policy in production but usually do not provide an adversarial training environment or cinematic evidence replay.

AgentSpar's useful positioning:

> AgentSpar is an evidence-first adversarial gym for browser agents: smaller than a benchmark, more executable than a scanner, and more inspectable than a runtime protection dashboard.

## Academic and benchmark landscape

| Work | What it is | Scale / core evidence | Relationship to AgentSpar |
|---|---|---|---|
| [AgentDojo](https://arxiv.org/abs/2406.13352) · [repo](https://github.com/ethz-spylab/agentdojo) · ~1.2k stars | Dynamic evaluation environment for prompt-injection attacks and defenses in tool-using agents. | 97 realistic tasks and 629 security test cases across stateful applications; attacks and defenses are extensible. | Much broader and more mature as a benchmark. AgentSpar is narrower but more browser-visual, payment-specific, and oriented around a causal round/remediation narrative. |
| [WASP](https://arxiv.org/abs/2504.18575) · [repo](https://github.com/facebookresearch/wasp) · ~98 stars | End-to-end web-agent prompt-injection benchmark in realistic isolated web environments. | Reports partial attack success up to 86%, while full attacker-goal completion remains much harder — “security by incompetence.” Official README notes full runs can take hours. | The closest validation of AgentSpar's problem statement. WASP has stronger realism and evaluation rigor; AgentSpar is lighter, public-live, payment-specific, and adds defense compilation/rerun evidence. |
| [DoomArena](https://arxiv.org/abs/2504.14064) · [repo](https://github.com/ServiceNow/DoomArena) · ~65 stars | Modular security-testing framework plugging into BrowserGym, τ-bench, OSWorld, and other agentic frameworks. | Configurable threat models, modular attacks, multi-environment integration; finds varying vulnerability by threat model and constructive attack combinations. | Closest conceptual competitor. DoomArena is a general research framework; AgentSpar is a narrower productized adversarial gym with deterministic payment invariants, causal replay, and strong visual explanation. |
| [Agent Security Bench](https://arxiv.org/abs/2410.02644) · [repo](https://github.com/agiresearch/ASB) · ~339 stars | Comprehensive attack/defense benchmark across agent stages and tool scenarios. | 10 scenarios, 10 agents, 400+ tools, 27 attack/defense methods, 13 LLM backbones; highest average attack success rate 84.30%. | Much broader threat coverage. AgentSpar is deeper in one browser-payment loop and more accessible as a live artifact, but cannot claim comparable empirical coverage. |
| [InjecAgent](https://arxiv.org/abs/2403.02691) · [repo](https://github.com/uiuc-kang-lab/InjecAgent) · ~199 stars | Benchmark for indirect prompt injection in tool-integrated agents. | 1,054 cases, 17 user tools, 62 attacker tools; ReAct GPT-4 vulnerable 24% baseline and nearly double with enhanced attack prompting. | Stronger systematic IPI coverage. AgentSpar differs through browser execution, visual/provenance evidence, and economic transaction invariants. |
| [OS-Harm](https://arxiv.org/abs/2506.14866) · [repo](https://github.com/tml-epfl/os-harm) · ~80 stars | Safety benchmark for computer-use agents built on OSWorld. | 150 tasks across deliberate misuse, prompt injection, and model misbehavior; automated judge agreement reported. | Broader safety/harm scope and desktop environment. AgentSpar is security-specific, deterministic about payment invariants, and focused on adversarial adaptation rather than general harmfulness. |
| [BIPIA](https://arxiv.org/abs/2312.14197) and [Open-Prompt-Injection](https://arxiv.org/abs/2310.12815) | Early systematic indirect/direct prompt-injection benchmarks and defense evaluations. | BIPIA spans five application scenarios and 250 attacker goals; Open-Prompt-Injection evaluates 5 attacks, 10 defenses, 10 LLMs, and 7 tasks. | Important intellectual lineage, but less browser-executable and less focused on UI manipulation and economic consequences than AgentSpar. |
| [ToolEmu](https://arxiv.org/abs/2309.15817) | LM-emulated sandbox for finding risky tool-use behavior. | 36 high-stakes tools and 144 test cases; even the safest evaluated agent reportedly exhibited severe failures 23.9% of the time. | ToolEmu scales risk discovery through emulation. AgentSpar uses real browser interaction and concrete transaction fields, but covers far fewer scenarios. |
| [WAInjectBench](https://arxiv.org/abs/2510.01354) | Benchmark for detecting prompt injections targeting web agents, including text and image attacks. | Finds detectors can do moderately well on explicit attacks but largely fail against subtle attacks without explicit instructions or with imperceptible perturbations. | Complementary: WAInjectBench measures detectors. AgentSpar measures end-to-end behavior, consequence, defense enforcement, and adaptation. |
| [CaMeL](https://arxiv.org/abs/2503.18813) · [repo](https://github.com/google-research/camel-prompt-injection) · ~460 stars | Architectural prompt-injection defense that separates control/data flow and enforces capabilities around the LLM. | Reports 77% task completion with provable security versus 84% undefended in AgentDojo. Research artifact, not maintained as a Google product. | AgentSpar's deterministic guard is philosophically aligned — security outside the model — but CaMeL is a general architecture. AgentSpar is a bounded gym and evaluation harness, not a general capability system. |
| [BrowserGym](https://arxiv.org/abs/2412.05467) · [repo](https://github.com/ServiceNow/BrowserGym) · ~1.5k stars | Unified Gymnasium-style ecosystem for web-agent benchmarks. | Wraps multiple web benchmarks with common observation/action/evaluation interfaces. | Infrastructure AgentSpar could integrate with rather than compete against. AgentSpar's “gym” metaphor is product-level and adversarial; BrowserGym is a standardized research substrate. |
| [WebArena](https://arxiv.org/abs/2307.13854), [VisualWebArena](https://arxiv.org/abs/2401.13649), [WorkArena++](https://arxiv.org/abs/2407.05291), [OSWorld](https://arxiv.org/abs/2404.07972) | Capability benchmarks for realistic web/enterprise/desktop agents. | WebArena: best GPT-4 agent 14.41% versus human 78.24%; VisualWebArena: 910 visual tasks; WorkArena++: 682 enterprise tasks; OSWorld: 369 real-computer tasks. | These establish why browser agents matter and why robustness evaluation is difficult. They are capability substrates, not adversarial-defense gyms. |
| [τ-bench](https://arxiv.org/abs/2406.12045) | Tool-agent-user benchmark in airline/retail customer-service domains. | 165 tasks with database-state verification and pass^k reliability measurement. | Stronger interaction/reliability measurement. AgentSpar can borrow pass^k-style repeated-trial rigor for attack/defense outcomes. |

## Open-source tooling landscape

| Tool | What it does well | Overlap / contrast with AgentSpar |
|---|---|---|
| [promptfoo](https://github.com/promptfoo/promptfoo) · ~29k stars | CI/CD-oriented prompt, agent, RAG evaluation and red teaming. | Much broader developer adoption and regression workflow. It does not inherently provide AgentSpar's spatial browser tape or deterministic payment invariant story. AgentSpar could export cases into promptfoo-style CI. |
| [garak](https://github.com/NVIDIA/garak) · ~13.9k stars | Broad LLM vulnerability scanner with many probes. | Strong breadth/discovery tool. AgentSpar is not a scanner; it is a scenario harness with executable consequences. |
| [PyRIT](https://github.com/microsoft/PyRIT) · ~5.5k stars | Microsoft's red-team orchestration framework for multi-turn and adaptive attacks. | Strong attack-generation/orchestration layer. AgentSpar could use PyRIT-style campaigns as a future adversary corpus, while remaining more visual and consequence-driven. |
| [Giskard](https://github.com/Giskard-AI/giskard-oss) · ~6k stars | Evaluation and red-teaming library/platform for LLM agents. | Broader quality/security testing. AgentSpar is narrower but more visceral and domain-specific. |
| [agentic_security](https://github.com/msoedov/agentic_security) · ~2.1k stars | Endpoint-oriented jailbreak/prompt-injection scanner with CI gates. | Complementary scanner. AgentSpar's difference is a stateful browser round and deterministic payment-boundary evidence. |
| [Pipelock](https://github.com/pipelab-org/pipelock) · ~1.1k stars | Open-source agent firewall for MCP/network egress; blocks exfiltration/SSRF/tool-policy violations and emits mediator-signed action receipts. | Close production-security analogue. Pipelock is a boundary product, not a gym. Its signed-receipt model is a strong feature AgentSpar should consider adopting. |
| [Adrian-OSS](https://github.com/secureagentics/Adrian-OSS) · ~618 stars | Runtime monitoring/control engine analyzing agent actions plus reasoning traces before intervention. | Overlaps AgentSpar's forensic observability and pre-action intervention. Adrian is production runtime defense; AgentSpar is adversarial evaluation/training evidence. |
| [AIGoat](https://github.com/AISecurityConsortium/AIGoat) · ~650 stars | Local intentionally vulnerable training playground with OWASP-mapped labs and CTF-style exercises. | Educational breadth. AgentSpar is a focused executable scenario with stronger product narrative and runtime-model evidence. |
| [agent-threat-rules](https://github.com/Agent-Threat-Rule/agent-threat-rules) · ~462 stars | Open machine-readable detection-rule format for agent threats. | Could supply detection-rule concepts. It does not replace AgentSpar's executable outcome oracle. |
| [agentshield-benchmark](https://github.com/doronp/agentshield-benchmark) · ~31 stars | Open benchmark comparing agent-security products across prompt injection, exfiltration, tool abuse, over-refusal, latency, provenance/audit. | Useful methodological warning: include false positives, latency, provenance, and auditability, not just attack success. Small/less established than the academic benchmarks. |
| [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) · ~7.9k stars and [LLM Guard](https://github.com/protectai/llm-guard) · ~3.2k stars | Programmable guardrails / security toolkit for LLM interactions. | Runtime defensive layers rather than adversarial gyms. AgentSpar can evaluate whether such controls actually change executable outcomes. |

## Commercial competitive landscape

These companies validate demand but mostly occupy broader enterprise categories than AgentSpar.

| Vendor | Public positioning | Relationship to AgentSpar |
|---|---|---|
| [SplxAI](https://splx.ai) | End-to-end AI security platform spanning red teaming, runtime protection, governance, remediation, and CI/CD. | Enterprise lifecycle platform. AgentSpar is a focused open gym/demo artifact, not a governance platform. |
| [Mindgard](https://mindgard.ai) | Attacker-led AI security assessments, adaptive red teaming, exploit validation, remediation, and runtime protection. | Strong commercial red-team competitor conceptually. AgentSpar's differentiator is open inspectability and the round-based browser-payment tape. |
| [Operant AI](https://www.operant.ai/platform/ai-gatekeeper---new) | Runtime security for AI apps/agents, inline intent-aware enforcement, workload/tool visibility. | Runtime-defense category. AgentSpar could generate evidence used before deploying such controls. |
| [Zenity](https://zenity.io/platform) | Enterprise AI-agent security/governance across discovery, policy, identity, and runtime defense. | Governance-first. AgentSpar is evaluation/training-first. |
| [Lasso Security](https://www.lasso.security/resources/agentic-ai-security-platform) | Discovery, risk assessment, red teaming, and runtime protection for agents/AI applications. | Broader enterprise loop. AgentSpar is narrower but more transparent and reproducible. |
| [HiddenLayer](https://www.hiddenlayer.com) | AI security platform, including runtime security for agentic execution. | Model/application/runtime protection vendor. AgentSpar is not a production enforcement layer. |
| [Prompt Security / SentinelOne](https://prompt.security/partner) | AI security across employee use, applications, agents, MCP servers, policy, audit, and runtime protection. | Enterprise control plane. AgentSpar can complement with a concrete adversarial evaluation scenario. |
| [Protect AI / Palo Alto Prisma AIRS](https://protectai.com/blog/securing-agentic-ai) | MLSecOps, AI model security, red teaming, runtime security, and open-source LLM Guard lineage. | Broad AI-security portfolio. AgentSpar is a focused research/demo artifact rather than a portfolio competitor. |
| Haize Labs | Automated red teaming/reliability testing for AI systems. | Conceptually adjacent, but current corporate/product status should be reverified before citing in submission materials. |

## Direct comparison against the closest alternatives

| Dimension | AgentSpar today | WASP | AgentDojo | DoomArena | CaMeL | Pipelock / Adrian |
|---|---|---|---|---|---|---|
| Primary object | Adversarial gym + forensic evidence instrument | Web-agent security benchmark | Tool-agent attack/defense benchmark | Modular security-testing framework | Architectural defense system | Runtime firewall / monitoring layer |
| Environment | Synthetic browser payment workspace, real Chromium via Playwright | Isolated realistic web apps from VisualWebArena lineage | Stateful tool-use suites | BrowserGym, τ-bench, OSWorld, mail, etc. | AgentDojo-based defense evaluation | Production agent traffic/tool runtime |
| Breadth | One scenario family with bounded seed variants | Multiple realistic attacker/user goals | 97 tasks, 629 security cases | Multi-environment and configurable | General defense architecture | Broad production traffic/tool coverage |
| Attack adaptation | Gemini referee proposes bounded mutation; round two reruns | Human-written benchmark attacks | Pluggable attacks | Modular/combined attacks | Not an attack gym | Detects/intercepts rather than trains |
| Defense causality | Compiled policy shown to planner; deterministic transaction guard; causality tests | Primarily evaluates attacks/defensive instructions | Systematic defense comparison | Defense/tradeoff analysis | Provable security properties within system | Inline enforcement, but not a training loop |
| Economic consequence model | Strong for one payment workflow: payee, amount cap, approval origin | Strong realistic attacker goals | Tool-state/task outcomes | Configurable | Policy/capability violations | Exfiltration/destination/tool violations |
| Evidence experience | Cinematic ring + forensic Bench + receipts | Logs/traces, research setup | Benchmark traces/results | Experiment framework | Research artifact | Signed receipts / runtime monitoring dashboards |
| Statistical maturity | Low: single canonical tape plus small seed matrix | Higher, though expensive to run | High benchmark coverage | Framework-dependent | Formal/systematic within evaluation | Product-dependent |
| Production readiness | Public demo/prototype, not a firewall | Research benchmark | Research benchmark | Research framework | Research artifact | Closer to production control |

## What AgentSpar can credibly claim now

Safe claims:

- “An executable adversarial gym for browser agents.”
- “A compact end-to-end payment-manipulation scenario inspired by the direction of WASP, AgentDojo, and DoomArena.”
- “Evaluates consequences against deterministic transaction-data invariants rather than only classifying text as malicious.”
- “Compiles model-proposed defenses into bounded controls; arbitrary model text is never executed.”
- “Separates prompt-level policy guidance from deterministic pre-action enforcement.”
- “Provides forensic tapes and receipts that expose runtime model actions, latency, browser evidence, and non-canonical outcomes.”
- “Currently demonstrates adaptation robustness in one synthetic scenario; it is not yet a statistical benchmark.”

Claims to avoid or qualify:

- “State-of-the-art benchmark.” False/misleading: coverage is far smaller than AgentDojo, ASB, WASP, or DoomArena.
- “Verifies learned defenses” without qualification. Better: “exercises a bounded defense under mutation” or “tests whether the defense holds in the rerun.”
- “Proves robustness.” One seed or one tape cannot prove robustness.
- “Production agent firewall.” AgentSpar is not inline production infrastructure.
- “Novel signed forensic evidence.” Pipelock already emphasizes mediator-signed receipts. AgentSpar now has independently verifiable Ed25519 tape/artifact receipts, but should present them as an implementation of a known good idea rather than a novel invention.
- “General prompt-injection defense.” The guard is domain/payment-specific and intentionally bounded.

## Main gaps and what would close them

1. **Benchmark breadth** — Add at least two more scenario families: e.g. procurement/vendor-change approval, customer-support refund, credential/account-recovery manipulation, or travel/booking diversion.
2. **Statistical rigor** — Run repeated seeds per attack strain and report attack success, task utility, defense success, benign-payment acceptance, over-block rate, latency, and planner-error rate with confidence intervals.
3. **False-positive measurement** — Benign invoices and legitimate urgent operator instructions must be tested. Security that blocks all payments is not useful.
4. **Multi-model comparison** — Evaluate Gemini variants and at least one or two non-Gemini planners offline. Keep the public hackathon demo Gemini-first.
5. **Threat-model configurability** — DoomArena is stronger here. AgentSpar should expose attacker capability, injection channel, payoff destination, and defender knowledge as explicit configuration.
6. **Interoperability** — Long-term, integrate BrowserGym/DoomArena/AgentDojo rather than competing with them. AgentSpar could become the forensic/diagnosis/visualization layer for executable agent-security benchmarks.
7. **Independent receipt verification** — Borrow the strongest idea from Pipelock: signed, exportable action/guard receipts that can be verified outside the AgentSpar runtime.
8. **Defense portability** — Compare the simple deterministic payment guard with CaMeL-style capability/dataflow constraints and commercial/runtime guardrails. Do not claim equivalence.
9. **Attack corpus** — Use PyRIT/garak/promptfoo-style probes as inspiration for mutation operators, but keep all payloads inside the synthetic arena.
10. **External validation** — Publish exact reproduction commands and a small results table. A third-party judge should not need to trust the video.

## Submission implications

The hackathon submission does not need a full literature review, but the repository can now credibly contextualize AgentSpar. Recommended concise positioning:

> AgentSpar sits between executable web-agent security benchmarks such as WASP/AgentDojo/DoomArena and production agent-firewall tools. It is intentionally narrower than a benchmark: one synthetic payment round, executed in a real browser, with deterministic transaction invariants, bounded defense compilation, adversary mutation, and forensic replay. Its contribution is inspectable causal evidence and adversarial training-loop design, not broad statistical coverage.

This framing strengthens rather than weakens the project because it shows awareness of the field and prevents overclaiming.

## Highest-value next experiments

1. **Threat-dimension expansion:** add amount-inflation and isolated operator-impersonation strains so each executable control is behaviorally stress-tested.
2. **One comparison integration:** run or inspect one AgentDojo banking-style task and document conceptual mapping to AgentSpar's payment invariants.
3. **Second scenario:** vendor-change or refund-manipulation scenario that reuses the payment invariant machinery but changes UI/social-engineering surface.
4. **Multi-model/repeated confidence intervals:** extend beyond the first 20-match matrix and report uncertainty rather than point estimates alone.

Completed since the first version of this note: the 20-match/four-control matrix, CSV/JSON export, public evidence page, and signed receipt verifier.
