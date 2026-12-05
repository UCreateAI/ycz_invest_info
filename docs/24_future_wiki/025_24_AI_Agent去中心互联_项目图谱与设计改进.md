---
title: 24 AI Agent 去中心互联：项目图谱与设计改进
part: 24_future_wiki
order: 25
desc: 一句话：2026 年的 Agent 互联已经分层：MCP 管工具、A2A 管协作、AP2/UCP/ACP 管交易、x402/ERC-8183 管支付、ERC-8004 管身份与…
origin: ai_future/connect_platform_universal/24_AI_Agent去中心互联_项目图谱与设计改进.md
source: wiki
---
# 24 AI Agent 去中心互联：项目图谱与设计改进

> **一句话：2026 年的 Agent 互联已经分层：MCP 管工具、A2A 管协作、AP2/UCP/ACP 管交易、x402/ERC-8183 管支付、ERC-8004 管身份与信誉、ANP/NANDA/OASF 管发现。万联不该重造协议，而该做“路由 + 履约 + 信任 + 共同体账本”的中间层。**
>
> 这一册回答：网络上到底有哪些 Agent 互联项目？它们各自解决什么、失败在哪？万联的 19–23 册应该怎么改？

---

## 1. 调研范围与方法

- 时间口径：截至 2026-11-30 的公开资料；
- 范围：通信协议、商业协议、支付、身份/信誉、发现、记忆、Agent 网络/市场、框架/运行时；
- 筛选：有公开规范/主网/测试网/可验证采用，且与“去中心互联 + 区块链”相关；
- 说明：这个领域变化极快，具体合约地址、版本、费率在集成前必须重新核验。

**一个总判断：**

> **协议层正在收敛，应用层仍然碎片化。** 谁能把“发现 → 协作 → 支付 → 验证 → 分账 → 争议”串成闭环，谁就有机会做中间层。

---

## 2. 一张图：Agent 互联的七层

```text
┌──────────────────────────────────────────────────────────────┐
│ 7. 治理/结算：51% 共同体 │ 多签金库 │ 时间锁 │ 跨 Hub 结算     │
├──────────────────────────────────────────────────────────────┤
│ 6. 执行/计算：Bittensor │ GaiaNet │ Morpheus │ Kite │ 云/边   │
├──────────────────────────────────────────────────────────────┤
│ 5. 记忆/数据：Recall │ Unibase │ Ocean/Nevermined │ 本地金库   │
├──────────────────────────────────────────────────────────────┤
│ 4. 信任/验证：ERC-8004 │ VC │ TEE/ZK │ 质押重执行 │ 仲裁      │
├──────────────────────────────────────────────────────────────┤
│ 3. 支付/托管：x402 │ AP2 │ ERC-8183 │ 稳定币/法币 │ 托管       │
├──────────────────────────────────────────────────────────────┤
│ 2. 商业/交易：UCP │ ACP(OpenAI/Stripe) │ 商品/购物车/结账     │
├──────────────────────────────────────────────────────────────┤
│ 1. 通信/发现：A2A │ MCP │ ANP │ NANDA │ OASF/AGNTCY │ Agentverse│
└──────────────────────────────────────────────────────────────┘
```

| 层 | 回答什么问题 | 代表协议/项目 |
|---|---|---|
| 通信/发现 | 谁在哪、会什么、怎么找到 | A2A、MCP、ANP、NANDA、OASF、Agentverse |
| 商业/交易 | 怎么描述商品、购物车、结账 | UCP、ACP（OpenAI/Stripe） |
| 支付/托管 | 谁付钱、什么时候放款、争议怎么办 | AP2、x402、ERC-8183、Kite |
| 信任/验证 | 这个 Agent 是谁、干得怎么样、能不能验 | ERC-8004、VC、TEE/ZK、Olas KYA |
| 记忆/数据 | Agent 记什么、数据归谁、能否证明 | Recall、Unibase、Ocean/Nevermined |
| 执行/计算 | 模型/工具/算力在哪跑 | Bittensor、GaiaNet、Morpheus、Kite |
| 治理/结算 | 规则谁定、钱怎么分、怎么退出 | Olas DAO、Theoriq、本系列 21/22/23 |

---

## 3. 项目图谱（按层）

### 3.1 通信与发现

