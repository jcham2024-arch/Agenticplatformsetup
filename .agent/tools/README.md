# tools/ — Python stdlib runtime (spec 15)

Python 3.11+ **stdlib only** — zero pip, zero network. Everything here runs under
the current harness once shell is available; until then files are
AUTHORED-NOT-RUN (verification.md; constitution rule 5).

| File | Role | Phase |
|---|---|---|
| `router.py` | cascade: rules → keyword classifier → FUZZY; typed RouteDecision; 0 LLM | P4′ |
| `hydrator.py` | deterministic envelope assembly; ceiling enforcement; refuses requests without a RouteDecision | P4′ |
| `rebuild.py` | ledger → state rebuild + diff-log replay | P6-alt |
| `loop_detector.py` | 4 signals every turn | P6-alt |
| `build_wiki.py` | manifest-driven HTML wiki + llms.txt | P5′ |
| `sidecars.py` | sidecar sync + `--check` | P5′ |
| `verify.py` | full acceptance script (PLAN-2 §6) | P6-alt |

`bootstrap.py` lives at `.agent/bootstrap.py` (drop-in entry, P6-alt).
