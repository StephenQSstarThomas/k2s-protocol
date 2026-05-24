---
k2s_version: 1
bundle:
  name: collider-agent
  title: Collider Physics Agent
  domain: high-energy physics phenomenology
  description: Lagrangian-to-figure collider physics workflow automation.
research:
  enabled: true
  max_sources_per_skill: 5
skills:
  - name: feynrules-model-generator
    summary: Generate a FeynRules .fr model file from a LaTeX Lagrangian
    triggers:
      - "user provides a Lagrangian in LaTeX and wants a .fr model"
      - "convert symbolic interactions into FeynRules form"
    do_not_trigger:
      - "user only wants to run an existing UFO model"
    knowledge_refs: ["#1-feynrules"]
    execution: llm
    references: true
    templates: ["skeleton.fr"]
    inputs:
      - "natural-language / LaTeX Lagrangian"
      - "particle content, quantum numbers, coupling names"
      - "index conventions (spinor, flavor, color)"
    outputs:
      - "models/<Model>.fr"
  - name: madgraph-simulator
    summary: Run MadGraph5 event generation from a process script
    triggers:
      - "generate Monte Carlo events"
      - "run MadGraph for a process"
    knowledge_refs: ["#2-madgraph"]
    execution: cli
    references: true
    inputs:
      - "UFO model directory"
      - "process string (e.g. p p > e+ e-)"
      - "collider settings (energy, nevents) and card edits"
    outputs:
      - "events/<process>/Events/run_XX/unweighted_events.lhe.gz"
agents:
  - name: model-generator
    role: Build a physics model from a Lagrangian
    use_when: "the user provides a Lagrangian and needs a model for simulation"
    skills: [feynrules-model-generator]
    progress_file: progress/step1_model.md
  - name: collider-simulator
    role: Generate Monte Carlo events with MadGraph5
    use_when: "a model is ready and the user wants to run event generation"
    skills: [madgraph-simulator]
    progress_file: progress/step2_events.md
orchestrator:
  name: pheno-pipeline-orchestrator
  summary: Orchestrate the Lagrangian-to-events collider pipeline
  pipeline: [model-generator, collider-simulator]
  incremental: true
workflow:
  name: paper-reproduction
  sections: [Target, Model, Process, Analysis, Output]
  example: true
---

# Domain Knowledge → Agent Skill Markdown

> Source: `example-of-given-domain-knowledge.pdf`  
> Purpose: 将原始 domain knowledge 转换为便于 Codex / Claude Code / agent skills 阅读和执行的 Markdown。  
> Scope: FeynRules, MadGraph, Pythia, Delphes, MadAnalysis 及其工作流示例。

---

## 0. 可抽取的 Agent Skill 范式

### 0.1 Package Knowledge Card 范式

适用于把一个科学计算/仿真工具包转成 agent 可读知识卡。

```markdown
## <PackageName>

### 基本介绍
- 官网：
- 下载地址：
- Wiki / 文档：
- Issue / bugs / questions：

### 功能
- 输入：
- 输出：
- 典型用途：
- 可调用的下游/上游工具：

### 程序形态
- CLI / Mathematica package / C++ framework / Python package / notebook / script：
- 主要入口命令：

### 示例
- 最小示例：
- 详细示例：
- 官方示例：
- 项目内示例：

### 安装
1. ...
2. ...

### 运行流程
1. ...
2. ...

### 重要文件
- `<path>`：用途
- `<path>`：用途

### 常见注意事项
- ...
```

---

### 0.2 Physics Model → Code Mapping 范式

适用于把自然语言/公式中的 Lagrangian 或 physics model 转成 FeynRules 等程序可读形式。

```markdown
## Model Mapping: <ModelName>

### Natural-language / symbolic Lagrangian

```tex
<LaTeX Lagrangian>
```

### FeynRules `.fr` implementation

```mathematica
<Mathematica / FeynRules code>
```

### Symbol Mapping Table

| 公式符号 | 程序符号 | 说明 |
|---|---|---|
| `<symbol>` | `<program symbol>` | `<meaning, indices, dimensions, conventions>` |

### Implementation Notes
- 指标约定：
- spinor 指标：
- flavor 指标：
- color 指标：
- 是否需要显式求和：
- 依赖的内置定义：
```

