# Gemma 4 Developer Agent

This repo collects our experiments for Kaggle’s [Gemma 4 Developer Agent competition](https://www.kaggle.com/competitions/gemma-4-developer-agent/overview/evaluation). The agent had 12 hours in total to fix bugs and implement feature requests across Python projects. Each patch had to pass the validation tests for its issue.

We tried [tracing function calls](analysis/deliverables/path1_v1) to find the code behind a bug. When two functions were meant to behave the same way, we asked Gemma to [compare their outputs](analysis/deliverables/eq1_v1) to check its fix. We also [cut the time limit per issue](analysis/deliverables/eq5_v1) from eight minutes to five to leave more time for later tasks.
