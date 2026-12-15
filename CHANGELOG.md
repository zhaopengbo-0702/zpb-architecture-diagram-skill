# 更新日志（CHANGELOG）

本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范，记录 `zpb-architecture-diagram-skill` 的公开发布内容，以及沉淀自 **24 轮真实顶刊架构图打磨实战** 的完整演进历程。

---

## [1.0.0] - 2026-12-15

### 新增（Added）
- **通用顶刊架构图技能定义（`SKILL.md`）**：系统确立**“按需定制、严禁死套模板”最高前置原则**、**8 大设计铁律**及**举一反三跨领域泛化框架**（要求先核对作图人真实模型阶段数、版式比例、配色偏好与真实算子符号再动态构建拓扑，绝不照搬固定分栏或无关模块）；涵盖低饱和三色系兜底、“零裸白/零透明框”、`Times New Roman` + 100% LaTeX（`mathptmx + dvisvgm`）全矢量公式转曲、`±2.2pt` 防裁切包围盒、全横向零竖排排版、画布与外框四边像素级严格对称、完整因果公式链以及双轨交付闭环。
- **跨平台核心引擎（`scripts/tex_svg_engine.py`）**：
  - 自动探测系统 PATH 与常见安装目录中的 `latex`、`dvisvgm`、`pdftoppm` 及 Headless Edge/Chrome/Chromium（支持 `LATEX_EXE`、`DVISVGM_EXE`、`PDFTOPPM_EXE`、`BROWSER_EXE` 环境变量覆盖）。
  - 提供 `compile_tex_formulas()`（`\usepackage{amsmath,amssymb,mathptmx}` + `dvisvgm --exact --no-fonts`，自动施加 `±2.2pt` 安全外边距、`overflow="visible"` 与 `tx{idx}_` 前缀 ID 隔离）。
  - 提供 `place_tex()`（支持基于宿主框 `max_w / max_h` 的等比自动缩放审计与 `0.22pt` 微描边抗锯齿补偿）。
  - 提供 `measure_outer_margins()` 与 `enforce_exact_canvas_symmetry()`（导出 PNG 后自动测量外框像素包络并以画布底色对称重建，保证四边留白 `top == bottom == left == right`）。
- **脱敏通用示例生成脚本（`scripts/generate_example_diagram.py`）**：
  - 以通用多分支科学计算与 Token-Attention 架构为示例，原生采用 `1380 × 716` 四边对称坐标系，一键导出 `.svg`、矢量 `.pdf`、`185 DPI .png`、`600 DPI .png` 与同步 `.drawio`。
- **自动化质量门禁（`scripts/check_diagram_quality.py`）**：
  - 强拦截 SVG 旋转竖排文本（`rotate(-90` / `rotate(90`）；
  - 强拦截 `<text>` 中未转曲的裸露数学变量（如 `z1/z2/z3`、`C1/C2/C3`、`d=48`、反斜杠 TeX 命令）；
  - 校验 SVG `width/height` 与 `viewBox` 纵横比严格 `1:1` 锁定及全背景底板匹配；
  - 校验 PNG 实测四边外框留白满足 `top == bottom` 且 `left == right`（0 px 偏差）；
  - 校验 `.drawio` XML 节点 ID 唯一、连线端点完整且无负坐标越界。
- **完整实战方法论资料**：
  - `references/dialogue-retrospective-and-pitfalls.md`（脱敏还原 24 轮连续迭代的痛点发现、底层根因与代码固化方案）；
  - `references/palette-and-component-spec.md`（三色系 HEX 色板、字号层级、对称计算公式与横向组件模板）。

### 24 轮实战打磨演进里程碑（脱敏版）
1. **第 1–4 轮 · 构图与双轨确立**：建立“左多通道信号波形 - 中分层虚线框 - 右置信区间轨迹 + 底部 `(a)(b)(c)` 放大镜面板”布局与“像素锁定 SVG/PDF/PNG + 可编辑 `.drawio`”双轨策略。
2. **第 5–8 轮 · 字体统一与文字极简**：全面接入 `Times New Roman` 正文与 `latex + dvisvgm --exact --no-fonts` 矢量公式转曲，删减冗余长句，确立 `≥12.5px` 字号底线。
3. **第 9–13 轮 · 配色收敛与防裁切**：淘汰高饱和彩虹配色与裸白/透明混杂子框，收敛为三色系柔和同系渐变；引入 `±2.2pt` 安全外扩 `viewBox` 根治宽重音符号与上下标切边，并补全物理恒等式多行因果推导链。
4. **第 14–16 轮 · 消除“漏网之鱼”**：全面排查普通 `<text>` 残留变量，将矩阵坐标、超参维度与倍率系数 100% 纳入 `FORMULAS` 字典并在质量门禁中正则拦截。
5. **第 17–19 轮 · 去草稿化与透明交付**：移除画布顶部大标题栏与胶囊徽章，同步清理 `.drawio` 结构节点并明确双轨定位边界。
6. **第 20–23 轮 · 全横向零竖排与防压线**：加宽编码器容器避免子框压线，拉长短促连接箭头，将 Transformer 重构为自上而下全横向层叠流（`Q/K/V -> 4-Head MHSA -> FFN & LN`），消除全图所有 `-90°` 竖排文字，并以 `\quad` 替代拥挤的指标分隔竖线 `|`。
7. **第 24 轮 · 底层画布与外框四边严格对称**：定位并修复 `viewBox` 与 `<svg height>` 比例失配导致的顶部垫白与底部截断，构建四边等距几何与 PNG 像素级包络对称归一化门禁（实测四边 `0 px` 误差）。