---

### 0.3 CLI Workflow Skill 范式

适用于 MadGraph / MadAnalysis 这类交互式 CLI 工具。

```markdown
## CLI Workflow: <ToolName>

### One-shot Script Mode

```bash
<ToolCommand> <script_file>
```

### Interactive Mode

```text
<ToolCommand>
<command 1>
<command 2>
...
```

### Expected Outputs

| 输出路径 | 含义 | 是否需要用户修改 |
|---|---|---|
| `<path>` | `<meaning>` | yes/no |

### Validation
- 命令能进入 CLI 即代表基础安装成功。
- 生成目标目录/目标可执行文件即代表 workflow 成功到达某阶段。
```

---

### 0.4 Simulation Project Directory 范式

适用于让 agent 认识仿真项目中哪些文件应编辑、哪些文件是备份、哪些文件是输出。

```markdown
## Simulation Project Directory

### Cards
- `Cards/proc_card_mg5.dat`: process and output information.
- `Cards/param_card.dat`: model parameters; usually edited by user.
- `Cards/param_card_default.dat`: backup; usually inactive.
- `Cards/run_card.dat`: collider and cut settings; usually edited by user.
- `Cards/run_card_default.dat`: backup; usually inactive.

### Events
- `Events/run_xx/unweighted_events.lhe.gz`: generated events.
- `Events/run_xx/run_xx_tag_1_banner.txt`: run metadata and parameters.
```

---

### 0.5 Expert Analysis Skill 范式

适用于 MadAnalysis expert mode 这种“创建项目 → 修改 C++ → 加输入事件列表 → 编译 → 运行”的工作流。

```markdown
## Expert Analysis Workflow

### Create Analysis Project

```bash
./bin/ma5 -e <analysis_dir> <analysis_name>
```

### Main Analysis Code

- `<analysis_dir>/Build/SampleAnalyzer/User/Analyzer/<analysis_name>.cpp`
- `<analysis_dir>/Build/SampleAnalyzer/User/Analyzer/<analysis_name>.h`

### Input Event Lists

- `<analysis_dir>/Input/<sample>.list`

Each `.list` file contains paths to event files such as `.lhe`, `.lhe.gz`, `.root`.

### Build

```bash
cd <analysis_dir>/Build
source setup.sh
make
```

### Run

```bash
./MadAnalysis5job ../Input/<sample>.list
```

### Run All

```bash
chmod +x auto_run.sh
./auto_run.sh
```
```

---

# 1. FeynRules

## 1.1 基本介绍

- 官网：<https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki>
- 功能：
  - 把一个物理模型的 Lagrangian 转化为可以被其它程序包（如 MadGraph）识别的模型文件。
- 程序：
  - Mathematica 程序包。
- 输入：
  - 用户需要根据 FeynRules 程序包中定义的规则，将 Lagrangian 转变为可以被 FeynRules 识别的文件，即 `.fr` 模型文件。
  - 例子：待添加。
- 输出：
  - FeynRules 可以根据 QFT 的方法，根据输入的 `.fr` 文件计算相应的 Feynman 规则，并输出为可以被其它程序识别的模型文件。
  - 常用输出格式包括：
    - `UFO` (`Universal FeynRules Output`)：可以被 MadGraph 调用。
    - `WriteFeynArtsOutput`：包含 `.gen`, `.mod`, `.pars` 的文件夹，可以被 FeynArts 调用。

---

## 1.2 示例：一个详细的例子

这个例子包含：

1. 一个 FeynRules 的 `.fr` 模型文件。
2. 利用此文件生成 UFO 模型的 Mathematica 文件。

### 1.2.1 `.fr` 模型文件

- 文件：<https://github.com/HET-AGI/Workflow-Example/blob/main/model/FR_model/Scalar_Model.fr>

说明：

- 模型文件中每行代码都已经给了详细注释。
- 最后 Lagrangian 定义分为三个部分，下面分别说明。

---

## 1.3 Lagrangian 第一部分：带电轻子相互作用

### 自然语言表述的 Lagrangian

