# Hot100 ACM

<img src="https://raw.githubusercontent.com/lovits/hot100-acm/main/vscode-extension/resources/hot100-acm.png" width="96" height="96" alt="Hot100 ACM Logo">

[![MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/lovits/hot100-acm/blob/main/vscode-extension/LICENSE)
[![Marketplace](https://img.shields.io/badge/VS_Code-Marketplace-007ACC)](https://marketplace.visualstudio.com/items?itemName=lovits.hot100-practice)
[![GitHub](https://img.shields.io/badge/source-GitHub-181717)](https://github.com/lovits/hot100-acm)

在 VS Code 中浏览、编写和测试 Hot100 算法题，安排每日练习与间隔复习。

## 安装与开始

在扩展市场搜索 **Hot100 ACM**，选择发布者 **lovits**，或执行下面的命令。

```bash
code --install-extension lovits.hot100-practice
```

也可以告诉 IDE 助手「请在当前 VS Code 安装 lovits.hot100-practice，并确认安装版本」。

在 VS Code 中打开保存代码的文件夹，从 Hot100 ACM 侧栏选题、选语言。点击题面上方的模式名称，在 ACM 和核心代码之间切换。

![Hot100 ACM 刷题界面](https://raw.githubusercontent.com/lovits/hot100-acm/main/docs/images/vscode-extension.png)

## 运行和提交

| 操作 | ACM 模式 | 核心代码模式 | 计入完成 |
| --- | --- | --- | --- |
| 测试当前或全部 Case | 本机运行 | 力扣在线测试，需登录 | 否 |
| 本机运行并评测 | 题库完整用例 | Python、C++、C 本机完整评测 | 全部通过 |
| 提交代码 | 本机完整评测 | 登录后正式提交力扣 | 本机全部通过或官网 Accepted |

**ACM 双模板**　「有输入」提供读入代码，Python 和 C++ 按题目生成，其余语言提供通用输入入口。「无输入」提供基本骨架，输入和输出都由你写。原稿在 leetcode/acm/，无输入草稿在 leetcode/acm/blank/，两者共享测试用例。

**测试用例**　打开 Hot100 测试，点 ＋ 新建 Case。ACM 填多行标准输入，填写期望输出后可判断对错，留空时只查看实际输出。核心代码按参数填写 JSON，数组用方括号，字符串用双引号。

**本机评测**　在题目代码文件中运行「Hot100 ACM: 本机运行并评测」，插件会保存代码，使用本机工具链执行题库内置的全部用例。ACM 支持 14 种语言，核心代码本机评测支持 Python、C++ 和 C。

**力扣测试与提交**　在命令面板执行「LeetCode: 登录」。核心代码模式下，测试面板把代码和用例发给力扣试跑。只有手动执行「提交代码」才会在力扣生成正式提交。ACM 模式下，提交键执行本机完整评测。

**完成判定**　面板中的「测试」和「运行全部用例」用于调试。题库完整评测全部通过，或力扣正式提交获得 Accepted，题目才会打勾。两种模式共用进度，同题同日只记一次。

以「两数之和」为例，ACM 模式下在一个 Case 中输入以下三行，期望输出填 `0 1`。

```text
4
2 7 11 15
9
```

核心代码模式下分别填 `nums = [2,7,11,15]` 和 `target = 9`，输入框内只填等号右边的值。

## 快捷键

先把光标放在 leetcode 目录下的题目代码里。Mac 按 Cmd + Shift + P，Windows / Linux 按 Ctrl + Shift + P，输入 Hot100 ACM 或 LeetCode 可以查找命令。

| 操作 | macOS | Windows / Linux |
| --- | --- | --- |
| 打开测试面板，点 ＋ 添加用例 | `Cmd + Option + U` | `Ctrl + Alt + U` |
| 测试当前 Case | `Cmd + Option + T` | `Ctrl + Alt + T` |
| 运行面板里的全部 Case | `Cmd + Option + Shift + T` | `Ctrl + Alt + Shift + T` |
| 本机评测题库全部用例，通过后打勾 | `Cmd + Option + Enter` | `Ctrl + Alt + Enter` |
| ACM 本机完整评测，核心代码正式提交力扣 | `Cmd + Option + S` | `Ctrl + Alt + S` |
| 下一题 | `Cmd + Option + →` | `Ctrl + Alt + →` |
| 按题号、标题或分类搜索 | `Cmd + Option + F` | `Ctrl + Alt + F` |
| 打开每日一题 | `Cmd + Option + D` | `Ctrl + Alt + D` |
| 随机抽题 | `Cmd + Option + R` | `Ctrl + Alt + R` |
| 复习错题，优先到期题 | `Cmd + Option + W` | `Ctrl + Alt + W` |
| 打开本题笔记 | `Cmd + Option + N` | `Ctrl + Alt + N` |
| 收藏或取消收藏 | `Cmd + Option + L` | `Ctrl + Alt + L` |

## 复习与题库

**学习计划**　从「刷题统计 → 复习计划」打开月历，点击「明」查看明天到期和今天可能顺延的题。每日复习按原到期日排序，超额和未完成的继续排队。可调整新题目标、复习上限和间隔。手动勾选只记复习，重置计划保留题库通过状态、代码、笔记和收藏。

**题库与笔记**　已收录 **LeetCode Hot 100** 与 **CodeTop 100** 双榜去重共 133 题（重合 67 题，其中「补充题4·手撕快排」映射至 `912`，「剑指 Offer 22」映射至 `LCR 140` / `100294`）。支持按题单（Hot 100 / CodeTop 100 / 双榜重合）、热度标签（🔥 必刷爆热 / 🌡️ 近期高频 / 📈 本周飙升 / 📌 常考 / ❄️ 低频）、专题、算法标签、公司、难度和完成状态组合筛选，也可只看待复习题。支持高频排序、本周飙升排序、查看题解和提示、收藏题目、编写 Markdown 笔记、查看力扣提交历史。

**每周 CodeTop 频次**　从侧栏点击「每周 CodeTop 频次」或执行命令 `Hot100 ACM: 查看每周 CodeTop 频次`，查看本周上升题目、各公司考察次数与最近考察日期，支持点击直达题目。插件默认每 7 天自动检查 GitHub Actions 产出的每周快照（可在设置中调整 `hot100Pro.codetopAutoSync` / `codetopSyncIntervalDays`），也支持一键直连 CodeTop 接口实时刷新。

**热度标签判定标准**　基础热度四档按 CodeTop 全局频次与 45 天活跃度互斥判定，「📈 本周飙升」为叠加趋势标；按公司筛选时次数显示对应公司频次，热度档位仍基于全局频次：

| 标签 | 判定标准 | 含义 |
| --- | --- | --- |
| 🔥 必刷爆热 | CodeTop 总考察次数 ≥ 300 次，或总频次排名前 20 | 面试最高频核心母题，优先掌握 |
| 🌡️ 近期高频 | 总考察次数 ≥ 120 次；或总考察 ≥ 80 次且最近 45 天内被考过 | 近阶段大厂高频出现，建议重点刷 |
| 📌 常考 | 总考察次数 40 ～ 119 次（未达到近期高频条件） | 常见面试题，巩固专题时覆盖 |
| ❄️ 低频 | 总考察次数 < 40 次 | 出现频次较低，按专题查漏补缺 |
| 📈 本周飙升 | 相对上一周快照，本周新增考察次数 ≥ 3 次（可与其他热度叠加） | 近期热度上升明显，面试风向标 |

## 本机环境

ACM 支持 Python、C++、C、Java、Go、JavaScript、TypeScript、Rust、Ruby、PHP、Swift、Kotlin、Scala 和 C#。安装选用语言的编译器或解释器，并确保 VS Code 可以从 PATH 找到它。Java 需要 JDK，建议使用 UTF-8。C++ 模板带有兼容头文件和快速输入输出配置。

## 数据与反馈

题目参考 [力扣 Hot100](https://leetcode.cn/studyplan/top-100-liked/)，高频与企业考察次数及 CodeTop 100 榜单来自 [CodeTop](https://codetop.cc/)。随包附带快照（可每 7 天自动检查 GitHub 周快照或手动直连刷新），非强依赖实时网络。

## 链接

- [项目仓库](https://github.com/lovits/hot100-acm)
- [插件主页](https://github.com/lovits/hot100-acm/tree/main/vscode-extension)
- [问题反馈](https://github.com/lovits/hot100-acm/issues)
- [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=lovits.hot100-practice)
