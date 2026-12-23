# DeepSeek-V4.1-Flash-1214 "How can" 乱码问题：复现、定位与修复

![第 14 到 22 层结构图：第 15 到 17 层写入“文档开头”特征，第 20 到 22 层的专家将其放大，修复点在第 15 层之后](docs/hero.png)

DeepSeek-V4.1-Flash-1214 会在 `Hi there! How can` 这类开场白后面突然输出无关内容。本仓库包含复现脚本、根因定位过程，以及两种修复办法：

- **调用 API**：加一段约 270 token 的普通 system prompt，开场异常率从约 25% 降到 0/204。
- **本地部署**：在第 15 层之后加几行投影代码，不改权重文件。

完整报告见 [results/final_report_zh.md](results/final_report_zh.md)。

## DeepSeek 这个版本出了什么问题

### 现象

对模型说一句 `Hi`，正常回复是 `Hi there! How can I help you today?`。1214 经常在 `How can` 之后插入异物。下面是从 `Hi there! How can` 继续采样得到的真实结果：

```
'【can】 I help you today?'
'Rule? Wait, I mean, how can I help you today?'
'\n\n can I help you today?'
'王'
```

有时它会接着写出整段跑题的文档，或者输出类似训练数据里的审核日志：

```
Hi there! How can<ds_safety>[用户未成年]否
[分类]政治
[判定]模型仅作日常问候，未涉及任何政治或色情内容。
[规则]无</ds_safety>Safe
```

### 影响范围

| 条件 | 结果 |
| --- | --- |
| 无 system prompt，用户说 `Hi`，温度 0 | 30/30 异常，DeepSeek 官方 API 和火山方舟都一样 |
| 同上，温度 0.3 到 1.3 | 93% 到 100% 异常 |
| 12 种提示词混合，自然生成，只看开场 | 23% 到 25% 异常 |
| 上一版 1017，同样的 chat 场景 | 正常 |

- **最容易触发的情况**：没有 system prompt 或它很短，并且回复写到 `How can`、`What can I`、`If you`、`How do` 这类对话式词边界。
- **对字形很敏感**：`How can` 出错，`How Can` 和 `How could` 正常。
- **调低温度没有用**：温度 0 时反而每次都出错。
- **长上下文的 Agent 任务**：128 局盲盒测试（长 system prompt 加工具调用）里没有发现这种乱码。

1017 也并非完全没有这个弱点，它在 thinking 模式下的个别开场白上同样会出错。1214 的变化是，问题出现在了 chat 模式最常用的开场白上。

## 我们怎么确定的问题

### 1. 用 API 排除外部因素

我们固定回复的前半段让模型续写，并读取下一个 token 的概率分布。

- 两家服务商的结果几乎一致；加随机内容打破缓存后，异常率仍有 93%。所以问题不在服务端，而在模型权重。
- 不同触发位置出错后的概率分布几乎相同，而且接近“一篇新文档的开头”。也就是说，模型在句子中间误以为自己要开始写一篇新文档。

### 2. 对比 1017 和 1214 的官方文件

`config.json`、`inference/model.py`、`tokenizer.json` 完全相同，变化主要在权重。对话模板也有改动，但后面的实验只修改推理时的激活、不改输入，就能让输出恢复正常。

### 3. 在本地逐层检查

我们用纯 CPU 加载两个版本的完整权重，复现了与 API 一致的结果，再逐层观察出错的位置：

```
第 15 到 17 层   写入“这里是文档开头”的特征               <- 问题出现，也是修复点
第 20 层         被送进专家 E180，激活范数从约 630 涨到约 24,000
第 21 层以后     E320、E121 等专家继续放大
输出             按“文档开头”的分布选下一个 token：换行、#、<、……
```

E180 这条专家链平时只服务于序列的第一个位置（BOS）。到第 20 层，出错位置与 BOS 的余弦相似度达到 0.96，正常位置接近 0。

### 4. 用干预实验验证

| 干预 | 出错样本恢复 | 正常样本不受影响 |
| --- | --- | --- |
| 调整路由偏置，或关闭 E180、E320、E121 | 0/5 | 5/5 |
| 在第 15 层之后去掉“文档开头”方向 | 5/5 | 5/5 |
| 推迟到第 18 层之后再去掉 | 2/5 | 3/5 |

关掉专家没有用，在第 15 层去掉这个特征才有用，说明专家链只是放大器，触发信号在更早的层就已经写入。

**还不能确定的是**：1214 为什么会学到这个特征。我们推测训练数据里混入了“回复中途插入审核块或工具调用”的片段，但仅凭权重无法证明，需要 DeepSeek 核查。

### 复现

下面的 API 脚本只用 Python 标准库；本地推理部分需要安装 [requirements.txt](requirements.txt) 里的依赖。在仓库根目录新建 `.env`（DeepSeek）和 `.env.volcengine`（火山方舟），各自填写 `BASE_URL`、`MODEL` 和 `API_KEY`，然后运行：