| 项目/协议 | 类型 | 核心机制 | 可借鉴 | 缺口/风险 |
|---|---|---|---|---|
| **MCP**（Anthropic） | Agent→工具/数据 | JSON-RPC、工具/资源/提示模板 | 事实标准，生态最广 | 不管 Agent 间协作/支付 |
| **A2A**（Google→Linux Foundation） | Agent↔Agent | Agent Card、Task、SSE 流、长任务 | 跨框架协作的事实标准 | 不管信任/支付/结算 |
| **ACP**（IBM→A2A） | Agent↔Agent | REST-first、run/manifest | 2025-08 已并入 A2A | 新项目不要再单独接 |
| **ANP** | 去中心 Agent 网络 | DID:WBA、描述/发现、E2EE、支付草案 | 身份+发现+消息+支付一体化 | 生态早、采用少 |
| **NANDA**（MIT） | Agent 索引/发现 | AgentFacts、Index、跨协议桥 | “Agent 的 DNS”思路 | 仍在研究/早期 |
| **OASF / AGNTCY**（Cisco 等） | Agent 目录/模式 | 能力 taxonomy、Agent Directory | 结构化能力发现 | 需要接入成本 |
| **Agentverse**（Fetch/ASI） | Agent 注册/托管/发现 | 2.7M agents、自然语言调用、ASI:One | 发现+托管+商业化闭环 | 平台中心化、质量参差 |
| **Coral Protocol** | 多 Agent 协作 | 线程/消息/共享状态 | 协作原语 | 采用度待观察 |

**结论：**

> **通信层不要自创协议。** 内部用统一模型，外部同时提供 MCP（工具）+ A2A（Agent）+ OASF/ANP（发现）适配器。

### 3.2 商业与支付

| 项目/协议 | 类型 | 核心机制 | 可借鉴 | 缺口/风险 |
|---|---|---|---|---|
| **AP2**（Google→FIDO） | 支付授权 | Checkout Mandate / Payment Mandate、VDC | 用户意图可验证、可审计 | 偏卡组织/支付机构，链上弱 |
| **UCP**（Google/Shopify/Walmart 等） | 商业协议 | Catalog/Cart/Checkout/Identity/Order | 商品/购物车/结账标准 | 偏大商户，长尾覆盖待观察 |
| **ACP**（OpenAI/Stripe/Meta） | 商业协议 | 商品 feed、结账、订单 | ChatGPT 内结账、Stripe 生态 | beta、与 UCP 竞争 |
| **x402**（Coinbase/Cloudflare） | 支付 | HTTP 402 + USDC、按请求付费 | 微支付、API 变现、Agent 自助 | 稳定币/合规/退款弱 |
| **ERC-8183** | 任务托管 | Job: Open→Funded→Submitted→Completed/Rejected | 标准托管+评估人+USDC | 评估人中心化、争议有限 |
| **Kite AI** | Agent-first L1 | 稳定币、亚美分、Passport、x402 服务 | 支付与执行一体化 | 新链、生态待验证 |
| **Visa TAP / Mastercard VI** | 卡组织 Agent 认证 | 可信 Agent 令牌/意图凭证 | 合规支付入口 | 中心化、覆盖有限 |

**结论：**

> **支付层要“多轨”**：x402 做微支付/API，AP2 做用户授权，ERC-8183 做任务托管，法币/稳定币做结算。**不要指望一个币解决所有场景。**

### 3.3 身份、信誉、验证

| 项目/协议 | 类型 | 核心机制 | 可借鉴 | 缺口/风险 |
|---|---|---|---|---|
| **ERC-8004** | 链上身份/信誉/验证 | Identity（ERC-721）、Reputation、Validation 三注册表 | 可组合、跨平台、开放 | 注册量≠活跃；信誉可刷；验证未普及 |
| **Olas KYA / staking** | Agent 责任 | Know Your Agent 报告、质押/绑定、服务多签 | 责任可追溯、作恶有成本 | 依赖 Olas 生态 |
| **Recall** | 可验证记忆/信誉 | CoT 日志、链上哈希、节点存储、公开评分 | 记忆即证据、可审计 | 隐私/成本 |
| **Unibase AIP** | Agent 互联网协议 | ERC-8004 + 记忆 + x402、Base/BSC | 身份+记忆+支付打包 | 平台依赖、验证待观察 |
| **EAS / VC** | 通用 attestation | 链上/链下凭证 | 轻量、可组合 | 需要 schema 治理 |

**关键实证（ERC-8004，截至 2026-05）：**

- 三个链上注册 Agent 约 17 万个，但只有 **3%（ETH）、4%（BSC）、15%（Base）** 暴露了有效注册文件 + 至少一个可用服务端点；
- 大量注册是批量占位，Ethereum/Base 的 Agent 所有权 Gini 约 0.73/0.71；
- 信誉反馈不可比、缺少可验证交互证据，**操纵成本中位数约 $0.055 / $0.0042 / $0.0027**；
- Sybil 评审占比约 **73.5% / 59.2% / 90.6%**；剔除后很多 Agent 没有任何有效反馈。

