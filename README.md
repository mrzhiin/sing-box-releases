# sing-box releases

在默认分支手动运行 **Build**。版本号包含 `v`（如 `v1.14.7-reF1nd`），第二个字符必须是数字，其余只接受英文字母、数字、`.` 和 `-`；全长不超过 128 个字符。可选的 `commit_hash` 用于指定上游源码，版本号仍用于命名产物。

- **构建失败**：在该任务的 Summary 查看 Chromium 工具链错误末尾，在日志中查看完整输出。其他平台会继续构建，但只有整个矩阵成功才能发布。临时故障可用 **Re-run failed jobs**；修改工作流后要发起新的 **Build**，重跑旧记录不会使用新代码。
- **发布**：成功的默认分支构建会生成预发布版。确认后在 GitHub 将其转为正式版，即可触发双架构镜像发布。已转正的同名版本不能用 Publish build 覆盖。
- **补发镜像**：在默认分支手动运行 **Publish Docker Images**，输入已有正式版 tag。只有 GitHub 标为 Latest 的版本会更新 `ghcr.io/mrzhiin/sing-box:latest`；其他版本只更新各自标签。镜像发布要求 manifest 有默认分支 Build 的签名证明。

维护时定期更新 `Dockerfile` 中的 distroless **多架构索引** digest。发布保护可在 Linux 上用 `python3 tests/release_policy.py` 离线验证（需要 Bash、jq、Node.js、PyYAML）。