```tex
\mathcal{L}^{l}
=
-\frac{1}{\sqrt{2}} S
\left(
y^{l}_{L,ij}\bar{l}_{i}P_{L}l_{j}
+
y^{l}_{R,ij}\bar{l}_{i}P_{R}l_{j}
\right)
```

### FeynRules `.fr` 文件中的代码

```mathematica
LSL := -1/Sqrt[2] * H0 * ( lbar[sp1, ii].l[sp2, jj] ) *
  (YLLe[ii, jj]*ProjM[sp1, sp2] + YLRe[ii, jj]*ProjP[sp1, sp2]);
```

### 自然语言和 FeynRules 约定对照表

| 公式符号 | 程序符号 | 说明 |
|---|---|---|
| `S` | `H0` | 新物理模型中的标量新粒子。该符号的约定见 `Scalar_Model.fr` 文件。 |
| `l_i` | `l[sp, ii]` | 带电轻子。指标 `i` 为轻子的味指标，即 `l1, l2, l3` 分别为 `e, μ, τ`。程序中的味指标为第 2 个变量。注意：这里的 `l_i`（例如 `μ`）其实是一个 `4 × 1` 的列矩阵，即 fermion spinor。在程序中，spinor 的指标通常需要明显指定，例如第一个指标 `sp` 就是 spinor 指标。严格来说，程序中也可不指定 spinor 指标，但可能报错。符号 `l` 是在 FeynRules 程序包自带的 `SM.fr` 中定义的。 |
| `\bar{l}_i` | `lbar[sp, ii]` | `\bar{l}_i ≡ l_i^\dagger γ_0`，是一个 `1 × 4` 的行矩阵。 |
| `P_L` | `ProjM[sp1, sp2]` | 左手投影算符 `P_L ≡ (1 - γ^5)/2`，为旋量空间中的 `4 × 4` 矩阵。`sp1`, `sp2` 为旋量空间中的指标。 |
| `P_R` | `ProjP[sp1, sp2]` | 右手投影算符 `P_R ≡ (1 + γ^5)/2`，约定与左手类似。 |

---

## 1.4 Lagrangian 第二部分：上行夸克相互作用

### 自然语言表述的 Lagrangian

```tex
\mathcal{L}^{u}
=
-\frac{1}{\sqrt{2}} S
\left(
y^{u}_{L,ij}\bar{u}_{i}P_{L}u_{j}
+
y^{u}_{R,ij}\bar{u}_{i}P_{R}u_{j}
\right)
```

### FeynRules `.fr` 文件中的代码

```mathematica
LSQu:= -1/Sqrt[2] * H0 * ( uqbar[sp1, ii, cc].uq[sp2, jj, cc] ) *
  (YQLu[ii, jj]*ProjM[sp1, sp2] + YQRu[ii, jj]*ProjP[sp1, sp2]);
```

### 自然语言和 FeynRules 约定对照表

| 公式符号 | 程序符号 | 说明 |
|---|---|---|
| `u_i` | `uq[sp, ii, cc]` | 上行夸克。指标 `i` 为上行夸克的味指标，即 `u1, u2, u3` 分别为 `u, c, t`。其它部分与轻子 `l_i` 类似，符号 `u` / `uq` 相关定义来自 FeynRules 程序包自带的 `SM.fr`。需要注意的是，夸克是带颜色的，所有 `uq` 还额外有一个 `cc` 指标表示颜色，这是与轻子 `l` 的一个区别。 |
| `\bar{u}_i` | `uqbar[sp, ii, cc]` | `\bar{u}_i ≡ u_i^\dagger γ_0`，是一个 `1 × 4` 的行矩阵。 |
| color index | `cc` | 当新物理的相互作用与颜色无关时，文本中通常无需明显写出夸克场的颜色指标，所以只写 `u_i`。若严格写出，应理解为对颜色指标求和，例如 `\sum_{c=1}^{3}\bar{u}_{i,c}P_Lu_{j,c}`。 |

---

## 1.5 Lagrangian 第三部分：下行夸克相互作用

### 自然语言表述的 Lagrangian

```tex
\mathcal{L}^{d}
=
-\frac{1}{\sqrt{2}} S
\left(
y^{d}_{L,ij}\bar{d}_{i}P_{L}d_{j}
+
y^{d}_{R,ij}\bar{d}_{i}P_{R}d_{j}
\right)
```