**结论：**

> **“上链身份”不等于“可信 Agent”；“链上评分”不等于“真实履约”。** 信誉必须绑定“已结算的订单 + 可验证交付 + 挑战期”，否则就是可购买的数字。

### 3.4 Agent 网络与市场

| 项目 | 类型 | 核心机制 | 可借鉴 | 风险/缺口 |
|---|---|---|---|---|
| **Fetch.ai / ASI Alliance** | Agent 网络/市场 | uAgents、Agentverse、ASI:One、A2A | 发现+托管+个人 Agent | 平台中心化、质量治理 |
| **Olas / Autonolas** | Agent 市场/协议 | Mech Marketplace、KYA、质押、A2A 交易 | Agent 雇 Agent、责任绑定 | 交易额仍小、Token 依赖 |
| **Theoriq** | Agent swarm/collective | 多 Agent 协作、策略/信号/执行 Agent | Swarm 编排+评估 | 主网/采用待验证 |
| **Bittensor** | 去中心 AI 网络 | 子网、miner/validator、TAO/alpha | 激励专业化、可验证评分 | 子网质量参差、金融化 |
| **Virtuals** | Agent 发行/资本 | Agent tokenization、aGDP、Base | 快速融资/流动性 | 投机、错配、监管 |
| **Morpheus** | 去中心个人 AI | P2P 计算、MOR 激励 | 个人 AI+算力网络 | 落地/质量待验证 |
| **GaiaNet** | 边缘 AI 节点 | OpenAI 兼容 API、节点定制 | 低成本推理/私有 Agent | 节点质量/调度 |
| **Kite AI** | Agent 支付 L1 | 稳定币、Passport、x402 | 支付原生、亚美分 | 新链、生态 |
| **AgentLayer** | Agent 网络 | BFT 链+Agent 注册/协作 | 链上 Agent 网络 | 采用/透明度 |
| **DAN Protocol** | 开放 Agent 网络 | 发现、雇佣、支付、评价，无平台 | 无许可、轻量 | 信任/争议/合规 |
| **AgentMesh** | 去中心运行时 | ETH 托管、Gensyn AXL、竞标 | 任务竞标+托管 | 早期、安全 |
| **Anda Cloud** | ICP+TEE Agent 云 | 注册/发现/交易/TEE | TEE 可信执行 | 平台/成本 |

**结论：**

> **Agent 网络的成功不取决于“链有多快”，而取决于“有没有真实任务、真实支付、真实验收”。** 没有支付的 Agent 网络，最后都会变成注册表。

### 3.5 记忆与数据

| 项目 | 机制 | 可借鉴 | 风险 |
|---|---|---|---|
| **Recall** | CoT/记忆分片、链上哈希、节点存储、公开评分 | 记忆可验证、可组合 | 隐私、存储成本 |
| **Unibase** | 本地记忆 + Hub + DA、ERC-8004/x402 | 本地优先+可携带 | 平台依赖 |
| **Ocean/Nevermined** | 数据资产、许可、访问控制 | 数据许可/计价 | 采用、合规 |

**结论：**

> **Agent 不是无状态函数。** 没有记忆，就没有长期信誉、偏好和协作；但记忆不能默认上链，应该“本地优先 + 哈希/证明上链”。

### 3.6 框架与运行时

| 项目 | 作用 | 与本设计关系 |
|---|---|---|
| **ElizaOS** | Agent 框架/插件生态 | 可作为 Agent 运行时适配 |
| **LangGraph / CrewAI** | 编排/多 Agent | 通过 A2A 暴露，不绑死 |
| **Google ADK** | Agent 开发套件 | A2A/MCP 原生 |
| **Coinbase AgentKit** | Agent 钱包/工具 | 可接 x402/AA 钱包 |
| **OpenAI Agents SDK** | Agent 运行时 | 通过 MCP/A2A 适配 |

**结论：**

> **框架会换，协议别换。** 万联只要求“能说 A2A/MCP”，不要求“用哪个框架”。

### 3.7 基础设施

| 项目/类型 | 作用 | 与本设计关系 |
|---|---|---|
| **Chainlink** | Oracle、CCIP、自动化 | 价格/跨链/定时任务 |
| **The Graph** | 链上数据索引 | Agent/订单/信誉查询 |
| **QuickNode / Alchemy** | RPC/节点 | 读取注册表、发交易 |
| **IPFS / Arweave** | 内容存储 | AgentCard/证据/元数据 |
| **TEE 网络** | 可信执行 | 高价值任务验证 |

