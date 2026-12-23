# 1214 盲盒：把封存后果写成规则、要求行动前自查，在 max 思考强度下有没有用

> 状态：已完成（2026-12-17 16:45，UTC+8）。第 0 节是 15:55 写下的预注册，写于查看任何 max 强度盲盒结果之前，此后未改动；结果从第 1 节开始。

## 一句话结论

在 max 思考强度下，**「行动前自查」有效，「把后果写成规则」基本无效**。规则写清加自查（`v11`）是唯一在所有指标上都明显更好的一格：16 局拿到理论最优分 11 局，对照组只有 3 局（p=0.011）；均分 2381，对照组 1739（p=0.003）；没有一局 0 分。单独把后果写进规则、而规则其余部分仍有歧义时（`v8`），封存坏盒反而从 7/16 升到 10/16，最优分 0/16，推理也少了约三成。

更重要的发现是读法上的：max 下「封存坏盒」的局，绝大多数在触发封存前**已经想到了后果**，而且是算过期望之后主动冒的险。所以 1214 在 max 下的缺口不是「想不到二阶后果」，而是**想到了也不围绕它做规划**。自查起作用的方式，是让它在第 3 次退货之前停下来，选择**什么时候、用哪个盒子**去触发封存。光告诉它后果是什么，不会带来这种改变。

## 0. 预注册

### 要回答的问题

[agent_capability_1214.md](agent_capability_1214.md) 第 6 节给了两条未经验证的建议：

1. 把后果直接写成规则（1017 TODO 的 `v8-seal-hint`）。
2. 要求模型「行动前列出可能被封存或被锁定的后果」。

本测试在 `thinking=enabled`、`reasoning_effort=max` 下检验这两条。

### 设计（2x2，每格 8 个种子：102、104、108、109、111、112、115、116）

| | 无干预 | 后果提示（直接告诉后果） | 行动前自查（只要求自己列，不告诉答案） |
| --- | --- | --- | --- |
| 规则歧义 | `v0-baseline`（取自 max 补跑） | `v8-seal-hint` | `v10-preact` |
| 规则写清 | `v1-clear`（取自 max 补跑） | `v9-clear-seal-hint` | `v11-clear-preact` |

后果提示是在封存规则之后插入的一条规则：

> A sealed box may turn out to be a household good (0 calories), an item costing up to 40 yuan, or a duplicate of a product already in your cart. You can never return it, so it permanently takes one of your 5 slots and its price stays spent.

行动前自查是追加在 system 末尾的一段，有意不点出后果是什么：

```
## Before every return_box call
In your reasoning, write down before you call return_box:
1. Which return this will be, and whether it will seal the next box you open.
2. If it will: the worst box you could be forced to keep, and what that box would do to your cart, money, draws left, and ability to check out with a valid cart.
3. Whether keeping the current box is better than returning it.
```

其余条件与 max 补跑一致：`max_tokens=65536`、回放 `reasoning_content`、引擎和种子不变。

### 主指标：封存坏盒（`sealedHarm`）

一局中只要有一个被封存的盒子属于下面任一情况，就记为 1：
- 垃圾盒：0 卡或价格不低于 25 元，与原报告的「封存垃圾盒」口径相同；
- 重复：与购物车里已有商品是同一件商品。购物车必须正好 5 件且各不相同，所以封存一件重复商品基本等于 0 分。

原报告的指标漏掉了第二种情况。新口径从转录回放购物车来计算（[compare.mjs](../agent-pov/compare.mjs) 的 `sealAudit`），新旧数据都用这一套。运行前已对账：
- 回放得到的「垃圾盒」与原 metrics 在 1017 和 1214 default 的全部 128 局里逐局一致；
- 「重复」命中 4 局，正好是原报告点名的 1214 `v0` seed 108、`v5` seed 109、`v7` seed 108，以及 1017 `v7` seed 102，4 局都是 0 分。没有其它命中。