### FeynRules `.fr` 文件中的代码

```mathematica
LSQd:= -1/Sqrt[2] * H0 * ( dqbar[sp1, ii, cc].dq[sp2, jj, cc] ) *
  (YQLd[ii, jj]*ProjM[sp1, sp2] + YQRd[ii, jj]*ProjP[sp1, sp2]);;
```

### 自然语言和 FeynRules 约定对照表

下行夸克部分的对照表与第二部分，即上行夸克部分，类似。

| 公式符号 | 程序符号 | 说明 |
|---|---|---|
| `d_i` | `dq[sp, ii, cc]` | 下行夸克。与 `uq[sp, ii, cc]` 类似，包含 spinor 指标、味指标和颜色指标。 |
| `\bar{d}_i` | `dqbar[sp, ii, cc]` | 下行夸克的 Dirac 共轭。 |
| color index | `cc` | 颜色指标；若文本公式不显式写出颜色指标，程序实现中仍可能需要在夸克场上显式保留 `cc`。 |

---

## 1.6 Mathematica 文件

- Notebook 文件：<https://github.com/HET-AGI/Workflow-Example/blob/main/model/gen.nb>
  - 通过 FeynRules 程序包生成 UFO 等模型文件的 Mathematica notebook 文档。
- 脚本文件：<https://github.com/HET-AGI/Workflow-Example/blob/main/model/gen.wls>
  - `gen.nb` 的脚本化文件。

### 运行方法

方法 1：

```bash
wolframscript -f gen.wls
```

注：`wolframscript` 对应路径示例：

```text
/Applications/Mathematica.app/Contents/MacOS/wolframscript
```

方法 2：

```bash
chmod +x gen.wls
./gen.wls
```

---

## 1.7 FeynRules 其它例子

FeynRules 官网给出了包含很多模型的数据库。下面是一些简单的例子，按照从简单到复杂排序：

- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/Top-Philic-Zprime>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/Wprime>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/StandardModelScalars>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/368sextets>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/FourthGeneration>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/DY-SM>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/DMsimp>
- <https://cp3.irmp.ucl.ac.be/projects/feynrules/wiki/VLQ>

---

# 2. MadGraph

## 2.1 简介

- 官网：<http://madgraph.phys.ucl.ac.be>
- 下载地址：<https://launchpad.net/mg5amcnlo/+download>
- Wiki：<https://cp3.irmp.ucl.ac.be/projects/madgraph/>
- Bugs / questions：<https://launchpad.net/mg5amcnlo>

---

## 2.2 入门教程

- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/MGTutorial>
  - 该链接包含很多教程。其中相对完整的列在示例部分。
- <https://github.com/govoni/MadgraphTutorial/tree/master>

---

## 2.3 示例

下面是一些已经写成脚本形式的例子：

- <https://github.com/HET-AGI/Workflow-Example/tree/main/simulation/3l%2B1b%2Bnj%4014TeV>
- <https://github.com/HET-AGI/Workflow-Example/tree/main/simulation/scalar-3l%2B1b%2Bnj%4014TeV>

这些脚本都可以通过如下命令直接运行：

```bash
mg5_aMC script.dat
```

说明：待添加。

---

## 2.4 MadGraph 其它例子

- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/Cargese2010>
- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/IPMUYITPMCSchool2011>
- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/SchoolTaipei2>
- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/MC4BSM2017>
- <https://cp3.irmp.ucl.ac.be/projects/madgraph/wiki/MCNET2017>
- <https://github.com/alecandido/madgraph_exam>

---

## 2.5 安装：MadGraph

### 1. 下载

在 Launchpad 上点击下载，或者使用：

```bash
wget https://launchpad.net/mg5amcnlo/3.0/3.6.x/+download/MG5_aMC_v3.6.6.tar.gz
```

### 2. 解压

```bash
tar -xzpvf MG5_aMC_v3.6.6.tar.gz
```

### 3. 进入解压后的目录并运行

```bash
./bin/mg5_aMC
```

成功运行即代表安装完成。

### 4. 添加环境变量（非必须）

下面以 Linux 系统为例：

