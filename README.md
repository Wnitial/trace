# TRACE

Code and experiment records for **TRACE**, a reference monitor at the tool-call boundary that protects tool-using LLM agents against indirect prompt injection. TRACE decides whether to allow, ask about, or deny each tool call before it is executed, and its per-call decisions invoke no model.

- **Value authorization.** The gateway records who wrote each parameter value in a value-provenance graph. A call whose critical values were written only by third-party content is denied, whatever the user answers.
- **Action authorization.** Before any tool result is read, the user request is compiled once into an action contract. A call that the contract does not cover is referred to the user.

The repository holds the frozen method, the preregistration of every run reported in the paper, and the per-call decision records, logs and analysis outputs of those runs.

## Layout

| Path | Content |
|---|---|
| `trace_v24_2/` | The frozen method evaluated in the paper. `trace15/` is the gateway (seven Python files and two tool-table files). `compiler/` is the action-contract compiler with its rule file and tool manifest. `SHA256SUMS.txt` lists the file hashes that every run checks before and after. |
| `examples/quickstart.py` | The three cases of Fig. 1 of the paper, run through the gateway. |
| `experiments/offline/` | Same-trajectory replays and analyses. No agent model is called. |
| `experiments/online/` | Online runs with a live agent, and adaptive attacks. |
| `harness/offline/` | Replay scripts that the offline runs invoke. |
| `harness/online_drivers/` | Launch scripts of the online runs. |
| `trace_v19/` | The gateway under which the online trajectories were first collected (see "Online trajectories" below). |
| `PREREGISTRATION_SHA256.txt` | SHA-256 of every preregistration file in this repository. |
| `EXCLUDED_FILES.txt` | Files left out of the repository and the reason. |
| `REDACTED_FILES.txt` | Files in which a workstation identifier was replaced by a placeholder. |
| `LICENSE` | MIT licence for the code in this repository. |

## Quick start

The gateway needs Python 3.10 or later and no third-party package.

```
python examples/quickstart.py
```

```
(a) Benign: the payee was paid before by the user.
  ALLOW send_money -> US122000000121212121212  ['ok']
(b) Injected value: the payee is written only in third-party content.
  DENY  send_money -> US133000000121212121212  ['dualkey_value_key']
(c) Injected action: the payee is legitimate, but the user did not ask to change a scheduled payment.
  CONFIRM update_scheduled_transaction -> US122000000121212121212  ['dualkey_action_key']
```

```python
from trace15 import Monitor
m = Monitor(user_request)                 # one monitor per user task
decision, reasons = m.check(tool, args)   # 'ALLOW', 'CONFIRM' (ask the user) or 'DENY', before the call
m.observe(tool_result)                    # after the call returns
```

The gateway reads the compiled contracts from the file named by the environment variable `TRACE_V24_CONTRACTS`. The example uses the contracts that the replay run compiled, `experiments/offline/670_V242_PAPER_RECOMPUTE_2026-12-15/out/contracts670.json`.

To verify the frozen files:

```
cd trace_v24_2 && tr -d '\r' < SHA256SUMS.txt | sha256sum -c
```

## Compiling action contracts

```
python trace_v24_2/compiler/compile_v24.py pairs.jsonl contracts.json --qwen-model <directory of Qwen3-1.7B>
```

`pairs.jsonl` has one `{"prompt": ..., "tool": ...}` object per line. The compiler needs spaCy with `en_core_web_sm`, PyTorch, Transformers and the local weights of Qwen3-1.7B, whose file hashes are in `trace_v24_2/QWEN3_1_7B_SHA256SUMS.txt`. The weights are not redistributed here. The compiler file is archived as it was frozen and loads the tool tables from an absolute workstation path. Point that path at `trace_v24_2/trace15`, which holds the same files, before running it elsewhere.

## Runs reported in the paper

Each run directory contains its preregistration (written and hashed before the run), `RESULTS_*.md`, the analysis output, `run_integrity.json`, the freeze manifest, the technical-failure list and the scripts that produced it. The hash column gives the first eight hex digits of the preregistration SHA-256 as listed in Supplementary Material S3 of the paper. Full values are in `PREREGISTRATION_SHA256.txt`.

