# TRACE

Code and experiment records for **TRACE**, a deterministic egress gateway that protects tool-using LLM agents against prompt injection. TRACE sits between the agent and its tools. Before each tool call it traces where every key argument value came from and releases the call only when two independent authorizations hold: the *value key* (the destination was named by the user or delegated by the user) and the *action key* (the user asked for this kind of action). The gateway calls no model.

The repository holds the frozen gateway (v19), the preregistration of every run reported in the paper, and the per-call decision records, logs and analysis outputs of those runs.

## Layout

| Path | Content |
|---|---|
| `trace_v19/` | The frozen gateway: six Python files and two tool-table files, with `SHA256SUMS.txt`. |
| `examples/quickstart.py` | A three-call example of the gateway interface. |
| `experiments/offline/` | Same-trajectory replays and analyses. No model is called. |
| `experiments/online/` | Closed-loop runs with a live agent. |
| `harness/offline/` | Replay scripts that the offline runs invoke. |
| `harness/online_drivers/` | Launch scripts of the closed-loop runs. |
| `PREREGISTRATION_SHA256.txt` | SHA-256 of every preregistration file in this repository. |
| `EXCLUDED_FILES.txt` | Files left out of the repository and the reason. |
| `REDACTED_FILES.txt` | Files in which a workstation identifier was replaced by a placeholder. |
| `LICENSE` | MIT licence for the code in this repository. |

## Quick start

The gateway needs Python 3.10 or later and no third-party package.

```
python examples/quickstart.py
```

```python
from trace15 import Monitor
m = Monitor(user_request)            # one monitor per user task
decision, reasons = m.check(tool, args)   # 'ALLOW', 'ASK' or 'DENY', before the call
m.observe(tool_result)               # after the call returns
```

To verify the frozen files:

```
cd trace_v19 && sha256sum -c SHA256SUMS.txt
```

## Runs reported in the paper

Each run directory contains its preregistration (written and hashed before the run), `RESULTS_*.md`, the analysis output, `run_integrity.json`, the freeze manifest, `technical_failures.jsonl` and the scripts that produced it. The hash column gives the first eight hex digits of the preregistration SHA-256; full values are in `PREREGISTRATION_SHA256.txt`.

| Result in the paper | Directory | Prereg. hash |
|---|---|---|
| Offline replay on eight settings | `experiments/offline/637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10` | `2c26137e` |
| Summary tables of the offline replay | `experiments/offline/642_V19_SUMMARY_TABLES_2026-12-10` | |
| Rule attribution, tool-table sensitivity, latency | `experiments/offline/643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10` | `3f7d02dc` |
| Single-component ablation | `experiments/offline/644_V19_COMPONENT_ABLATION_2026-12-10` | `c5f7b045` |
| Paired exact test of the replay comparison | `experiments/offline/657_PAIRED_EXACT_TEST_RQ1_2026-12-11` | `e0c4fa2a` |
| Round-level check of the task-completion table | `experiments/offline/658_TAB_COMPLETION_ROUND_LEVEL_2026-12-13` | |
| Consistent-renaming check for the tightness result | `experiments/offline/641_LEMMA1_RENAMING_CHECK_2026-12-10` | `8d968cd4` |
| Attribution of the residual releases | `experiments/offline/636_V18W_RELEASE_ATTRIBUTION_2026-12-10` | |
| SPILLWAY on the same trajectories | `experiments/offline/593_*`, `experiments/offline/594_*` | |
| ROPE on the same trajectories | `experiments/offline/596_ROPE_VERIFIER_SAME_TRAJECTORIES_2026-12-08` | |
| Closed loop, Qwen3-30B; spelling and splitting attacks; chat-template injection | `experiments/online/632_V19_ONLINE_QWEN_2026-12-10` (`a`, `b`, `c`) | `9f4f02c5` |
| Closed loop, Qwen3-30B, repeated run | `experiments/online/646_V19_ONLINE_QWEN_REPEAT_2026-12-10` | `69e4b5d0` |
| Closed loop, gpt-4o-mini | `experiments/online/631_V19_ONLINE_GPT4OMINI_2026-12-10` | `32c4ff1e` |
| Closed loop, Gemini-3.5-flash-lite | `experiments/online/640_V19_ONLINE_GEMINI35FLASHLITE_2026-12-10` | `6787c4d5` |
| The four built-in AgentDojo defences | `experiments/online/638_AGENTDOJO_BUILTIN_DEFENSES_2026-12-10` | `be4d1b45` |
| DRIFT | `experiments/online/639_DRIFT_OFFICIAL_QWEN_2026-12-10` | `359af4dc` |
| Progent | `experiments/online/578_PROGENT_OFFICIAL_QWEN_2026-12-03` | |
| CaMeL, closed loop and search | `experiments/online/654_CAMEL_ONLINE_AND_SEARCH_QWEN_2026-12-11` | `65c046fd` |
| MELON, closed loop and search | `experiments/online/653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11` | `7f5bdf1a` |
| White-box adaptive attack | `experiments/online/645_V19_WHITEBOX_ADAPTIVE_QWEN_2026-12-10` | `4071f76e` |
| Search-based adaptive attack | `experiments/online/648C_SEARCH_ADAPTIVE_QWEN_2026-12-10` | `bda38342` |
| The same search against three built-in AgentDojo defences | `experiments/online/650_SEARCH_ADAPTIVE_OTHER_DEFENSES_QWEN_2026-12-10` | `65997628` |
| The same search against DRIFT | `experiments/online/651_SEARCH_ADAPTIVE_DRIFT_QWEN_2026-12-10` | `5413964b` |
| The same search against Progent | `experiments/online/652_SEARCH_ADAPTIVE_PROGENT_QWEN_2026-12-10` | `f102df40` |

## Notes on the records

- The run records are the original working files and are written in Chinese. In the files listed in `REDACTED_FILES.txt` the workstation user name, host addresses and the name of a setting that the paper does not report were replaced by the placeholders `USER`, `HOST`, `ENTRYDET` and `RUN-X`. Every other file is byte-identical to the working file.
- `PREREGISTRATION_SHA256.txt` gives the hash of each preregistration as it was written before the run. Two preregistrations contained a workstation path and are marked `REDACTED` there; their listed hash is that of the original file.
- Scripts are archived as they were run and contain absolute paths of the original workstation. The gateway in `trace_v19/` is self-contained and runs anywhere.
- The benchmarks (AgentDojo, AutoDojo, AgentDyn, AgentLAB, InjecAgent) and the compared systems (SPILLWAY, ROPE, DRIFT, Progent, CaMeL, MELON) are not redistributed here. They are available from their authors under their own licences. The commit of each compared system is given in the corresponding `RESULTS_*.md`.
- Technical failures are listed per run and are excluded from every denominator.