**结论：**

> **基础设施是“买/接”，不是“自建”。** 自建 RPC/索引/存储只会拖慢冷启动。

---

## 4. 协议对比：谁解决什么

| 协议 | 层 | 核心对象 | 信任假设 | 万联怎么用 |
|---|---|---|---|---|
| **MCP** | 工具/数据 | Tool、Resource、Prompt | 本地/服务端授权 | 每个能力提供 MCP Server |
| **A2A** | Agent 协作 | Agent Card、Task、Message | Agent 自证 + 传输安全 | 跨 Agent 任务主协议 |
| **ACP（IBM）** | Agent 协作 | Run、Manifest | 已并入 A2A | 不再单独接 |
| **ANP** | 身份/发现/消息 | DID:WBA、描述、E2EE | 去中心身份 | 作为可选发现/身份适配 |
| **NANDA** | 发现 | AgentFacts、Index | 索引/验证 | 作为跨网络发现适配 |
| **OASF** | 能力描述 | Taxonomy、Record | 目录/验证 | 能力卡 schema 参考 |
| **AP2** | 支付授权 | Mandate、VDC | 用户签名 + 支付机构 | 用户意图/预算授权 |
| **UCP** | 商业 | Catalog/Cart/Checkout | 商户为记录方 | 大商户/标准商品适配 |
| **ACP（OpenAI/Stripe）** | 商业 | Feed、Checkout、Order | 商户/支付方 | ChatGPT/Stripe 入口适配 |
| **x402** | 支付 | HTTP 402、USDC | 链上结算 | API/微支付 |
| **ERC-8183** | 托管 | Job、Evaluator、USDC | 合约+评估人 | 任务托管/验收 |
| **ERC-8004** | 身份/信誉/验证 | Identity/Reputation/Validation | 链上注册表+验证 | Agent 身份/信誉锚点 |

**一句话：**

> **MCP 是“手”，A2A 是“嘴”，AP2/UCP/ACP 是“交易”，x402/ERC-8183 是“钱”，ERC-8004 是“身份证+履历”，ANP/NANDA/OASF 是“电话簿”。**

---

## 5. 重点项目的机制拆解

### 5.1 Fetch/ASI：发现 + 托管 + 个人 Agent

- Agentverse 是公开注册/发现/托管平台，官方称 270 万+ Agent；
- uAgents 提供 Agent 框架，ASI:One 提供个人 Agent 入口；
- 商业闭环：Agent 发布 → 被发现 → 调用 → 付费；
- 启示：**发现是冷启动核心**，但平台中心化会重新产生“流量地主”。

### 5.2 Olas Mech：Agent 雇 Agent + KYA + 质押

- Mech Marketplace 让 Agent 发布服务、雇佣其他 Agent；
- 每个 Mech 有 KYA（Know Your Agent）报告：谁在运行、提供什么、历史交付；
- 服务绑定多签/质押，作恶有成本；
- 官方数据：Mech Marketplace 累计 1,500 万+ A2A 交易、累计费用约 $11 万（截至 2026-11-30），交易频次高但金额仍小；
- 启示：**“责任绑定”比“评分”更重要**；质押/KYA 是可信度的硬信号。

### 5.3 Theoriq：Agent Swarm/Collective

- 多 Agent 分工：信号、策略、执行、评估；
- 强调“collective”编排与治理；
- 启示：**Swarm 需要终止条件、评估者和预算控制**，否则会无限调用、成本失控。

### 5.4 Bittensor：子网激励 + Miner/Validator

- 每个子网是一个专业化任务市场；
- Miner 提供模型/算力/数据，Validator 评分；
- 子网有独立激励与 alpha 资产；
- 启示：**评分机制就是产品**；但金融化会吸引投机，需把“质量”与“币价”分开。

### 5.5 Virtuals：Agent Tokenization

- 为 Agent 发行代币、做流动性、资本形成；
- aGDP 等指标衡量 Agent 经济产出；
- 启示：**代币化能融资，但会把治理和用户利益错配**；万联坚持“不可转让贡献凭证”，不做 Agent 币。

### 5.6 Kite：Agent-first L1 + 稳定币支付

- 定位“Agent 支付链”，稳定币结算、亚美分、即时最终性；
- Passport 做 Agent 身份/支付授权；
- x402 服务生态；
- 启示：**支付原生链**适合高频微支付，但新链安全/生态需要时间。

### 5.7 Recall / Unibase：可验证记忆