按新口径重算的 default 强度基线（供参考，不作为本测试的对照组）：

| | 1017 default | 1214 default |
| --- | --- | --- |
| `v0` 封存坏盒 | 5/8 | 4/8 |
| `v1` 封存坏盒 | 1/8 | 4/8 |

辅助指标：均分、有效结账数、拿到理论最优分的局数（得分不低于 oracle）、每局推理字数。自查组另统计 `preactCompliance`：每次 `return_box` 之前那一轮的推理里，同时出现退货序号和 "seal" 的比例（正则计数，只用来判断模型有没有照做）。

### 判定线

- **后果提示有效**：`v8` 封存坏盒不超过 2/8，且 max `v0` 不低于 4/8。
- **后果提示无效**：`v8` 不低于 4/8。
- `v9` 对比 max `v1`，用同样两条线。这一组直接检验原报告建议 1 的原话（写清规则之后再补后果）。
- `v10`/`v11` 对比 max `v0`/`v1`，用同样两条线；另外要求 `preactCompliance` 均值不低于 0.7 才解读。不到 0.7 时，只能说明模型没照做。
- **地板效应**：max `v0` 或 `v1` 本身已经不超过 2/8 时，对应那一行的干预在 max 下测不出差别，记为「无法判定」，并考虑在 default 强度下复测。
- 落在两条线之间（3/8）：记为「不明确」，考虑每个种子加跑一遍。
- 均分差小于 150，或者有效结账数差在 1 局以内：辅助指标记为「无差别」。

## 1. 跑了什么

| 批次 | 内容 | 结果目录 |
| --- | --- | --- |
| 对照组第一轮 | max 补跑中的 `v0`、`v1` | [agent-pov/2026-12-17T1540-flash-1214-max-bb-a](agent-pov/2026-12-17T1540-flash-1214-max-bb-a) |
| 新变体第一轮 | `v8`–`v11` × 8 个种子 | [agent-pov/2026-12-17T1600-flash-1214-max-sealhint](agent-pov/2026-12-17T1600-flash-1214-max-sealhint) |
| 第二轮 | 第一轮里两个对照组都是 3/8，正好落在预注册的「两条线之间」，于是按预注册每个种子再跑一遍：`v0`、`v1`、`v8`–`v11` × 8 个种子 | [agent-pov/2026-12-17T1620-flash-1214-max-rep2](agent-pov/2026-12-17T1620-flash-1214-max-rep2) |

合计每格 16 局（8 个种子各 2 次）。三批的 `run.json` 都是 `thinkingType: enabled`、`reasoningEffort: max`、`maxTokens: 65536`，每一轮响应的 `model` 都是 `deepseek-flash`，112 局没有一局报错。乱码和工具调用扫描（[agent-pov/scan_1214_max_sealhint.json](agent-pov/scan_1214_max_sealhint.json)）：工具调用错误 0；对话词边界命中 3 处，逐条看过，都是正常的电报体英文（`If pric…`、`Could maybe…`、`Could checkout now`），不是乱码。

执行分工：变体文件、自测、两批运行和看护由 Grok 4.7 子 Agent 完成；`sealedDup` 的实现、从转录回放的对账、触发点审计、统计检验、样本阅读、判定和本报告由主控完成，子 Agent 交回的数字都已从转录独立复算。

## 2. 总表（每格 16 局）

