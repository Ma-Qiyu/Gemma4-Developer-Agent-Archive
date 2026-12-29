# MDIFF1｜基本验收

[submission.zip](submission.zip) · [description.txt](description.txt) · [来源和许可](ATTRIBUTION.md)

- 标签：`MDIFF1 Mikkel V1 checked diff editor`
- SHA-256：`b78a5d9ae2e560fa3fe8e8c893263262a62fc174367cc9fe3031db9f93be25d1`
- 唯一对照：精确 Mikkel V1，`2b1800da6493a085bbd5a4b37aa2529dbcb9148dce74deae80d6b0274980883e`。作者的公开 0.22 不是本队配对成绩。

仅改 `agent.yaml` 和 `prompts/system.md`：取消 `edit_file` 注册；已有生产文件用一个小 unified diff，在同一 `run_command` 先 `git apply --check`，通过后应用同一文件；`write_file` 仅用于确需新建的生产文件。31B、采样、8 分钟／40 调用／80 轮及命令上限保持原样。

[断网 Linux SDK 检查](../../experiments/mdiff1_20261202/interface.safe.json)从本精确 ZIP 编译代理，经实际沙箱执行候选提示中的命令。模型请求显示八个预期工具，无 `edit_file`；两处匹配写 2 个文件，第二处冲突写 0 个文件，工作树保持尝试前状态。两场景均确认 Git 索引、HEAD 未变。脚本模型不算真实生成，不主张该方式在并发写入或任意故障下具备事务保证。

**真实配对已验收：**[两题终报](../../experiments/mdiff1_20261202/REAL_EVAL_REPORT.md)。精确工件一致；Mikkel V1 和 MDIFF1 均解出 1/2，未新增、未丢失，合计仅省 0.403 秒。不建议占用人工窗口；未正式提交。
