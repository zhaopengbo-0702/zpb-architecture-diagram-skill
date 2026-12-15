# zpb-architecture-diagram-skill

面向科研论文（IEEE / Elsevier / Nature 子刊及 NeurIPS / ICLR / AAAI 等顶会）的**模型架构图与方法总览图（Model Architecture / Framework Diagram）绘制及精修 Skill**。

本技能完整沉淀自 **24 轮连续顶刊级架构图打磨实战**：以 Python 参数化 SVG 作为单源真值，自动调用原生 LaTeX（`mathptmx` + `dvisvgm`）将全图所有数学符号与公式无字体依赖矢量转曲，经 Headless Chromium/Edge 与 Poppler 导出像素锁定的高清 `.svg` / 矢量 `.pdf` / `600 DPI .png`，并同步产出可编辑的 `.drawio` 源文件，彻底消除手工拖拽导致的字体混杂、公式裁切、竖排难读与画布四边不对称问题。

---

## 24 轮实战凝练的八大设计铁律

1. **三段式主干 + 底部 `(a)(b)(c)` 放大镜构图**：左端多通道输入波形 + 中间圆角虚线分层模块 + 右端带置信包络带的输出轨迹；矩阵热力图、3D 张量堆叠与多目标损失下沉至底部放大镜面板，主干清晰单向流动。
2. **低饱和三色系与“零裸白 / 零透明孤立框”**：全图严格收敛在雾霾蓝、暖沙杏黄、软陶红/青灰绿三组柔和学术色阶内，各级子卡片均带柔和渐变底色，避免白色/透明框杂乱混用。
3. **`Times New Roman` + 100% LaTeX 矢量公式（零漏网之鱼）**：不仅主公式，连矩阵轴标 $z_1, z_2, z_3$、超参 $d=48,\;\mathrm{GELU}$、矩阵元素 $\mathbf{1.0}, \to 0$ 全部走 `mathptmx + dvisvgm --exact --no-fonts` 转曲嵌入 `<path>`，并附加 `0.22pt` 微描边抗抗锯齿发虚。
4. **`±2.2pt` 防裁切包围盒与 BBox 自动审计**：外扩 `2.2pt` 安全边距并开启 `overflow="visible"`，彻底根治宽波浪号 $\widetilde{\Delta x}$、斜体探出与分式上下标贴边裁切。
5. **100% 全横向阅读（零 `-90°` 竖排文字）**：加宽编码器与自上而下重构 Transformer 横向流（`Q/K/V` → `4-Head MHSA` → `FFN & LN`），保证整图自然横读且子框四周留足 `≥10–15px` 呼吸白边。
6. **底层画布与外框四边严格对称（`0 px` 偏差）**：严格锁定 `<svg width/height>`、`viewBox`、底板 `<rect>` 与 `@page` 四者比例 `1:1`，导出 PNG 后自动运行像素级外框包络对称归一化（实测 `top == bottom == left == right`）。
7. **极简文字与完整因果链**：精简冗长说明，物理或数学核心恒等式写出完整前后推导链；并用 `\quad` 留白替代拥挤竖线分隔符 `|`。
8. **双轨导出与自动化质量门禁**：一份脚本同时生成出版级 `.svg`/`.pdf`/`600 DPI .png` 与原生 `.drawio`，配套 `check_diagram_quality.py` 自动拦截违规项。

关于这 24 轮打磨每一阶段的具体问题排查与演化细节，可查阅 [references/dialogue-retrospective-and-pitfalls.md](references/dialogue-retrospective-and-pitfalls.md)。

---

## 举一反三与“按需定制、严禁死套模板”核心机制

本 Skill 提供的不是某一张固定死板的模板，而是一套**以作图人需求为第一准绳的通用排版系统与渲染/门禁引擎**（`tex_svg_engine.py` + `check_diagram_quality.py`）：

- **需求驱动构图，绝不强行凑模板**：绘制任何新图前，先按用户真实模型阶段数（2 段编码-解码、3 段流水线、双塔并行或反馈闭环）、真实创新点数量（0–3 个局部放大面板）与真实输入输出载体重新设计拓扑；**绝不**把示例里的固定分栏、无关算子或放大镜生搬硬套进用户模型。
- **优先遵从作图人的自定义偏好**：若用户指定了特定版式（如单栏紧凑图 / 双栏横幅）、特定期刊色卡或局部着重点，一律优先严格匹配用户需求；默认低饱和三色系仅在未作指定时自动兜底。
- **自适应画布与多学科迁移**：根据当前图真实内容包络动态求解 `W = content_w + 48`、`H = content_h + 48`，无缝适配以下方向：
  - **CV / 医学图像**：左放图像 Patch 网格 → 中画多尺度跳跃编码/解码 → 右放分割掩码与边缘不确定性；
  - **GNN / 物理场仿真**：左放图拓扑结构 → 中画消息传递与守恒算子 → 右放场分布演化图；
  - **LLM / MoE / VLA**：左放多模态序列切片 → 中画稀疏路由 MoE 与跨模态注意力 → 右放动作策略与奖励收敛曲线。