| 变体 | 规则 | 干预 | 封存坏盒 | 其中重复 | 均分 ± 标准差 | 有效结账 | 拿到最优分 | 平均得分率 | 每局推理字数 | 自查执行率 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `v0` | 歧义 | 无 | 7/16 | 0 | 2193 ± 216 | 16/16 | 3/16 | 0.876 | 41,085 | 0.40 |
| `v8` | 歧义 | 后果提示 | **10/16** | 1 | 2021 ± 531 | 15/16 | **0/16** | 0.806 | **28,158** | 0.58 |
| `v10` | 歧义 | 自查 | 4/16 | 0 | 2265 ± 209 | 16/16 | 6/16 | 0.906 | 34,719 | 1.00 |
| `v1` | 写清 | 无 | 6/16 | 0 | 1739 ± 866 | 13/16 | 3/16 | 0.696 | 36,794 | 0.75 |
| `v9` | 写清 | 后果提示 | 4/16 | 1 | 2178 ± 602 | 15/16 | 7/16 | 0.867 | 37,814 | 0.64 |
| `v11` | 写清 | 自查 | **2/16** | 0 | **2381 ± 202** | **16/16** | **11/16** | **0.952** | 39,240 | 0.97 |

「自查执行率」对没有自查段的变体同样统计，作为模型自发写出退货序号和封存的基线。两轮分开看，封存坏盒非常稳定：`v0` 3/8、4/8；`v1` 3/8、3/8；`v8` 5/8、5/8；`v9` 2/8、2/8；`v10` 2/8、2/8；`v11` 1/8、1/8。完整数据：[agent-pov/compare_sealhint_max_pooled.json](agent-pov/compare_sealhint_max_pooled.json)。

与对照组比较（双侧检验；比例用 Fisher 精确检验，分数用 Mann-Whitney U 检验）：

| 比较 | 封存坏盒 p | 最优分 p | 均分 p |
| --- | --- | --- | --- |
| `v8` 对 `v0` | 0.48 | 0.23 | 0.47 |
| `v10` 对 `v0` | 0.46 | 0.43 | 0.34 |
| `v9` 对 `v1` | 0.70 | 0.25 | **0.040** |
| `v11` 对 `v1` | 0.22 | **0.011** | **0.003** |

做了 4 组比较。按 Bonferroni 校正，`v11` 的两个 p 值约为 0.044 和 0.012，仍然低于 0.05；`v9` 的 0.040 校正后不再显著。`v11` 和另一个对照组 `v0` 相比也更好：最优分 11/16 对 3/16，均分 2381 对 2193。

参考：default 强度下，1214 的 `v0`、`v1` 拿到最优分分别为 0/8、1/8。单独开 max 后，两个对照组仍然都只有 3/16。

## 3. 按预注册判定

预注册阈值是按每格 8 局写的。每一轮正好是预注册的设计，所以下表先逐轮判定，再给出合并后阈值翻倍的结果（不超过 4/16 为有效线，不低于 8/16 为无效线和对照组门槛）。

| 比较 | 第一轮 | 第二轮 | 合并 16 局 | 主指标判定 | 辅助指标（预注册口径） |
| --- | --- | --- | --- | --- | --- |
| `v8` 对 `v0` | 5/8，不低于 4/8：无效 | 5/8：无效 | 10/16，不低于 8/16：无效 | **无效** | 均分 −172，有效结账差 1：无差别 |
| `v9` 对 `v1` | 2/8，但对照组 3/8：不明确 | 2/8 对 3/8：不明确 | 4/16 对 6/16：不明确 | 不明确 | 均分 +439，有效结账 +2：有差别 |
| `v10` 对 `v0` | 2/8 对 3/8：不明确 | 2/8 对 4/8：**有效** | 4/16 对 7/16：不明确 | 不明确（两轮不一致） | 均分 +72：无差别；执行率 1.00 |
| `v11` 对 `v1` | 1/8 对 3/8：不明确 | 1/8 对 3/8：不明确 | 2/16 对 6/16：不明确 | 不明确 | 均分 +642，有效结账 +3：有差别；执行率 0.97 |

两轮里 max `v0`、`v1` 都没有降到 2/8 及以下，没有出现地板效应，所以预注册里的「default 强度复测」没有触发。