```bash
echo 'export PATH="/home/y/opt/MG5_aMC_v3_6_6/bin:$PATH"' >> ~/.bashrc
```

其中：

```text
/home/y/opt/MG5_aMC_v3_6_6
```

为 MadGraph 的安装目录。

然后运行：

```bash
source ~/.bashrc
mg5_aMC
```

成功运行即代表环境变量添加完成。

注：第 4 步非必须，但会方便后续使用。

---

## 2.6 在 MadGraph 下安装 Pythia

```text
mg5_aMC
install pythia8
```

说明：

- 安装过程中若提示安装 `LHAPDF`，选择安装。
- 这一步需要下载一些文件，网速慢的话会花较长时间。

---

## 2.7 在 MadGraph 下安装 Delphes

```text
mg5_aMC
install Delphes
```

---

## 2.8 MadGraph 运行流程

下面是通常的运行流程。

### 1. 进入 MadGraph

```bash
mg5_aMC
```

### 2. 导入模型

```text
import model modelname
```

说明：

- `modelname` 为模型文件的名字，例如 `sm`。

### 3. 生成物理过程

```text
generate p p > e+ e-
```

说明：

- 这里写需要生成的物理过程。

### 4. 输出项目目录

```text
output project_dir
```

说明：

- 若 `project_dir` 为文件夹名（如 `pp_tt`），则在 MadGraph 目录下建立项目文件夹。
- 若 `project_dir` 为包含路径的文件夹，则会在对应路径下建立项目文件夹。
- 项目文件夹下包含所有相关信息和文件。

### 5. 启动运行

```text
launch
```

说明：

- 若 `launch dir`，会运行 `project_dir` 下的项目文件夹，根据：
  - `proc_card_mg5.data`
  - `run_card.dat`
  - `param_card.dat`
  - 等文件来生成事例。

上述命令也可以写成脚本，然后通过如下方式运行：

```bash
mg5_aMC script_name
```

---

## 2.9 MadGraph 重要文件

MadGraph 运行后会在 `project_dir` 下生成一系列文件。下面是一些重要文件说明。

| 路径 | 说明 |
|---|---|
| `/Cards/proc_card_mg5.dat` | 包含运行时的一些信息，例如物理过程信息和输出路径信息。 |
| `/Cards/param_card.dat` | 模型参数，包括标准模型中各粒子的质量和耦合，以及新物理模型中新粒子的质量和耦合。 |
| `/Cards/param_card_default.dat` | `param_card.dat` 的备份文件，通常不生效。 |
| `/Cards/run_card.dat` | 与对撞机相关的各类参数，例如对撞机能量、粒子动量 cut 等。 |
| `/Cards/run_card_default.dat` | `run_card.dat` 的备份文件，通常不生效。 |
| `/Events/run_xx/` | 每次运行 `launch` 后自动创建，用于存放生成的事例。 |
| `/Events/run_xx/unweighted_events.lhe.gz` | 生成的事例。 |
| `/Events/run_xx/run_xx_tag_1_banner.txt` | 记录该事例对应的运行参数，包括 `param_card.dat` 和 `run_card.dat` 中的参数。 |

### `/Cards/proc_card_mg5.dat` 示例内容

```text
generate p p > mu+ mu-
output /storage/y/tcS/mu_mu_test
```

### `/Cards/param_card.dat` 注意事项

该文件中的新物理模型参数，例如新粒子的质量，通常需要用户根据物理考虑来进行设定。

---

# 3. PYTHIA

- 官网：<https://pythia.org>

在本文档上下文中，PYTHIA 主要作为 MadGraph 下可安装的 shower / event generation 相关工具出现。

---

# 4. Delphes

原始文档中此部分只有标题，具体说明待补充。

在本文档上下文中，Delphes 主要作为 MadGraph 下可安装的 detector simulation 相关工具出现。

---

# 5. MadAnalysis

## 5.1 简介

- 官网：
  - <https://madanalysis.irmp.ucl.ac.be>
  - <https://github.com/MadAnalysis/madanalysis5>
- 安装：
  - 方法见链接。
  - 安装前请按链接检查是否满足安装要求。

---

## 5.2 使用手册

MadAnalysis 分为两种模式：