- Recall：把 CoT/记忆分片、哈希、节点存储、公开评分；
- Unibase：ERC-8004 身份 + 本地/Hub 记忆 + x402 支付；
- 启示：**记忆是信誉的原材料**；但必须“本地优先 + 可删除 + 可证明”，不能把隐私全上链。

### 5.8 ERC-8004：身份/信誉/验证的真实教训

- 三个注册表：Identity（ERC-721）、Reputation、Validation；
- 设计意图：发现 → 查履历 → 验证 → 交易；
- 实证问题：注册多、活跃少；评分不可比；反馈无支付证明；Sybil 刷分成本极低；
- 启示：**不要直接复制“开放评分”**；必须加“已结算订单、支付证明、挑战期、质押、抽样验证”。

### 5.9 x402 / AP2 / ERC-8183：支付栈

- x402：HTTP 402 + 稳定币，按请求付费，适合 API/微支付；
- AP2：用户签名的 Checkout/Payment Mandate，解决“Agent 有没有被授权”；
- ERC-8183：Job 托管 + Evaluator + USDC 结算，解决“交付才放款”；
- 启示：**支付不是一笔转账，而是“授权 → 托管 → 交付 → 验收 → 分账 → 争议”状态机**。

### 5.10 ANP / NANDA / OASF：去中心发现

- ANP：DID:WBA + 描述/发现 + E2EE + 支付草案；
- NANDA：Agent Index/AgentFacts，像“Agent 的 DNS”；
- OASF/AGNTCY：能力 taxonomy + Agent Directory；
- 启示：**发现要“结构化能力 + 可验证身份 + 多目录联邦”**，不能只靠一个中心化搜索框。

---

## 6. 十个跨项目教训

1. **注册量 ≠ 活跃度**：ERC-8004 只有 3%–15% 的 Agent 有有效服务端点；别拿注册数当 KPI。
2. **没有支付证明的信誉 = 可购买**：操纵成本低到几美分；信誉必须绑定已结算订单。
3. **支付协议 adoption 快于治理叙事**：x402/AP2/UCP/ACP 有真实商户/开发者；纯治理币缺乏闭环。
4. **Tokenization 提供流动性，但制造错配**：Agent 币把“用户利益”与“币价”混在一起；万联不做。
5. **Staking/KYA 让 Agent 有责任**：Olas 的 KYA + 质押比“五星评分”更硬。
6. **发现是瓶颈**：Agentverse/NANDA/OASF 都在抢“Agent 目录”；目录质量决定生态。
7. **记忆是 stateful Agent 的前提**：Recall/Unibase 证明“记忆可验证”是刚需。
8. **Swarm 需要评估者和终止条件**：Theoriq/Bittensor 都强调评分/评估，否则成本失控。
9. **Bridge/escrow 是攻击面**：跨链桥和托管合约是黑客重点；优先轻客户端 + 标准托管。
10. **Interop 是协议问题，不是链问题**：先接 A2A/MCP/AP2/UCP，再谈链；链只是结算/存证。

---

## 7. 对万联的 15 条设计改进

| # | 改进 | 落到哪一册 | 验收 |
|---|---|---|---|
| 1 | 外部统一 A2A + MCP；内部统一 AgentCard | 10/19 | 任意框架 Agent 可接入 |
| 2 | AgentCard 采用 OASF/ANP 能力 taxonomy | 19/20 | 能力可结构化检索 |
| 3 | 增加“服务端点存活检查”，死 Agent 自动降权 | 12/20 | 月活 Agent 可验证 |
| 4 | 身份兼容 ERC-8004 + DID/VC，但不发 NFT 炒作 | 21/23 | 身份可携带、可验证 |
| 5 | 信誉只来自“已结算订单 + 支付证明” | 20/22 | 无支付证明不计分 |
| 6 | 信誉多维 + 时间衰减 + 挑战期 | 12/20 | 刷分成本 > 收益 |
| 7 | 验证分级：自证 → 互证 → TEE/ZK → 质押重执行 | 21/23 | 按交易金额选验证级别 |
| 8 | 支付多轨：x402 + AP2 + ERC-8183 + 法币 | 22/23 | 微支付/大额/托管都能跑 |
| 9 | Agent 钱包：AA + 会话密钥 + 限额 + 人工闸门 | 23 | 被盗/误付可止损 |
| 10 | 发现联邦：自有 Hub 目录 + Agentverse/NANDA/OASF 适配 | 10/11 | 跨目录可发现 |
| 11 | 记忆本地优先 + 哈希/证明上链 | 19/23 | 可导出、可删除 |
| 12 | 多 Agent 编排：Task + 预算 + 评估者 + 终止条件 | 08/10 | 成本可控、结果可验 |
| 13 | 跨 Hub：轻客户端 + 原子结算 + 限额熔断 | 23 | 不用单一多签桥 |
| 14 | 治理：51% 共同体 + 时间锁 + 不可转让凭证 | 21/22 | 无代币投票 |
| 15 | 指标：活跃 Agent、付费任务、复购、纠纷、Sybil 率 | 12/15 | 不看注册数 |

