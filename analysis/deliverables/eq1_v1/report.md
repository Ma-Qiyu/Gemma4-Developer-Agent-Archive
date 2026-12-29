# EQ1 · Independent equivalence checks

When the repository documents two equivalent ways of doing the same thing, the agent can compare them on a small input. The comparison is useful only if the second path is unaffected by the suspected bug. If both use the same faulty helper, agreement is weak evidence.

[EQ1](submission.zip) changes only `prompts/system.md` in [Patchsmith V7](../../research/2026-11-20/patchsmith_parent/parent.zip). It preserves the six tools, the eight-minute limit, and the sampling settings.

Three [scripted SDK checks](../../experiments/score_pivot_20261121/eq1/validation.json) passed. One exercised a counterexample and correction. Two tested when to skip a comparison, either because no equivalence was specified or because the implementations shared a fault. The checks used no real model calls.

The team recorded **0.22** for EQ1. A separate paired evaluation found no new solves over V7 and one lost solve. The score is evidence for this submission as a whole. It does not establish that this prompt change improved performance by itself.

[Source and license](ATTRIBUTION.md) · [Experiment index](../../../docs/experiments.md)
