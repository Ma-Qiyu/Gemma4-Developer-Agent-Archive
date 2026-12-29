# PS8R｜Patchsmith 有据续修

**精确候选：**[submission.zip](<submission.zip>)，6,850 bytes，SHA-256 `26980cb0b24c8c661ae228b1697c1ffc011f6abd60e888f6fc3d82ae3592203c`。

**可复制英文 description：**

```text
PS8R Patchsmith V7 evidence-guided late repair
```

**父本对照：**[Patchsmith V7 parent.zip](<../../research/2026-11-20/patchsmith_parent/parent.zip>)，SHA-256 `e07535bdf469e399c80f0c7d846b55fcd763186760f0ac5072aa4ee61a8277c5`。父本由该公开版本的四个字面文件和 ZIP 元数据静态重建，与公开 SHA 一致；未从平台取回计分时实际 ZIP。来源、完整许可证和修改说明见 [ATTRIBUTION.md](<ATTRIBUTION.md>)、[NOTICE](<NOTICE>) 和 [LICENSE-APACHE-2.0.txt](<LICENSE-APACHE-2.0.txt>)。

候选只修改 `prompts/system.md` 的停止规则段，完整差异见 [prompt.diff](<prompt.diff>)。`agent.yaml`、`configs/sampling.yaml`、`eval_config.yaml` 与父本逐字节一致；两个 ZIP 均为四个成员、CRC 检查通过，逐成员 SHA 和 CRC 见 [manifest.json](<manifest.json>)。模型 `gemma-4-31b-it-qat-w4a16-ct`、六个原生工具、temperature 0.2、top-p 0.95、thinking 4096、output 8192、8 分钟、28 次付费调用、80 turns 与单条命令 60 秒设置保持不变。

四分钟后，已有生产修改和可复现的具体聚焦检查失败、但修正位置不确定时，可沿失败断言或异常向相关调用者/实现读取一次；先检查预算，须至少剩 5 次付费调用，且完成该读取后仍能保留 75 秒收尾。若读取取得定位修复的新证据且预算允许，只修一次并在最终版本重新运行编译和同一聚焦检查；否则保留已有修改并如实报告。没有具体失败时，原来的停止规则仍适用。收益假设是挽回差一步的修复，风险是读取占用最终验证时间。

## 已执行的离线复评

[结果记录](<../../experiments/daily_reselection_20261120/ps8r/attempt1/result.json>)绑定上述候选 SHA：在 macOS `sandbox-exec` 下禁止网络、只允许写入专用实验目录，socket 禁网验证通过。使用 `adk-submission 0.2.13`、`swegemma 0.2.11`、`google-adk 1.36.1`，通过真实 SDK 装载 ZIP 逐字节核对的目录、校验 schema 与配置，再经 ADK Runner 使用原生工具运行合成的普通算术示例。耗时约 10.4 秒，真实模型调用 0、真实任务 0。

七个场景的**脚本与 SDK 集成断言均通过**：

| 场景 | 实际 SDK 工具动作和聚焦检查结果 |
|---|---|
| 四分钟后无失败 | 现有正确修改检查通过，未定向读取，审查后结束。 |
| 例外触发、新证据 | 同一聚焦断言连续失败两次；模拟 245 秒、查询预算、读取一次关联实现；再修一次，最终版本的编译和同一检查通过。 |
| 一次读取无新证据 | 同一断言失败两次，读取一次后不再查找、不再修；保留已有修改和检查失败结果。 |
| 调用预算边界 | 注入剩余 5 次时读取后剩 4 次，完成一次修正、最终检查和 diff 审查；注入剩余 4 次时跳过读取，保留已有失败结果。 |
| 时间预算边界 | 注入剩余约 73 秒时跳过读取，保留已有失败结果。 |
| 无生产修改 | 聚焦断言失败但没有生产修改时不触发读取；脚本提交空 diff，实际检查仍失败。 |

这些动作由脚本预先安排，并依据真实工具返回值断言；245/407 秒与 5/4 调用余量通过调整测试上下文模拟，并非等待实际时间或消耗真实调用。脚本结果证明包可装载、工具与相关预算状态能支持这些预期路径；不能证明真实模型会遵循条件、严格保留预算或得到更高解题率。真实模型采用、真实题收益、排名/正式成绩和平台提交受理均未知；本次未用 GPU、远程推理、正式提交或查分。

## 复现

在仓库根目录执行，使用本机已有虚拟环境和 SDK 源，结果写入新建的 `attempt2`；若已存在则换用新的 `attemptN`：

```sh
env PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 \
  TMPDIR="$PWD/analysis/experiments/daily_reselection_20261120/ps8r/tmp" \
  XDG_CACHE_HOME="$PWD/analysis/experiments/daily_reselection_20261120/ps8r/tmp" \
  sandbox-exec -f analysis/experiments/daily_reselection_20261120/ps8r/offline.sb \
  analysis/experiments/round113/on_public_dev_baseline/cpu_scoring/local_venv/bin/python \
  analysis/experiments/daily_reselection_20261120/ps8r/validate.py attempt2
```

构建入口及精确父包核验、隔离策略、合成测试在[实验目录](<../../experiments/daily_reselection_20261120/ps8r/>)；脚本仅创建新结果目录，不覆盖已有尝试。