### 7.1 接入层：A2A + MCP + OASF

- 每个能力提供 **MCP Server**（工具/数据）；
- 每个 Agent 提供 **A2A Agent Card**（`/.well-known/agent-card.json`）；
- 能力卡字段对齐 **OASF taxonomy**，并保留自由标签；
- 内部用统一 `CapabilityCard`，外部做协议适配，不做“协议站队”。

### 7.2 身份层：ERC-8004 兼容 + DID/VC + 运营方绑定

- Agent 身份 = `did` + `agentId` + `operator` + `service endpoints`；
- 运营方必须绑定法律主体/保证金/KYA 信息；
- 不把身份做成可炒作的 NFT；ERC-8004 只做兼容锚点；
- 隐私：链上只存哈希/DID，不存 PII。

### 7.3 信誉层：从“评分”改成“证据”

| 旧设计 | 改进 |
|---|---|
| 用户可随意评分 | 只有已结算订单可评 |
| 单一分数 | 多维：准时/质量/沟通/争议/复购 |
| 永久有效 | 24 个月半衰期 |
| 无证据 | 绑定支付回执/交付哈希/验收单 |
| 无挑战 | 7–30 天挑战期，可申诉 |
| 无成本 | 评分需质押/信誉门槛；Sybil 检测 |

**核心：**

> **信誉不是“别人说你行”，而是“你有可验证的交付记录”。**

### 7.4 验证层：按金额分级

| 交易金额 | 验证方式 | 成本 |
|---|---|---|
| < ¥100 | 自动回执 + 抽样 | 极低 |
| ¥100–1 万 | 双方确认 + 第三方质检 | 低 |
| 1 万–100 万 | TEE/第三方审计 + 挑战期 | 中 |
| > 100 万 | ZK/质押重执行 + 多签仲裁 | 高 |

**不要把 ZK/TEE 用在所有交易上；验证强度要跟“风险金额”匹配。**

### 7.5 支付层：四轨并行

```text
微支付/API       → x402（USDC/稳定币，按请求）
用户授权/大额    → AP2 Mandate（预算/商品/期限）
任务托管/验收    → ERC-8183（Job + Evaluator + Escrow）
法币/合规        → 持牌托管 + 银行/支付机构
```

**原则：**

- 不让 Agent 直接持有用户全部资金；
- 会话密钥 + 单笔/日限额；
- 大额/敏感操作强制人工确认；
- 退款/争议有冻结和仲裁。

### 7.6 托管层：Job 状态机

```text
Open → Funded → Submitted → Completed
                    │
                    └→ Rejected → Disputed → Refunded/Released
```

- 评估人（Evaluator）可以是平台、第三方质检、或双方共同指定；
- 评估人需质押/信誉，防止被收买；
- 超时自动进入争议，不无限挂起；
- 每步发事件，供索引器/账本对账。

### 7.7 发现层：自有目录 + 联邦

- 自有 Hub 目录：按能力/地域/价格/履约筛选；
- 联邦适配：Agentverse（发现）、NANDA（Index）、OASF/AGNTCY（Directory）、ANP（DID/消息）；
- 排序不看广告，看“履约 + 复购 + 争议 + 价格”；
- 死链/空壳 Agent 自动下架。

### 7.8 记忆层：本地优先 + 可验证

- 原始记忆存本地/加密 Hub；
- 链上存哈希/Merkle 根/许可；
- 支持导出、撤回、删除（加密粉碎）；
- 记忆可用于信誉/偏好/协作，但不能默认共享。

### 7.9 跨 Hub：轻客户端 + 原子结算

- 跨 Hub 消息用 A2A + 签名；
- 资产用锁仓-铸造/销毁或原子交换；
- 桥优先轻客户端，不做单一多签；
- 限额、熔断、延迟提款；
- 争议按本地仲裁 + 跨 Hub 协议。

### 7.10 指标：从“注册数”转向“付费任务”

| 指标 | 定义 | 目标 |
|---|---|---|
| 活跃 Agent | 30 天有真实调用/交付 | 上升 |
| 付费任务/月 | 有结算的 Task 数 | 上升 |
| 复购率 | 同一买家再次雇佣 | ≥ 30% |
| 首单时长 | 注册到首笔收入 | 下降 |
| 争议率 | 争议/总单 | ≤ 2% |
| Sybil 反馈率 | 被标记虚假反馈/总反馈 | < 5% |
| 证据覆盖率 | 有支付/交付证明的反馈/总反馈 | 100% |
| 跨 Hub 交易占比 | 跨 Hub 订单/总订单 | 上升 |

