# Experiment index

Scores come from the team's recorded competition feedback. The final private ranking and the two selected entries were never confirmed in the project records. “Unconfirmed” means that a verified submission result is unavailable. A timeout has no numerical score.

## What changed

Each ZIP preserves the four original configuration and prompt files. The version link opens its report or source notes. The reference column points directly to the control package.

| Version | Reference | Intervention | Recorded score | Package |
|---|---|---|---|---|
| [PS8R](../analysis/deliverables/ps8r_v1/REPORT.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Revisit a specific failing check late in a repair. | 0.17 | [ZIP](../analysis/deliverables/ps8r_v1/submission.zip) |
| [BUD1](../analysis/deliverables/bud1_v1/ATTRIBUTION.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Reduce the thinking budget from 4,096 to 2,048. | 0.17 | [ZIP](../analysis/deliverables/bud1_v1/submission.zip) |
| [EQ1](../analysis/deliverables/eq1_v1/report.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Compare equivalent behavior through an independent path. | **0.22** | [ZIP](../analysis/deliverables/eq1_v1/submission.zip) |
| [REL1](../analysis/deliverables/rel1_v1/REPORT.md) | [EQ1](../analysis/deliverables/eq1_v1/submission.zip) | Use a documented relation when no independent implementation is available. | Timeout | [ZIP](../analysis/deliverables/rel1_v1/submission.zip) |
| [EQ5](../analysis/deliverables/eq5_v1/REPORT.md) | [EQ1](../analysis/deliverables/eq1_v1/submission.zip) | Shorten the cap from eight minutes to five and start wrapping up at 3:45. | 0.13 | [ZIP](../analysis/deliverables/eq5_v1/submission.zip) |
| [FAST12](../analysis/deliverables/fast12_v1/ATTRIBUTION.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Switch the root agent to a 12B model. | Timeout | [ZIP](../analysis/deliverables/fast12_v1/submission.zip) |
| [NEIGH1](../analysis/deliverables/neigh1_v1/REPORT.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Look up adjacent callers once when search is ambiguous. | Unconfirmed | [ZIP](../analysis/deliverables/neigh1_v1/submission.zip) |
| [SPAN1](../analysis/deliverables/span1_v1/REPORT.md) | [V7](../analysis/research/2026-11-20/patchsmith_parent/parent.zip) | Replace a long Python function body only if its revision still matches. | Unconfirmed | [ZIP](../analysis/deliverables/span1_v1/submission.zip) |
| [V10E](../analysis/deliverables/v10e_v1/ATTRIBUTION.md) | [V10](../analysis/experiments/final_push_20261119/v10/v10_rebuilt.zip) | Stop after a focused check passes and limit follow-up edits to observed failures. | Unconfirmed | [ZIP](../analysis/deliverables/v10e_v1/submission.zip) |
| [PATH1](../analysis/deliverables/path1_v1/ATTRIBUTION.md) | [V10](../analysis/experiments/final_push_20261119/v10/v10_rebuilt.zip) | Trace one runtime dispatch to disambiguate source locations. | Timeout | [ZIP](../analysis/deliverables/path1_v1/submission.zip) |
| [SPEC1](../analysis/deliverables/spec1_v1/ATTRIBUTION.md) | [V10](../analysis/experiments/final_push_20261119/v10/v10_rebuilt.zip) | Separate fixed requirements from replaceable example values. | Unconfirmed | [ZIP](../analysis/deliverables/spec1_v1/submission.zip) |
| [SET1](../analysis/deliverables/set1_v1/ATTRIBUTION.md) | [V10](../analysis/experiments/final_push_20261119/v10/v10_rebuilt.zip) | Check both edit sites before writing a coupled change. | Unconfirmed | [ZIP](../analysis/deliverables/set1_v1/submission.zip) |
| [MDIFF1](../analysis/deliverables/mdiff1_v1/REPORT.md) | [Mikkel V1](../analysis/research/2026-12-02/mikkel_v1/parent.zip) | Check a unified diff before applying it across files. | Local only | [ZIP](../analysis/deliverables/mdiff1_v1/submission.zip) |

## How the approach evolved

1. **Establish a baseline.** Removing the separate analyzer in the R156 line yielded a recorded score of 0.17. NBD1 added a native tool demonstration and ER1 explored conflict recovery. Both also scored 0.17. The same score need not mean the same tasks were solved.
2. **Compare verification strategies.** PS8R and BUD1 reached 0.17. EQ1 recorded 0.22. On a separate small matched sample EQ1 gained no new solves and lost one relative to V7. The evidence supports keeping the package while leaving the causal question open.
3. **Investigate failure modes.** ADACT1, an adapter-based experiment, recorded 0.18. Its one local comparison was unsolved by both versions. REL1 timed out and EQ5 scored 0.13. There is no completed matched EQ1/EQ5 run to isolate the shorter budget.
4. **Test editing separately.** [MDIFF1 and Mikkel V1](../analysis/experiments/mdiff1_20261202/REAL_EVAL_REPORT.md) each solved the same one of two tasks. Checking the patch first prevented a partial write in a synthetic conflict, but the model comparison found no new solves.

Earlier team results also included P2P and N1 at 0.12 each, NAB1 at 0.13, PACE5R at 0.10, and REF1, END1, VERIFY5, LOC1 and TRY1 at 0.15 each. Early packages and adapter weights are outside this public collection.

## Inspect the evidence

- [EQ1 scenarios](../analysis/experiments/score_pivot_20261121/eq1/validation.json) test an independent counterexample and two cases in which comparison should be skipped.
- [PS8R](../analysis/experiments/daily_reselection_20261120/ps8r/attempt1/result.json) and [SPAN1](../analysis/deliverables/span1_v1/evidence/full_sdk_validation.json) record scripted SDK behavior. These tests do not measure the model's problem-solving ability.
- The [EQ5 builder](../analysis/experiments/eq5_20261130/build.py) and [MDIFF1 builder](../analysis/experiments/mdiff1_20261202/build.py) show exactly how each package was derived. They expect an empty destination. The archived ZIPs already occupy those paths.
- Run `python3 verify.py` at the repository root to compare the [recorded digests](../SHA256SUMS) and ZIP members offline. No account, model, or SDK is required for this check.

## Sources

[Hanif Noer Rofiq’s Patchsmith V7](../analysis/research/2026-11-20/patchsmith_parent/README.md), [flexonafft’s V10](../analysis/experiments/final_push_20261119/v10/ATTRIBUTION.md), and [Mikkel Chávez Petersen’s V1](../analysis/deliverables/mdiff1_v1/ATTRIBUTION.md) are the three reference implementations. Their credits, change notices, and Apache 2.0 license texts accompany the archives.

The original reports retain their publication dates and working assumptions where available. Some refer to local runners and intermediate files that are outside this collection. For later results, use the table above.