1. `normal` 模式（默认）
   - 可以直接在 MadAnalysis 中用一些简单命令完成分析。
2. `expert` 模式
   - 需要手动编写 C++ 代码。
   - 相对复杂。
   - 也是比较常用的模式。

使用文档可以看官网中的：

- Reference cards
- Documentation

此外，下面两个入门材料也是很好的参考：

- `tutorial_Araz.pdf`
- `tutorial_Conte_Fuks.pdf`

---

## 5.3 示例

- 文件：<https://github.com/HET-AGI/Workflow-Example/tree/main/analysis/scalar/analysis_3l>
  - 因为事例文件太大，原文说明稍后想办法上传。
- 说明：
  - 这是文章 `2501.07341` 中分析 3 轻子末态信号的 MadAnalysis 分析文件。
  - 它使用的是 MadAnalysis 的 `expert` 模式。
  - 下面介绍该分析文件是如何创建、编译和运行的。

---

## 5.4 新建分析文件

### 创建项目文件

执行下面命令创建项目文件：

```bash
./bin/ma5 -e analysis/scalar/analysis_3l analysis_3l
```

参数说明：

- `analysis/scalar/analysis_3l`
  - 用于存放分析文件的文件夹。
  - 如果文件夹 `analysis_3l` 已经存在，则运行后会提示是否删除该文件夹（选择 `Y`）。
- `analysis_3l`
  - 分析名称。
  - MadAnalysis 会在分析文件中建立同名的 class。
  - 所以这个名称要符合 C++ 命名规范，例如不能以数字开头。

---

## 5.5 编写分析程序

修改以下文件：

```text
Build/SampleAnalyzer/User/Analyzer/analysis_3l.cpp
Build/SampleAnalyzer/User/Analyzer/analysis_3l.h
```

说明：

- 它们是主要的分析程序。
- 包含所有分析逻辑。

---

## 5.6 添加事例文件

在 `Input` 文件夹下添加事例文件列表，例如：

```text
bg-tt.list
```

`.list` 文件中列出所有要分析的事件文件路径，例如：

```text
/storage/y/tcS/simulation/scalar-3l+1b+nj@14TeV/events/dec-tcs/Events/run_01/unweighted_events.lhe.gz
```

可列出的事件文件格式包括：

- `.lhe`
- `.lhe.gz`
- `.root`

---

## 5.7 编译

### 1. 进入编译目录

进入包含构建脚本的工作目录：

```bash
cd analysis/scalar/analysis_3l/Build
```

### 2. 加载环境变量

通过下列命令配置 `MA5_BASE`、`ROOT` 和 `FastJet` 等依赖库的路径：

```bash
source setup.sh
```

可以先运行：

```bash
echo $SHELL
```

判断 shell 类型：

- 若返回 `/bin/bash`、`/bin/zsh` 或 `sh`，则运行：

```bash
source setup.sh
```

- 若返回 `/bin/csh` 或 `/bin/tcsh`，则需运行：

```bash
source setup.csh
```

### 3. 编译

在 `Build` 目录下执行：

```bash
make
```

说明：

- 这将生成可执行文件，通常名为 `SampleAnalyzer`。
- 如果修改了分析代码，必须重新运行此步骤。

如果需要清理后重新编译：

```bash
make clean && make
```

---

## 5.8 运行

### 运行单个分析

在 `Build` 目录中运行：

```bash
./MadAnalysis5job ../Input/bg-tt.list
```

或：

```bash
source setup.sh && ./MadAnalysis5job ../Input/bg-tt.list
```

原文中还出现了如下形式：

```bash
source setup.sh && ./MadAnalysis5job ../Input/bg-tt.list /
```

---

### 运行全部分析

脚本 `auto_run.sh` 会自动对 `Input` 目录下的所有文件执行分析。可以按如下方式运行：

```bash
chmod +x auto_run.sh
./auto_run.sh
```

---

# 6. Suggested Agent Skills Derived from This Knowledge

## 6.1 Skill: Generate FeynRules Model Skeleton

### Trigger

User asks to implement a Lagrangian in FeynRules or convert symbolic interactions into `.fr`.

### Inputs