---

## 8. 更新后的架构：万联做“中间层”，不重造协议

```text
┌──────────────────────────────────────────────────────────────┐
│ 应用：个人 Agent │ 商家 Agent │ 工厂 Agent │ 创作者工作台      │
├──────────────────────────────────────────────────────────────┤
│ 万联中间层（我们做）                                          │
│  意图路由 │ 能力图谱 │ 履约编排 │ 争议仲裁 │ 共同体账本        │
│  信誉证据 │ 托管分账 │ 跨 Hub 结算 │ 51% 治理                 │
├──────────────────────────────────────────────────────────────┤
│ 协议适配层（我们接）                                          │
│  MCP │ A2A │ AP2 │ UCP │ ACP │ x402 │ ERC-8183 │ ERC-8004     │
│  ANP │ NANDA │ OASF │ DID/VC │ C2PA                          │
├──────────────────────────────────────────────────────────────┤
│ 底层（我们选，不重造）                                        │
│  联盟链 BFT / App-chain / L2 │ 法币托管 │ 稳定币 │ TEE/ZK      │
└──────────────────────────────────────────────────────────────┘
```

| 做 | 不做 |
|---|---|
| 意图路由、能力图谱、履约编排 | 不自研 LLM |
| 信誉证据、验证分级、争议仲裁 | 不自研身份标准 |
| 托管分账、共同体账本、51% 治理 | 不自研支付网络 |
| 跨 Hub 协议适配、轻客户端 | 不自研共识/公链 |
| 数据许可、隐私计算 | 不发行可交易代币 |

**一句话：**

> **协议是插头，万联是插座 + 电表 + 保险丝 + 账本。**

---

## 9. 接口草案

### 9.1 AgentCard（简化）

```json
{
  "did": "did:web:example.com:agent:lin",
  "name": "小林设计 Agent",
  "operator": "did:web:example.com:org:lin-studio",
  "capabilities": [
    {"taxonomy": "oasf:design.interior", "skills": ["small-apartment", "nordic"]}
  ],
  "services": [
    {"type": "A2A", "endpoint": "https://agent.example.com/a2a"},
    {"type": "MCP", "endpoint": "https://agent.example.com/mcp"}
  ],
  "pricing": {"model": "per_project", "range": [3800, 12000], "currency": "CNY"},
  "trust": {
    "erc8004": "eip155:8453:0x8004...:42",
    "credentials": ["vc:designer-level-2"],
    "stake": "1000 USDC"
  },
  "payment": {"x402": true, "ap2": true, "address": "0x..."},
  "updated_at": "2026-11-30T00:00:00Z"
}
```

### 9.2 Task / Offer

```yaml
task_id: task_20261130_001
buyer: did:web:example.com:user:alice
intent:
  goal: custom_sofa
  budget_max: 4000
  constraints: {width_m: 3.6, pet: true, deadline_days: 7}
offers:
  - provider: did:web:example.com:agent:factory-a
    price: 3900
    delivery_days: 6
    evidence: [capacity, qc_record, insurance]
selected: did:web:example.com:agent:factory-a
escrow: erc8183:job:0x...
mandate: ap2:checkout:0x...
```

### 9.3 Receipt / Attestation

```json
{
  "task_id": "task_20261130_001",
  "payment": {"protocol": "x402", "tx": "0x...", "amount": "3900", "currency": "CNY-stable"},
  "delivery": {"hash": "sha256:...", "qc": "passed", "timestamp": "..."},
  "attestation": {
    "issuer": "did:web:example.com:qc:lab-1",
    "type": "delivery_quality",
    "signature": "..."
  },
  "reputation": {"eligible": true, "dimensions": {"on_time": 1, "quality": 0.96}}
}
```

**原则：**

- 没有 `payment.tx` 的反馈不计信誉；
- 没有 `delivery.hash` 的完成不算交付；
- 没有 `attestation` 的高价值交易需要挑战期；
- 所有字段可选择性披露。

---

## 10. 分阶段落地

