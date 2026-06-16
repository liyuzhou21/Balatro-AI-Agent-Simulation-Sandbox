# Balatro Section 9 AI Agent Simulation Sandbox

这个小工程用于复现报告第 9 节中的 4 张模拟验证图表：

1. `figures/ante_pressure.png`：Ante Pressure vs Build Growth
2. `figures/flush_consistency.png`：Flush consistency from suit density
3. `figures/agent_clear_rate.png`：Simulated agent clear rate by scenario
4. `figures/risk_score_tradeoff.png`：Output ceiling vs stability risk

它不是对《Balatro》完整战斗过程的逐帧/逐手牌仿真，而是一个面向策划验证的抽象 Agent 模型，用来比较不同玩家策略、不同设计情景下的成长曲线、稳定性与失败风险。

## 目录结构

```text
balatro_agent_sim_section9/
├── README.md
├── requirements.txt
├── data/
│   ├── agents.json
│   ├── scenarios.json
│   └── archetypes.json
├── src/balatro_agent_sim/
│   ├── __init__.py
│   ├── engine.py
│   └── plots.py
├── scripts/
│   ├── run_agent_experiments.py
│   ├── generate_section9_figures.py
│   └── reproduce_section9.py
├── experiments/
└── figures/
```

## 快速复现

在工程根目录运行：

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/reproduce_section9.py
```

运行后会生成：

- `experiments/agent_clear_rates.json`
- `experiments/agent_clear_rates.csv`
- `experiments/risk_score_tradeoff.csv`
- `experiments/build_growth.csv`
- `experiments/flush_consistency.csv`
- `figures/ante_pressure.png`
- `figures/flush_consistency.png`
- `figures/agent_clear_rate.png`
- `figures/risk_score_tradeoff.png`

## 单独运行

只生成实验数据：

```bash
python scripts/run_agent_experiments.py
```

只生成图表：

```bash
python scripts/generate_section9_figures.py
```

使用随机 Monte Carlo 版本：

```bash
python scripts/run_agent_experiments.py --mode monte_carlo --episodes 5000 --seed 42
python scripts/generate_section9_figures.py
```

## 设计说明

### 1. Ante Pressure vs Build Growth

`engine.build_growth_table()` 生成 Ante 1–8 下的 Boss 分数门槛与三类构筑成长曲线，对应图题与 caption 统一为 **Ante Pressure vs Build Growth**：

- Linear build：主要依赖固定 +Chips / +Mult，后期容易掉队。
- Balanced build：兼顾稳定性和乘法成长，能勉强跟上后期压力。
- Multiplicative build：前期不一定稳定，但成型后上限迅速抬高。

### 2. 同花稳定性

`engine.flush_consistency_table()` 使用超几何分布计算：在 52 张牌组中，目标花色数量为 `k` 时，8 张起手牌里至少 5 张为目标花色的概率。

### 3. Agent 通关率

Agent 是抽象玩家画像，而不是完整规则 AI。默认配置在 `data/agents.json` 中。通关率由以下参数决定：

- `base_clear_rate`：基础情景下的 Ante 8 通关率。
- `review_gain`：复盘面板带来的学习收益。
- `safety_gain`：轻量风险提示带来的稳定性收益。

默认图表使用确定性期望值，方便和报告图一致。随机 Monte Carlo 模式会把期望通关率当作 `p(clear)` 进行抽样。

### 4. 输出上限与失败风险

`data/archetypes.json` 描述不同路线的平均输出/门槛比与失败率，用于验证高上限路线是否承担相应风险，以及系统是否出现“单一最优解”。

## 和报告第 9 节的对应关系

- 图 1 对应 `plot_build_growth()`
- 图 2 对应 `plot_flush_consistency()`
- 图 3 对应 `plot_agent_clear_rates()`
- 图 4 对应 `plot_risk_score_tradeoff()`

所有默认数值都集中在 `engine.py` 和 `data/*.json`，便于你本地调整参数后重新生成图表。