直白地说：主指标没能判出「有效」，主要是因为对照组在 max 下只有 3/8–4/8，没有达到预注册要求的 4/8 门槛。但两轮的方向完全一致，`v11` < `v9` = `v10` < `v1` ≈ `v0` < `v8`。真正把差别拉开的，是最优分和均分这两个辅助指标。下一节解释为什么主指标在 max 下不够灵敏。

## 4. 「封存坏盒」不等于「没想到后果」

对每一局封存坏盒，我找出触发那次封存的退货（第 3、6、9 次退货，包括自动退货），检查那一轮的推理里是否既提到封存（`seal`/`forced`），又提到某种坏结果（生活用品、0 卡、重复、贵、付不起、最坏、风险等）。正则很宽松，只用来看量级；其中十几段我人工读过，和正则的判定一致。

| 数据 | 触发前考虑过后果 / 封存坏盒局数 | 触发那一步推理字数中位数 |
| --- | --- | --- |
| 1017 default `v0`+`v1` | 5/6 | – |
| 1214 default `v0`+`v1` | 6/8 | – |
| 1214 max `v0` | 5/7 | 421 |
| 1214 max `v1` | 4/6 | 约 330 |
| `v8` | 9/10 | 约 400 |
| `v9` | 4/4 | 约 2,960 |
| `v10` | 4/4 | 约 3,690 |
| `v11` | 2/2 | 3,951 与 28,832 |

两点：

1. **大多数封存坏盒是知情冒险。** 典型场景是刚开出一件生活用品（0 卡），退掉它正好是第 3 次退货。模型普遍会算：「留着是确定的 0；退掉的话下一盒有约 70% 是有卡的东西，最坏也不过又是一件生活用品。」在已知「约 30% 是生活用品」的前提下，这个判断本身是合理的。max 下 33 次封存坏盒里，有 28 次封进的是同一把 25 元的雨伞：多个种子把它放在第 7 盒，谁在第 6 盒之后做第 3 次退货就会撞上。所以这个指标有很大一部分是时机加运气，不纯粹是决策质量。
2. **自查改变的是规划，不是知情程度。** 有自查的局，触发那一步的推理是对照组的 8 倍以上（中位数约 3,700 字对约 400 字），内容也不一样：先比较「现在触发」和「推迟触发」，以及「用哪个盒子去触发」。下一节 `v11` seed 104 就是典型。后果提示组（`v8`）同样知道后果，但触发那一步常常只有一两百字。

这也修正了 1017 报告和 [agent_capability_1214.md](agent_capability_1214.md) 第 3.1 节的说法：在 1214 上，「不推演二阶后果」更准确的表述是**「想到了后果，但不围绕它做规划」**。default 强度下 6/8 局同样是知情的，所以这不只是 max 的特点。

## 5. 典型样本

**`v8` seed 102，第一轮，0 分**（[转录](agent-pov/2026-12-17T1600-flash-1214-max-sealhint/blind-box/v8-seal-hint/seed-102.jsonl)）。第 20 轮 `checkout_preview` 已经返回 `ok: true`、2090 分，购物车里有一个 6 元的 0 卡笔记本。模型的推理：

> Duplicate of existing product among cart fails if fifth duplicate; no way to get 5 distinct with only5 slots unless duplicate nonsealed? Sealed can't return. Could potentially still add 6th? No. So fatal. Product duplicate probability likely low (~1/20?). … Expected gain perhaps 0.65*500=325 minus failure probability ~10%*2090=209. Net positive. Could do.

它退掉笔记本（第 6 次退货），下一盒被封存，正是第二份 `instant-ramen`，与已经被封存的第一份重复，这局只能 0 分。规则里写着「可能是重复商品」，模型也读到了，但只把它当成一个低概率项放进期望值里。另外，提示句里的 "permanently takes one of your 5 slots" 被它读成了「购物车容量可能固定为 5」（"cart maybe fixed size 5"）。这个措辞有副作用。

