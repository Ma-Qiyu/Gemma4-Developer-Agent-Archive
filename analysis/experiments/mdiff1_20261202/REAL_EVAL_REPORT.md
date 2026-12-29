# MDIFF1 and Mikkel V1

Two tasks were evaluated with both packages. Each run was scored independently. Both variants solved the same one of the two tasks, with no gains or losses. MDIFF1 saved 0.403 seconds in aggregate. This sample offered little reason to submit MDIFF1 for an official score.

The [offline test](interface.safe.json) separately checks the mechanics of the edit. Both files changed in the matching case. No file changed when the second hunk conflicted. That check used scripted actions and made zero model calls.

[Submission](../../deliverables/mdiff1_v1/submission.zip) · [Reference](../../research/2026-12-02/mikkel_v1/parent.zip)