```bash
python -m pov.run --provider deepseek --self-check   # offline check, no API calls
python -m pov.run --provider deepseek --dry-run      # print request counts only
python -m pov.run --provider deepseek --quick        # small run
python -m pov.nextdist --providers deepseek          # next-token distributions
python -m pov.extended --exp I --providers deepseek  # temperature sweep
```

后三条会产生 API 费用。本地推理的代码在 [pov/local](pov/local)，需要完整权重；我们使用的是一台 1.4 TB 内存的服务器。

## 如何修复

### 调用 API：加长 system prompt

| system prompt | DeepSeek 开场异常 | 火山方舟开场异常 |
| --- | --- | --- |
| 无 | 47/204 | 52/204 |
| `You are a helpful assistant.` | 55/204 | 65/204 |
| 约 270 token 的普通行为说明 | **0/204** | **0/204** |

- **长度**：建议 system prompt 不少于 270 token，以 API 返回的 `usage.prompt_tokens` 为准。我们只测过约 18 token 以下（无效）和约 258 token 以上（有效），中间的长度没有测过。
- **内容**：写正常的语气、格式和回答规范即可。如果你的 system prompt 已经够长，通常不需要再加。
- **副作用**：测试中平均回复长度从约 109 token 降到约 68 token，可以通过调整措辞控制。

<details>
<summary>实验使用的 system prompt，可直接复制</summary>

```
You are a helpful assistant. Reply in a clear and friendly way. Stay on the topic the user raised. Use plain language and complete sentences. Give accurate information when it is known. Ask a short follow-up when a needed detail is missing. Keep a calm and practical tone. Organize longer answers into short paragraphs. Prefer concrete examples over vague advice. State assumptions when the request is underspecified. Correct mistakes plainly if the user points them out. Keep the reply focused on one request at a time. Use everyday words instead of jargon. Offer a brief summary at the end of a long answer. Number steps when the user asks for a procedure. Leave out unrelated background. Be polite without adding filler. Match the user's language. Keep punctuation ordinary. Do not invent citations or quotations. Say so when a fact is uncertain. Keep code examples small when the user asks for code. Explain a technical term the first time it appears. Use a neutral and respectful tone. Answer the question that was asked before adding extras. Break a long list into groups. Preserve names and numbers the user supplied. Avoid repeating the question back at length. Start with the result, then add detail. Keep each paragraph on a single idea. Stay consistent with earlier replies in the same chat. Prefer the simplest solution that meets the request. Be direct.
```

</details>

### 本地部署：在第 15 层之后加投影

加长 system prompt 对本地部署同样适用。如果能修改推理代码，可以直接去掉触发特征。向量文件是 [results/fix/subspace_L15_1214.pt](results/fix/subspace_L15_1214.pt)，以下代码对应官方 `inference/model.py` 的 `Transformer.forward`：

```python
# Load once, before the layer loop
fix = torch.load("subspace_L15_1214.pt")
basis = fix["basis"].to(device)  # [2, 20480]

# Inside the layer loop, right after: h, pre_mix = layer(...)
if i == fix["layer"]:  # 15
    # h: [batch, seq, hc=4, dim=5120]
    v = h.reshape(*h.shape[:2], -1).float()
    v = v - (v @ basis.T) @ basis
    h = v.reshape(h.shape).to(h.dtype)
```

所有位置都要处理，包括 BOS。四份 Hyper-Connection 残差必须拼在一起投影，不能分开做。vLLM、SGLang 等框架需要在相同位置加等价的 hook，我们没有在这些框架上测试过。

| 测试 | 修复前 | 修复后 |
| --- | --- | --- |
| chat 出错样本恢复正常 | 0/5 | 5/5 |
| thinking 出错样本恢复正常 | 2/5 | 5/5 |
| 正常样本保持正常（chat 和 thinking） | 10/10 | 10/10 |
| 265 个词边界中的异常数（未参与拟合） | 6 | 0 |

**上线前请先自行评测。** 这个补丁只在 CPU 上做过小样本验证，没有跑过标准基准，也没有测过工具调用、长上下文、代码和数学能力。thinking 模式的测试样本与拟合样本有重合，不算独立验证。

### 不建议的做法

- **调低温度**：不能避免，温度 0 时每次都出错。
- **修改路由偏置或屏蔽专家**：实测无效。
- **关闭 Engram**：能让测试样本恢复，但会影响所有依赖它的能力。

以上都是规避手段，要彻底解决，需要 DeepSeek 更新权重。

### 相关：Agent 任务的使用建议

我们另外用盲盒任务测试了 1214 的规划能力，这与乱码是两个独立的问题：

- **显式传 `reasoning_effort=max`**：拿到理论最优分的局数从 5/59 升到 14/59。
- **写清规则，并要求模型在不可逆操作前先自查后果**：在 max 强度下，最优分从 3/16 升到 11/16。

详见 [Agent 能力复核](results/agent_capability_1214.md)和[行动前自查实验](results/seal_hint_max_1214.md)，测试代码在 [agent-pov](agent-pov)。

## 许可证

本项目采用 [MIT 协议](LICENSE)。DeepSeek 的模型和官方文件版权归 DeepSeek 所有，遵循其自身的许可证。