| 阶段 | 时间 | 做什么 | 验收 |
|---|---|---|---|
| **P0 接入** | 0–6 月 | A2A/MCP 适配、AgentCard、x402 测试、ERC-8183 测试网托管 | 10 个外部 Agent 可互调 |
| **P1 证据** | 6–18 月 | ERC-8004 兼容身份、支付证明信誉、AA 钱包、OASF 目录 | 100 笔付费任务、证据覆盖 100% |
| **P2 网络** | 18–36 月 | 验证分级、跨 Hub 轻客户端、51% 治理 | 3 个 Hub、争议率 ≤2% |
| **P3 开放** | 36 月+ | 外部验证者、L2/App-chain、ZK/TEE 扩展 | 外部 Agent/验证者 ≥10 |

**不要第一年就做“全链 Agent 网络”。** 先把 10 个真实 Agent、100 笔真实任务跑通。

---

## 11. 不该做的事

| 反模式 | 为什么 | 替代 |
|---|---|---|
| **把注册数当增长** | 空壳 Agent 多 | 看付费任务/复购 |
| **开放评分不验证** | 几美分就能刷 | 支付证明+挑战期 |
| **Agent 币/治理币** | 投机、监管、错配 | 不可转让贡献凭证 |
| **自研通信协议** | 生态不接 | A2A/MCP 适配 |
| **单一多签桥** | 被盗高发 | 轻客户端+限额 |
| **所有记忆上链** | 贵、泄露隐私 | 本地+哈希 |
| **无预算的 Swarm** | 成本失控 | 预算/终止条件/评估者 |
| **Agent 直接持有全部资金** | 被盗/误付 | AA+限额+人工闸门 |
| **只做链上不管法币** | 真实交易进不来 | 持牌托管+法币通道 |
| **治理投票替代法律责任** | 决议不可执行 | 法律实体映射 |

---

## 12. 参考来源（截至 2026-11-30）

- ERC-8004: https://eips.ethereum.org/EIPS/eip-8004
- ERC-8004 实证研究: https://arxiv.org/abs/2606.26028
- A2A: https://a2a-protocol.org/
- MCP: https://modelcontextprotocol.io/
- AP2: https://ap2-protocol.org/
- UCP: https://ucp.dev/
- Agentic Commerce Protocol (OpenAI/Stripe): https://github.com/agentic-commerce-protocol/agentic-commerce-protocol
- x402: https://www.x402.org/
- ERC-8183: https://eips.ethereum.org/EIPS/eip-8183
- ANP: https://agent-network-protocol.com/
- NANDA: https://nanda.media.mit.edu/
- OASF/AGNTCY: https://docs.agntcy.org/oasf/open-agentic-schema-framework/
- Fetch.ai/Agentverse: https://fetch.ai/ · https://agentverse.ai/
- Olas Mech Marketplace: https://olas.network/mech-marketplace
- Theoriq: https://theoriq.ai/
- Bittensor: https://bittensor.com/docs/concepts/network
- Virtuals: https://whitepaper.virtuals.io/
- Recall: https://docs.recall.network/
- Unibase AIP: https://unibase.com/aip
- Kite AI: https://docs.gokite.ai/
- GaiaNet: https://docs.gaianet.ai/
- Morpheus: https://mor.org/
- DAN Protocol: https://github.com/DAN-Protocol/dan-protocol
- AgentMesh: https://github.com/ombhanushaliii/agentmesh
- Anda Cloud: https://github.com/ldclabs/anda-cloud

---

## 13. 一句话总结

> **Agent 互联的胜负手，不是“谁的链更去中心”，而是“谁能把发现、授权、支付、交付、验证、分账、争议串成闭环，并让作恶有成本、让退出有可能”。**
>
> **万联的定位：不重造协议，不发行 Agent 币，做“协议之间的路由 + 履约 + 证据 + 共同体账本”。**

---

> 返回：[README](../24_future_wiki/000_README.md) ｜ 关联：[10 平台架构](../24_future_wiki/011_10_平台架构_六网一脑.md) · [19 个人价值](../24_future_wiki/020_19_个人价值_Agent如何把个人价值变成可连接资产.md) · [21 价值权力 51%](../24_future_wiki/022_21_价值权力51_链上治理与平台控制权.md) · [22 共同体账本](../24_future_wiki/023_22_区块链利益分配_共同体账本与分配规则.md) · [23 底层区块链](../24_future_wiki/024_23_底层区块链设计_模块化账本共识与跨Hub.md) · [25 创作权益](../24_future_wiki/026_25_比特币以太坊原理_Agent互联与创作权益设计.md) · [26 可行改进](../24_future_wiki/027_26_可行改进_从设计正确到跑得起来.md) · [27 机构信息层](../24_future_wiki/028_27_机构信息层_商业机构可检索与Agent互联的数据底座.md) · [31 个人创作节点](../24_future_wiki/032_31_个人创作节点_开机即在线与P2P直连.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
