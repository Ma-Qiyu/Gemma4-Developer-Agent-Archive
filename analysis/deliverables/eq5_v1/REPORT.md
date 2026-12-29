# EQ5 — five-minute finish

- Label: `EQ5 Patchsmith EQ1 five-minute finish` ([description.txt](description.txt)).
- [submission.zip](submission.zip) SHA-256: `82aac9457a0729513062075d58fc59dbfd71f65a89524dce9f6c2397d956e5b2`.
- Direct [EQ1 control](../eq1_v1/submission.zip) SHA-256: `a3ac0b084c330f6005732a08b8dd1c14896319f1016435fe7d58730e1eb1b1ca`.

Both ZIPs passed CRC. The only differences are `evaluation.max_time_minutes` (8 → 5) and the existing stop-exploring instruction (enter the same 75-second finish by 3:45). The finish trigger is prompt guidance, not an external scheduler. The original independent-equivalence check, model, six tools, sampling, and call/turn/command limits are unchanged.

On the pinned offline Linux SDK, the exact archives selected 480 s (EQ1) and 300 s (EQ5) at the SDK, guardian, model and native timer boundaries. In a separate synthetic fixture the first case was cancelled in each arm at an injected 2 s cutoff; both failures were recorded and both second cases continued under their full respective limits. The independent scorer consumed four records. [Generation proof](../../experiments/eq5_20261130/real_runtime/offline.uDqfqFsA/generation.safe.json) · [Scoring proof](../../experiments/eq5_20261130/real_runtime/offline.uDqfqFsA/score.safe.json).

**Real model evaluation pending.** No claim about elapsed time saved, correct repairs retained or lost, or official batch completion. Not recommended for a submission window before true evaluation. See [current status](../../experiments/eq5_20261130/STATUS.md).