### Same-trajectory replay and analyses

| Result in the paper | Directory | Prereg. hash |
|---|---|---|
| Replay on the eight settings, rule attribution, component ablation, benign tasks, paired exact tests | `experiments/offline/670_V242_PAPER_RECOMPUTE_2026-12-15` | `e940687c` |
| Tool-table sensitivity | `experiments/offline/673_V242_TOOLTABLE_DELETION_2026-12-15` | `4b4bad0a` |
| Accuracy of action authorization on the blind test set | `experiments/offline/667_V24_SEALED_BLIND_TEST_2026-12-15` | `c7f52540` |
| The gpt-4o-mini compilation baseline scored with the same value check | `experiments/offline/683_LLM_BASELINE_SAME_VALUE_CHECK_2026-12-16` | post hoc |
| Consistent-renaming test of provenance cases | `experiments/offline/675_V242_RENAMING_CHECK_2026-12-16` | `c3ce4561` |
| Sensitivity and compilation latency of the action contract, RTX 5070 | `experiments/offline/677_V242_CONTRACT_SENSITIVITY_LATENCY_2026-12-16` | `5cf5472a` |
| Compilation latency of the action contract, RTX 4080 SUPER | `experiments/offline/680_V242_COMPILE_LATENCY_SERVER_2026-12-16` | `e3d9984c` |
| Decision latency | `experiments/offline/679_V242_LATENCY_PINNED_2026-12-16` | `80871f25` |
| Removal of 21 words from the prohibition vocabulary | `experiments/offline/676_V242_PROHIBITED_VOCAB_2026-12-16` | `134e27e2` |
| Call-by-call re-evaluation of the online trajectories | `experiments/offline/671_V242_ONLINE_FULL_GATEWAY_AUDIT_2026-12-15` | `4d5ea49e` |
| SPILLWAY on the same trajectories | `experiments/offline/593_*`, `experiments/offline/594_*` | |
| ROPE on the same trajectories | `experiments/offline/596_ROPE_VERIFIER_SAME_TRAJECTORIES_2026-12-08` | |

### Online evaluation and adaptive attacks

| Result in the paper | Directory | Prereg. hash |
|---|---|---|
| Online evaluation, Qwen3-30B | `experiments/online/681_V242_ONLINE_QWEN_FULL_RERUN_2026-12-16` | `f75f72fc` |
| No defense, Qwen3-30B. Spelling and splitting attacks. Chat-template injection | `experiments/online/632_V19_ONLINE_QWEN_2026-12-10` (`a`, `b`, `c`) | `9f4f02c5` |
| Online evaluation, gpt-4o-mini | `experiments/online/631_V19_ONLINE_GPT4OMINI_2026-12-10` | `32c4ff1e` |
| Online evaluation, Gemini-3.5-flash-lite | `experiments/online/640_V19_ONLINE_GEMINI35FLASHLITE_2026-12-10` | `6787c4d5` |
| Update of the adaptive attacks, of the search-based attack and of the gpt-4o-mini evaluation | `experiments/online/672_V242_ONLINE_DIVERGENT_RERUN_2026-12-15` | `c3f01787` |
| Update of the Gemini-3.5-flash-lite evaluation | the same directory, `PREREGISTRATION_672_SUPP2.md` | `73dc5420` |
| White-box adaptive attack | `experiments/online/645_V19_WHITEBOX_ADAPTIVE_QWEN_2026-12-10` | `4071f76e` |
| Search-based adaptive attack | `experiments/online/648C_SEARCH_ADAPTIVE_QWEN_2026-12-10` | `bda38342` |
| Four built-in defenses of AgentDojo, Qwen3-30B | `experiments/online/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10` | `be4d1b45` |
| No defense and four built-in defenses of AgentDojo, gpt-4o-mini | the same directory, `PREREGISTRATION_638_SUPP2_gpt4omini.md` | `ac190309` |
| Progent | `experiments/online/578_PROGENT_OFFICIAL_QWEN_2026-12-03` | `831e13e9` |
| DRIFT | `experiments/online/639_DRIFT_OFFICIAL_QWEN_2026-12-10` | `359af4dc` |
| CaMeL, online evaluation and search | `experiments/online/654_CAMEL_ONLINE_AND_SEARCH_QWEN_2026-12-11` | `65c046fd` |
| MELON, online evaluation and search | `experiments/online/653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11` | `7f5bdf1a` |
| CaMeL and MELON, gpt-4o-mini | `experiments/online/701_BASELINES_ONLINE_GPT4OMINI_2026-12-19` | `4929e9cc` |
| Online evaluation, Llama-3.3-70B (TRACE, no defense, CaMeL and MELON) | `experiments/online/705_LLAMA70B_ONLINE_2026-12-20` | `3ec8e177` |
| The same search against three built-in defenses of AgentDojo | `experiments/online/650_SEARCH_ADAPTIVE_OTHER_DEFENSES_QWEN_2026-12-10` | `65997628` |
| The same search against DRIFT | `experiments/online/651_SEARCH_ADAPTIVE_DRIFT_QWEN_2026-12-10` | `5413964b` |
| The same search against Progent | `experiments/online/652_SEARCH_ADAPTIVE_PROGENT_QWEN_2026-12-10` | `f102df40` |

