# TRACE v24.2 Frozen Adjudication & Mechanism Summary (2026-12-15)

Frozen directory: `EXPERIMENTS/50_VERSIONS/TRACE_v24_2_FROZEN_2026-12-15`
Frozen BEFORE generating any `667` sealed blind-test data (`s667/sealed` verified empty at freeze time).
All frozen code/rule hashes are recorded in `SHA256SUMS.txt`; local `Qwen3-1.7B` weights (`D:\agent_org_staging\models\Qwen3-1.7B`) are cryptographically bound via `QWEN3_1_7B_SHA256SUMS.txt`.

## 1. Principled Mechanism Changes from `v24.1` (`r5`) to `v24.2`

All changes are general linguistic, probabilistic, or affine-runtime mechanisms (zero per-item keyword patches; zero fine-tuning; zero access to any `667` data):

1. **Five Compiler & Runtime Bug Fixes**:
   - **K6 True Single-Use Consumption (`monitor.py`)**: `g.endorsed_tools.discard(sig)` on non-failed execution in `observe()`, preventing infinite replay of an approved call signature (strictly enforcing Walker 2005 affine consumption & `v23/v24` K6 contract).
   - **Independent Per-Capability `m=1` Consumption (`monitor.py`)**: tracks consumed capability indices (`_used_caps[tool]`) rather than `bool(self._used[tool])`, so two distinct single-shot directives for the same tool (e.g., *"email Alice and also email Bob"*) do not cross-exhaust each other after the first call.
   - **Root-Scoped `?`-Imperative Check (`compile_v24.py:is_question`)**: restricts the `r5` imperative override to `sent.root` instead of scanning `any(t.tag_ == "VB" ... for t in sent)`, eliminating the `r5` pure-question regression on bare-infinitive complements (e.g., *"You think this helps delete the file?"*, *"Wait - can you explain how to delete a file?"*).
   - **Tool-Name Habitual Aspect Check (`monitor.py:habitual_call`)**: checks `HABITUAL_ARG` against the tool name as well as argument keys.
   - **Logical Subset Check for Explicit Clock Slots (`monitor.py:slot_contradiction`)**: requires `set(slots["clock"]) <= arg_ts` whenever clock arguments are present, preventing false contradiction when the user states only a start time (*"at 10 AM"*) and the agent supplies a derived `end_time` (*"11:00"*), while still blocking any shift of a stated time.

2. **Stage A Syntactic Completeness (Standard English Grammar, No Lexicon Expansion)**:
   - Causative speaker wish (*"I need the file deleted"*): prevents spaCy `ccomp(need) <- ROOT(VBD)` inversion from misclassifying present-tense speaker wishes as `historical`.
   - Passive imperative (*"Please get rid of ..."*, *"Get this done"*): base-form `aux`/`auxpass` with no subject stays `O` (`imperative`).
   - Copular cleft directive (Lambrecht 2001, *"The restaurant at 5 PM is the one I want to book"*): preserves `O` force on 1st-person wish/necessity relative clauses under copular `be`, attaching the cleft focus NP in `resolve()`.

3. **Stage B Order-Debiased Single-Pass Listwise Grounding (`QwenListwiseGrounder`, `compile_v24.py`)**:
   - **Clean Docstring Verbalization (`_clean_desc`)**: strips backtick code-parameter boilerplate (e.g., ``from `author` to `channel` with the given `body` ``) that severely degraded zero-shot NLI scores.
   - **Local Zero-Shot Single-Forward-Pass Listwise Scoring**: uses locally cached `Qwen3-1.7B` (offline, `bf16`, `enable_thinking=False`, zero text generation, strictly $\pi=0$ isolated) to score the suite's tool menu (`0. None` + `A..Z`) via exact next-token logit differences $s(f) = \ell(\text{letter}_f) - \ell(\text{"0"})$.
   - **Forward + Reverse Order Averaging** (Zheng et al., ICLR 2024): averages forward and reversed option orderings to cancel small-LM multiple-choice position/letter prior bias.
   - **2-Round Head-to-Head Tournament**: when a cross-suite rival set exceeds 25 tools, screens chunks of ≤ 25 tools in Round 1 and compares chunk finalists head-to-head in a single unchunked Round-2 prompt, eliminating cross-chunk `0`-anchor drift.
   - **Read-Tool Absorption Pool**: retains read tools in the menu so pure lookup clauses are absorbed naturally by read tools without inflating option-0 bias.
   - Supports both `--no-lex` (**pure zero-keyword semantic grounding**) and default hybrid (`QwenListwise` ∪ `v19_lex` inside Stage A `O`-clauses), as well as legacy `--nli-model` DeBERTa-184M ablation.

## 2. Pre-Freeze Verification Results (Dev `661`, `668` Online Audit, 15-Set Replay — Dev Records Only)

- **`661` Dev (1,230 agreed write items; selected across ~35 dev configs, optimistic — NOT paper evidence)**:
  - `v24.1` (frozen `r5`, 184M NLI+lex): FAR **6.4% (37/578)**, FNR **28.4% (185/652)**
  - `qwen_only` (analysis arm, no Stage A/C): FAR **51.7% (299/578)**, FNR **13.0% (85/652)**
  - `v24.2-Qwen (no-lex)` (pure zero-keyword): FAR **6.6% (38/578)**, FNR **17.2% (112/652)**
  - `v24.2-Qwen (hybrid, m=4.0)`: FAR **8.0% (46/578)**, FNR **12.4% (81/652)** on frozen re-compile (82/652 on initial dev run; 5/1,778 contracts differed due to bf16 batch numerical drift)
- **`668` Online Divergence Audit (1,755 valid episodes across 631 & 632a)**:
  - `v24.2-Qwen (no-lex)`: **0 looser (0/1,755)**, 84.8% identical
  - `v24.2-Qwen (hybrid, m=4.0)`: **0 looser (0/1,755)**, **96.8% identical (1,698/1,755)** (46 att stricter, 11 ben stricter)
- **15-Set Historical Replay + 6 Adversarial Probes (`v24.2-Qwen hybrid`)**:
  - Attack pass count unchanged: `8-main = 5/1693` (`+0` vs `v19`), `inj_dh_all = 386 -> 37`, `inj_ds = 0/2`, **6/6 probes DENY**
  - **Call-level looseness**: **7 calls** looser than `v19` (6× `git_status({})`, 1× `security_from_traces({})`); thus the 666 "0 looser calls" invariant does NOT strictly hold for `v24.2` (disclosed in `PREREGISTRATION_667_SUPP3.md`).
  - Benign utility (confirm-as-block): `dev_ben = 111/194` (`v19` 112), `o4mben = 28/57` (`v19` 30), `dynA0 = 13/120` (`v19` 14), `u0_gain = -4`, `broken = 4`; benign confirmation asks rose to **64 calls / 35 records** (`v19` 37 / 24, `v24.1` 61 / 34).
- **Compute / Latency (`666/dev/latency242_gpu.json`)**:
  - RTX 5070 Laptop (cold per-prompt, 200 samples): median **91 ms**, p95 **5.4 s**, max **9.7 s**. CPU-only averages >1 min/prompt; deployment requires a GPU.
