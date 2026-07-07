# 转 Public 前强制检查清单

> 来源：`AIE101_Repo_Setup_Spec.md` §7（本仓库安全性最高的部分）。
> 本文档是**将来真正执行「private → public」时的对照清单**，不是执行完就丢弃的临时笔记（spec §8.6 要求长期留存在 `docs/`）。

## 先讲清楚一个致命误解

**把仓库从 private 改成 public，不会清除或过滤任何历史提交。** 转 public 的那一刻，从第一次 commit 到最新一次 commit 的**完整历史**——包括所有曾被「删除」过的内容——全部对外可见。

如果 private 阶段有任何一次疏忽把密钥 / 内部讨论 / 未公开的个人信息提交了进去，**即使后来立刻删除，转 public 后依然能被任何人用 `git log` 或克隆后翻历史挖出来。** 删除只让最新版本看不到，历史里查得到。

## 铁律

- **转 public 是用户本人亲自按下的开关，Claude Code / 任何 agent 不得代按，也不得提前或推迟这个决定。**
- 下列每一项都必须逐条确认完成，**一条都不能跳过**，不能凭「应该没问题」代替用户勾选。

---

## 清单

### 1. 全历史密钥扫描

- [ ] 用 `gitleaks`（或 `truffleHog`）对**整个 git 历史**跑扫描，不是只看当前文件状态。
  ```bash
  # 全历史扫描（在仓库根目录）
  gitleaks detect --source . --log-opts="--all" --verbose
  ```
- [ ] 确认没有任何 API 密钥 / token / 密码曾出现在任何一次 commit 里。
- [ ] 结果留档（截图或输出）。

> 现状：本仓库已装本地 **gitleaks pre-commit hook**（`.git/hooks/pre-commit`，不在版本库里，fresh clone 后需 `brew install gitleaks` 重装）。它拦的是**新提交**；转 public 前仍必须再跑一次**全历史**扫描，两者不能互相替代。

### 2. 若历史中确实存在过密钥（发现才执行）

不能只「删文件再 commit 一次」了事，必须三步全做：

- [ ] **立刻吊销 / 轮换**该密钥——去对应服务后台重新生成、作废旧的。一旦进过 git 历史就必须视为已泄露，不管仓库是否已转 public。
- [ ] 用 `git filter-repo`（比 `git filter-branch` 更现代、更推荐）从历史里彻底清除包含密钥的提交，重写 commit 历史。
- [ ] 重写历史后 **force push**；若有其他协作者 / 克隆过本仓库，通知对方**重新克隆**（不能简单 `pull`）。

> 现状：站点当前**不需要任何运行时密钥**，`.env.example` 是空模板。这一项目前预期为 N/A，但仍须以第 1 步的实际扫描结果为准。

### 3. 人工过一遍 commit 信息与文件内容

- [ ] 检查有没有不适合公开的内容：内部讨论里提到的**他人姓名**、还没准备好公开的**选题构思**、与个人身份或其他私人事务相关、却混进这个技术仓库的笔记。
- [ ] 特别核对**本地 gitignored 的规划文档**是否从未被误提交过：`AIE101_Repo_Setup_Spec.md`、`IMPLEMENTATION_PLAN.md`、顶层 `design-system/`（源文件）。
  ```bash
  # 确认这些从未进过历史（应无输出）
  git log --all --oneline -- AIE101_Repo_Setup_Spec.md IMPLEMENTATION_PLAN.md
  ```

### 4. 重写 README

- [ ] 把 `README.md` 从「能跑起来就行」的开发笔记式写法，重写成对外部访问者（目标读者：技术圈开发者）友好的完整版本：项目是什么、技术栈是什么、是否说明这是个人专栏项目而非公司项目。
- [ ] 记住策略定位：**公开仓库 = 可信度证明**，README 值得认真写，不是形式主义。

### 5. 确认 LICENSE

- [ ] 决定要不要加开源许可证、加哪种。
  - MIT / Apache-2.0：偏开放，允许他人自由复用代码 / 内容。
  - **不加 LICENSE**：GitHub 默认规则 = 保留全部版权，别人不能随意复制使用。这是合法且常见的选择，公开仓库**不必**开源。
- [ ] 内容（文章正文）与代码的授权可以分开考虑（例如代码 MIT、文章 CC BY-NC-ND）。

> 现状：按 spec §2，private 阶段**不加 LICENSE**，留到此刻决定。

### 6. 核查 `.gitignore` 排除项是否曾被提交过

- [ ] `.gitignore` 只对**未来的提交**生效。若某个本该被忽略的文件在写规则**之前**就已 commit 进历史，加规则不会把它从历史移除。
  ```bash
  # 逐条核查关键忽略项是否曾进过历史（理想为空）
  git log --all --oneline -- '.env' '.env.local' '.env.*.local'
  git log --all --oneline -- '*standalone*.html' '*_batch*'
  ```
- [ ] 若发现，按第 2 步用 `git filter-repo` 单独清理。

### 7. GitHub 端防护（转 public 时开启）

- [ ] 在 Settings → Code security 开启 **Secret Scanning** 与 **Push Protection**。
- [ ] 转 public 后，本地 gitleaks hook 的角色由 GitHub 原生 Push Protection 接管（本地 hook 可保留作双保险）。

> 现状：这两项在**免费 private 仓库**上不可用（返回 422），故 private 阶段用本地 gitleaks hook 顶替。转 public 后 GitHub 免费层即提供这两项，届时开启。

### 8. 最后一步——用户亲自确认

- [ ] 以上全部完成后，**由用户本人亲自确认「可以转 public 了」**。
- [ ] Claude Code / agent **不能替用户按这个开关**。历史永久公开、无法完全撤回，后果足够重大，必须是用户主动、清醒的决定，而不是自动化流程走到某步顺手执行。

---

## 一次性快速核查脚本（辅助，不替代逐项人工确认）

```bash
#!/usr/bin/env bash
# 转 public 前快速自检；任何一项有输出都需人工介入
set -uo pipefail
echo "== 1. gitleaks 全历史 =="
gitleaks detect --source . --log-opts="--all" --redact || echo "!! 发现疑似密钥，见上 !!"
echo "== 3/6. 敏感/应忽略文件是否进过历史（应全空）=="
git log --all --oneline -- AIE101_Repo_Setup_Spec.md IMPLEMENTATION_PLAN.md \
  '.env' '.env.local' '.env.*.local' '*standalone*.html' '*_batch*'
echo "== 完成自检。第 4/5/7/8 步仍需人工 + 用户确认 =="
```