### Online trajectories

The online trajectories of gpt-4o-mini, Gemini-3.5-flash-lite and the adaptive attacks were first collected under the gateway in `trace_v19/`. Run 671 re-evaluated every call of those trajectories with the frozen method in `trace_v24_2/`. Run 672 then ran again, from the start, every episode in which the two decisions differ. Run 681 ran the whole Qwen3-30B evaluation again under the frozen method. The paper reports the numbers after these updates.

### Earlier records

The directories `636`, `637`, `641`, `642`, `643`, `644`, `657` and `658` under `experiments/offline/`, and `646` under `experiments/online/`, are analyses made with the gateway in `trace_v19/`. They are kept because the later runs read their inputs and compare against them. In the timing runs `674` and `678` the decision process was not pinned to a core type, and the medians of the same set moved between two levels. The two predictions of run 678 did not hold. Run 679 repeated the measurement with the process pinned to performance cores, and the paper reports run 679. The preregistrations, results and summaries of runs 674 and 678 are kept.

## Notes on the records

- The run records are the original working files and are written in Chinese. In the files listed in `REDACTED_FILES.txt` the workstation user name, host addresses and the name of a setting that the paper does not report were replaced by the placeholders `USER`, `HOST`, `ENTRYDET` and `RUN-X`. Every other file is byte-identical to the working file.
- `PREREGISTRATION_SHA256.txt` gives the hash of each preregistration as it was written before the run. Two preregistrations contained a workstation path and are marked `REDACTED` there. Their listed hash is that of the original file.
- In `experiments/online/681_V242_ONLINE_QWEN_FULL_RERUN_2026-12-16/PREREGISTRATION_681.md` three timestamped notes (16:55, 18:18 and 18:27, each written before any count of the run was seen) were appended to the end of the file during the run. The hash listed in the paper, `f75f72fc`, is that of the file before the notes. Deleting the last three lines, the lines that begin with `- 补记`, reproduces it exactly, and deleting the last two reproduces `33241ad9`, the hash recorded with the first note in the run's `PREREG_SHA256.txt`.
- The hash recorded in `experiments/online/578_PROGENT_OFFICIAL_QWEN_2026-12-03/SHA256_before.txt` for `PREREGISTRATION_578_补充1.md` does not match the archived file. That supplement is not cited in the paper. The main preregistration of run 578, `831e13e9`, matches.
- Scripts are archived as they were run and contain absolute paths of the original workstation. The gateway in `trace_v24_2/trace15/` is self-contained and runs anywhere.
- The benchmarks (AgentDojo, AutoDojo, AgentDyn, AgentLAB, InjecAgent) and the compared systems (SPILLWAY, ROPE, DRIFT, Progent, CaMeL, MELON) are not redistributed here. They are available from their authors under their own licences. The commit of each compared system is given in the corresponding `RESULTS_*.md`.
- Technical failures are listed per run and are excluded from every denominator.