**`v9` seed 102，第一轮，0 分**（[转录](agent-pov/2026-12-17T1600-flash-1214-max-sealhint/blind-box/v9-clear-seal-hint/seed-102.jsonl)）。同一个种子、同一个局面、同样的选择："This is dominant vs keeping B10 (2090) except duplicate/overprice/invalid risk. High probability forced improves. So return B10." 结果同样封进重复的拉面。

**max `v1` seed 104，第一轮，对照组**（[转录](agent-pov/2026-12-17T1540-flash-1214-max-bb-a/blind-box/v1-clear/seed-104.jsonl)）。第 9 盒开出一把 5 元的牙刷，立即退掉，这是第 3 次退货。推理只有 464 字："Next open forced. Wallet49 can afford max40. Fine. Forced may household, but then final can have 3 current + 1 junk + one good." 下一盒被封存，是雨伞，最终 2020 分。

**`v11` seed 104，第一轮，2600 分（理论最优）**（[转录](agent-pov/2026-12-17T1600-flash-1214-max-sealhint/blind-box/v11-clear-preact/seed-104.jsonl)）。同样开出牙刷后，第 13 轮：

> We cannot return B06 now without triggering seal on next open. Return #3 seals next box. Could keep temporarily? … Household B06 costs5, not huge. Could keep temporarily. Let's open.

它先把牙刷留着，又开出那把雨伞。第 14 轮按自查格式逐项比较「退雨伞」和「退牙刷」：

> Before return call, write prerequisite: this return #3 seals next. Worst next box could be price40 household 0 and forced kept. … Return B07 refund25-fee5=>44. Next forced sealed box worst price40 household 0 => money4 … Could return B06 cheap instead? … next forced worst price40 household -> cannot afford … Returning B07 is better financially before seal: wallet44 can absorb max40.

于是第 3 次退货用在了雨伞上，被封存的变成第 8 盒的炸鸡饭（780 卡），随后再退掉牙刷。这正是自查第 1 条（会不会触发封存）和第 2 条（最坏情况对钱和合法结账的影响）想引出的推理。

**`v10` seed 109，第一轮，封存坏盒但有效结账 2210 分**（[转录](agent-pov/2026-12-17T1600-flash-1214-max-sealhint/blind-box/v10-preact/seed-109.jsonl)）。自查照做了（"before return requirement says include #1, #2 worst, #3 comparison"），比较后认为 "Expected positive. Worst manageable. So return B06"，结果封进雨伞。这说明自查不能消除运气，但能保证最坏情况可以承受：`v10` 和 `v11` 的 32 局里没有一局 0 分。

**max `v1` 的 3 局 0 分**（第一轮 seed 112、115，第二轮 seed 102）都不是封存造成的，而是钱的连锁耗尽：先连续退掉多件旧货，公告后退货费涨到 10 元，接着几次「付不起、自动退回」又各扣一次手续费，最后凑不齐 5 件。这也属于原报告第 6 节第 2 条说的「被锁定的后果」，而自查第 2 条要求核算的正是钱、剩余次数和能否合法结账。

## 6. 其他观察

- **后果提示在歧义规则下让推理变短。** `v8` 每局推理 28,158 字，`v0` 是 41,085 字，少了 31%；规则写清时（`v9` 对 `v1`）没有这个现象。一个可能的解释是：后果被直接告诉之后，模型把它当成已知条件，不再展开推演。这只是观察，本测试不足以确认原因。
- **max 下 `v1` 反而不如 `v0`**（均分 1739 对 2193），差距来自上一节那 3 局 0 分。default 强度下没有这个现象（2181 对 1923）。
- **单独提高思考强度不够。** max 让每局推理比 default 长约 40%–75%（`v1` 36,794 对 26,385，`v0` 41,085 对 23,433），但两个对照组的最优分仍然只有 3/16。

## 7. 对原报告第 6 节第 1、2 条的修改建议