- **任意拓扑无条件复用的工程保障**：无论构图如何千变万化，100% 原生 LaTeX 转曲、防裁切包围盒、零 `-90°` 竖排文字与 PNG 四边像素级对称归一化门禁始终自动生效。

---

## 环境依赖

- **Python**：3.9+（需安装 `numpy`、`Pillow`：`pip install numpy pillow`）
- **LaTeX 发行版**：TeX Live 或 MiKTeX（需包含 `latex` 与 `dvisvgm`，以及 `mathptmx` 宏包）
- **PDF 光栅化工具**：Poppler（提供 `pdftoppm`，TeX Live Windows 通常自带）
- **无头浏览器**：Microsoft Edge、Google Chrome 或 Chromium（用于 `--print-to-pdf` 矢量导出）

工具链默认自动从系统 `PATH` 与常见安装目录探测；如需自定义路径，可设置环境变量 `LATEX_EXE`、`DVISVGM_EXE`、`PDFTOPPM_EXE`、`BROWSER_EXE`。

---

## 安装指南

### 在 Codex / Antigravity 中安装

**Windows PowerShell：**

```powershell
git clone https://github.com/zhaopengbo-0702/zpb-architecture-diagram-skill.git "$env:USERPROFILE\.codex\skills\zpb-architecture-diagram-skill"
```

**macOS / Linux：**

```sh
git clone https://github.com/zhaopengbo-0702/zpb-architecture-diagram-skill.git ~/.codex/skills/zpb-architecture-diagram-skill
```

拉取后续更新：

```sh
git pull --ff-only
```

---

## 快速生成示例与质量门禁实测

一键运行脱敏通用示例脚本（输出 `.svg`、`.pdf`、`185 DPI .png`、`600 DPI .png` 与 `.drawio`）：

```sh
python scripts/generate_example_diagram.py --out ./dist
```

运行自动化质量门禁，验证零竖排、零裸公式、纵横比锁定、PNG 四边严格对称（`top == bottom == left == right`）与 `.drawio` XML 合法性：

```sh
python scripts/check_diagram_quality.py \
  dist/Example_Architecture.svg \
  dist/Example_Architecture.png \
  dist/Example_Architecture_600dpi.png \
  dist/Example_Architecture.drawio
```

---

## 调用示例

新建架构图：

```text
请使用 $zpb-architecture-diagram-skill，为我设计并绘制下面的模型架构图。
要求采用三段式主干 + 底部放大镜面板、全图 Times New Roman 与 100% LaTeX 矢量公式、全横向零竖排排版、低饱和三色系与画布四边严格对称，并导出 SVG、PDF、600 DPI PNG 与 Draw.io。
模型结构：在这里描述模块与公式。
```

精修已有架构图：

```text
请使用 $zpb-architecture-diagram-skill 审计当前架构图：排查所有未走 TeX 的漏网数学符号、消除竖排文字、修复压线与公式裁切，并将底层画布修正为上下左右严格四边对称。
```

---

## 仓库文件结构

```text
zpb-architecture-diagram-skill/
├── .gitignore
├── CHANGELOG.md                                  # 版本更新日志与 24 轮打磨演进里程碑
├── LICENSE                                       # MIT 开源许可证
├── README.md                                     # 项目说明文档
├── SKILL.md                                      # Skill 主规范（八大设计铁律与标准工作流）
├── agents/
│   └── openai.yaml                               # Codex / UI 元数据配置
├── references/
│   ├── dialogue-retrospective-and-pitfalls.md    # 24 轮打磨实战逐阶段复盘与避坑表（脱敏版）
│   └── palette-and-component-spec.md             # 三色系学术色板、对称几何公式与组件规范
└── scripts/
    ├── check_diagram_quality.py                  # 自动化质量审计与 PNG 对称门禁脚本
    ├── generate_example_diagram.py               # 通用脱敏示例图一键生成脚本
    └── tex_svg_engine.py                         # 跨平台 LaTeX->SVG->PDF/PNG 与对称归一化核心引擎
```

---

## 更新日志与开源协议

- 详细版本变更与 24 轮演进历程请参阅 [CHANGELOG.md](CHANGELOG.md)。
- 本项目基于 [MIT License](LICENSE) 开源，欢迎学术科研团队自由使用与二次开发。