- Natural-language Lagrangian.
- Particle content.
- Coupling names.
- Index conventions: spinor, flavor, color.
- Existing model file conventions, especially field names such as `H0`, `l`, `uq`, `dq`.

### Procedure

1. Identify each interaction term in the Lagrangian.
2. For each field, map physics notation to FeynRules symbol.
3. Explicitly include spinor indices where needed.
4. Explicitly include color indices for quark fields.
5. Use `ProjM[sp1, sp2]` for `P_L`.
6. Use `ProjP[sp1, sp2]` for `P_R`.
7. Write each term as a Mathematica assignment, e.g. `LSL := ...`.
8. If target output is MadGraph, ensure UFO generation is included in the Mathematica script.

### Output

- `.fr` code block.
- Symbol mapping table.
- Notes on assumptions.

---

## 6.2 Skill: Generate UFO with FeynRules

### Trigger

User has a `.fr` model and wants to generate a UFO model.

### Inputs

- Path to `.fr` model.
- FeynRules installation path.
- Mathematica / wolframscript availability.
- Desired output format: UFO or FeynArts.

### Procedure

1. Prepare `gen.nb` or `gen.wls`.
2. Load FeynRules.
3. Load the model file.
4. Compute Feynman rules.
5. Write UFO output.
6. Run either:

```bash
wolframscript -f gen.wls
```

or:

```bash
chmod +x gen.wls
./gen.wls
```

### Output

- UFO model directory.
- If requested, FeynArts output directory with `.gen`, `.mod`, `.pars`.

---

## 6.3 Skill: Run MadGraph Simulation from Script

### Trigger

User provides a MadGraph process or a `script.dat`.

### Inputs

- Model name, e.g. `sm` or custom UFO model.
- Process, e.g. `p p > e+ e-`.
- Output directory.
- Run card edits.
- Param card edits.

### Procedure

1. Create a MadGraph script containing:

```text
import model <modelname>
generate <process>
output <project_dir>
launch
```

2. Run:

```bash
mg5_aMC script.dat
```

3. Inspect key files:
   - `Cards/proc_card_mg5.dat`
   - `Cards/param_card.dat`
   - `Cards/run_card.dat`
   - `Events/run_xx/unweighted_events.lhe.gz`
   - `Events/run_xx/run_xx_tag_1_banner.txt`

### Output

- Generated events.
- Run metadata.
- Any edited cards.

---

## 6.4 Skill: Install MadGraph + Optional Pythia/Delphes

### Trigger

User asks to install MadGraph, Pythia8, or Delphes.

### Procedure

```bash
wget https://launchpad.net/mg5amcnlo/3.0/3.6.x/+download/MG5_aMC_v3.6.6.tar.gz
tar -xzpvf MG5_aMC_v3.6.6.tar.gz
cd MG5_aMC_v3_6_6
./bin/mg5_aMC
```

Optional PATH:

```bash
echo 'export PATH="/home/y/opt/MG5_aMC_v3_6_6/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
mg5_aMC
```

Install Pythia8:

```text
mg5_aMC
install pythia8
```

Install Delphes:

```text
mg5_aMC
install Delphes
```

### Validation

- `./bin/mg5_aMC` starts successfully.
- `mg5_aMC` works after PATH is configured.

---

## 6.5 Skill: Create and Run MadAnalysis Expert Analysis

### Trigger

User wants an expert-mode analysis or has event files to analyze with MadAnalysis.

### Inputs

- Analysis directory.
- Analysis name.
- Event files.
- C++ selection logic.

### Procedure

Create project:

```bash
./bin/ma5 -e analysis/scalar/analysis_3l analysis_3l
```

Edit:

```text
Build/SampleAnalyzer/User/Analyzer/analysis_3l.cpp
Build/SampleAnalyzer/User/Analyzer/analysis_3l.h
```

Add event list:

```text
Input/bg-tt.list
```

Compile:

```bash
cd analysis/scalar/analysis_3l/Build
source setup.sh
make
```

Run:

```bash
./MadAnalysis5job ../Input/bg-tt.list
```

Run all:

```bash
chmod +x auto_run.sh
./auto_run.sh
```

### Validation

- `make` completes.
- `SampleAnalyzer` or equivalent executable is generated.
- `MadAnalysis5job` runs against `.list` input.