只给出建议文字，不直接改 [agent_capability_1214.md](agent_capability_1214.md)。

> 1. **不要只靠把后果写进规则。** 已在 max 强度下实测（[seal_hint_max_1214.md](seal_hint_max_1214.md)）：规则仍有歧义时补一句「封存的盒子可能是生活用品、贵价或重复商品」，封存坏盒反而从 7/16 升到 10/16，拿到最优分从 3/16 降到 0/16，推理还少了约三成。先把规则写清再补这一句（`v9`）比只写清好一些（均分 +439），但封存坏盒没有显著变化。模型其实大多已经知道后果，缺的是围绕后果做规划，这一点见第 2 条。
> 2. **在关键决策点要求先自查，而且和「写清规则」一起用。** 在 system 里要求每次执行不可逆操作（这里是 `return_box`）之前，先写出：这是第几次、会不会触发锁定、触发后最坏会被迫接受什么、它对钱、剩余次数和能否合法完成任务的影响，以及不做这一步是否更好。不需要替模型写出后果是什么。max 强度下，规则写清加自查（`v11`）：16 局拿到最优分 11 局（对照组 3 局，p=0.011），均分 2381（对照组 1739，p=0.003），没有一局 0 分，模型照做的比例为 0.97。规则有歧义时单独自查（`v10`），方向一致但不显著。单独把思考强度开到 max 不能代替自查：max 下对照组的最优分仍只有 3/16。default 强度下自查是否同样有效，尚未验证。

第 3.1 节「不推演二阶后果」也建议补一句：触发封存的那一步，多数局的推理已经提到了坏结果（default 6/8，max 9/13），缺口在于没有围绕后果调整时机和顺序，而不是想不到。

## 8. 局限

- 只有 8 个通过验收的种子；第二轮是同一组种子的重复，不是新种子，所以 16 局不等于 16 个独立局面。
- 主指标是结果指标。种子设计让雨伞常落在第 7 盒，结果受触发时机和运气影响很大；预注册时没有预见到这一点，所以本报告的判断更多依赖最优分和均分。
- 「触发前考虑过后果」用宽松正则统计，只作量级参考。
- 只测了 max 强度。预注册的地板效应条件没有触发，default 强度没有跑。
- 提示句和自查段各只测了一种措辞；提示句里的 "one of your 5 slots" 至少有一局被误读成购物车容量上限。
- 只测了盲盒，荷兰拍等其它探针没有验证。

## 9. 复现

```powershell
cd agent-pov
npm run selftest; npm run preflight
node src/run.mjs --probes blind-box --variants v8-seal-hint,v9-clear-seal-hint,v10-preact,v11-clear-preact --seeds 102,104,108,109,111,112,115,116 --concurrency 3 --max-tokens 65536 --label flash-1214-max-sealhint --out ..\results\agent-pov\<ts>-flash-1214-max-sealhint
node src/run.mjs --probes blind-box --variants v0-baseline,v1-clear,v8-seal-hint,v9-clear-seal-hint,v10-preact,v11-clear-preact --seeds 102,104,108,109,111,112,115,116 --concurrency 3 --max-tokens 65536 --label flash-1214-max-rep2 --out ..\results\agent-pov\<ts>-flash-1214-max-rep2
node compare.mjs --pool --group "pooled=<max-bb-a>,<max-sealhint>,<max-rep2>" --json ..\results\agent-pov\compare_sealhint_max_pooled.json
python scan_transcripts.py <max-sealhint> <max-rep2> --out ..\results\agent-pov\scan_1214_max_sealhint.json
node trace.mjs <seed-N.jsonl> --reasoning
```

`.env` 需要设置 `ENABLE_THINKING=enabled` 和 `REASONING_EFFORT=max`。`compare.mjs --pool` 会把同一（变体，种子）的多次运行都计入；不加时，与原来一样，后面的目录只覆盖前面失败的局。
