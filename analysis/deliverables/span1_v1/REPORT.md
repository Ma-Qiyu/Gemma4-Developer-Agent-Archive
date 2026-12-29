# SPAN1 — Patchsmith V7 revision-bound symbol-body rewrite

## Package

- [submission.zip](submission.zip), SHA-256 `abc1bbe8dfdc90c68a9850bf58bd02391d2f5834043c508699673bb53a77f4cf`.
- Pinned parent SHA-256 `e07535bdf469e399c80f0c7d846b55fcd763186760f0ac5072aa4ee61a8277c5`; only `prompts/system.md` changes.
- Exact four-member set matches the parent. Non-prompt members are byte-identical. Deterministic reconstruction using parent ZIP metadata, ZIP integrity, prompt-to-script correspondence and the exact current ZIP full Runner passed.
- Model config remains `gemma-4-31b-it-qat-w4a16-ct`; six native tools, sampling, and limits (8 minutes, 28 calls, 80 turns) are unchanged.

## Mechanism

For a complete decorated Python function already returned by `read_file`, the prompt retains native `edit_file` below 2,404 source characters. At or above that conservative measured gate, it uses a prior-revision-bound `run_command` workflow: a read command resolves exactly one qualified AST symbol, normalizes the decorated source to LF, and returns its SHA-256; a write command accepts only the relative path, qualified symbol, prior digest, and replacement body. It rejects ambiguous symbols, stale revisions, absolute/traversal paths and single-line suites before writing; replaces only the function body; compiles before an atomic replacement; and preserves surrounding code. Short edits keep the native `edit_file` route.

## Measured serialized tool cost

The offline evaluator serializes the actual pinned-SDK `google.genai` `FunctionCall` and `FunctionResponse` objects as compact JSON and counts their characters. Both workflows include the initial `read_file`; the revision-bound workflow also includes its command boilerplate and tool responses. No real model request was made. These counts cover tool-call/response payloads, not model system/context tokens or provider transport overhead.

| Decorated source chars | Revision-bound route chars | `read_file` + `edit_file` chars | Saved by revision-bound route |
|---:|---:|---:|---:|
| 101 | 3,475 | 1,349 | -2,126 |
| 388 | 4,055 | 2,222 | -1,833 |
| 676 | 4,639 | 3,102 | -1,537 |
| 1,252 | 5,807 | 4,862 | -945 |
| 1,828 | 6,975 | 6,622 | -353 |
| 2,404 | 8,143 | 8,382 | 239 |
| 3,124 | 9,603 | 10,582 | 979 |

Thus the prior 2,000-character gate was not supported by the measured bracket: the 1,828-character profile lost 353 characters, while the first tested profitable profile was 2,404 characters, saving 239. The prompt uses 2,404 as a conservative first-tested-profitable cutoff. This is a synthetic fixture measurement; source shapes differ, so the size gate is not a guarantee of savings for every real function.

## Full SDK verification

The exact current ZIP passed through the pinned `swegemma 0.2.11` SDK sources and installed ADK Runner in restored offline image ID `54da5a6e11ce0f3d79292b35fbd3a68ca77e86cb8101946012cf9acc7e4803f1`, with `--network none`; SDK, runtime, package and parent mounts were read-only. Scripted actions, not real model calls, exercised:

- Long rewrite after `read_file` sizing and revision-token read: submitted a 3,431-byte patch; independent `git apply` replay and focused behavior assertions passed; unrelated code remained unchanged.
- Stale target body after the sizing/read phase: revision mismatch rejected without a write.
- Duplicate qualified symbol: ambiguity rejected without a write.
- Short edit: native `edit_file`, focused behavior, and `submit_patch` passed.

Evidence files: [full_sdk_validation.json](evidence/full_sdk_validation.json), [cost_measurement.json](evidence/cost_measurement.json), and [package_validation.json](evidence/package_validation.json). The verification sources are [validate.py](validate.py) and [verify_full_sdk.py](verify_full_sdk.py). Real-model calls: zero. Real-model adoption, task quality, production savings and score effect remain unmeasured.

Reproduce from `analysis/experiments/breakthrough_20261122/span1` using the restored image ID and the network-none, read-only input mounts described in the task handoff; the final exact package hash is recorded in `full_sdk_validation.json`.
