# -*- coding: utf-8 -*-
"""Generic, publication-grade multi-branch Token-Attention architecture example.

Demonstrates all 8 design principles of zpb-architecture-diagram-skill without referencing
any specific unpublished manuscript:
1. Macro-Micro 3-stage backbone + (a)(b)(c) Zoom-in Panels with multi-channel signal plots.
2. Cohesive 3-family muted academic palette; zero bare white or transparent sub-boxes.
3. Times New Roman + 100% pre-compiled LaTeX (mathptmx + dvisvgm) vector math.
4. +/-2.2pt padded viewBox + overflow="visible" + automated BBox scaling audit.
5. 100% horizontal layout (zero -90/90 deg rotated text) with >=10-15px safe breathing margins.
6. Exact 4-side canvas & outer-frame symmetry (1380x716 canvas, outer 10px + inner 14px = 24px all sides)
   plus pixel-level PNG symmetry normalization (top == bottom == left == right).
7. Concise labels, complete derivation chain, and clean \\quad metric spacing.
8. Dual-track delivery: pixel-locked SVG/PDF/PNG (185 & 600 DPI) + synchronized editable Draw.io XML.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from tex_svg_engine import compile_tex_formulas, export_svg_to_pdf_and_png, place_tex


W, H = 1380, 716
Y_SHIFT = -44

C = dict(
    canvas='#FBFBFD',
    frame_fill='#F7F9FC',
    frame_stroke='#CBD5E1',
    blue_outer='#EAF1FB',
    blue_mid='#DCE7F8',
    blue_inner='#CFE0F5',
    blue_stroke='#3B6EC2',
    blue_accent='#C1D5F4',
    sand_outer='#FBF5E6',
    sand_mid='#F5E9CE',
    sand_inner1='#F6ECD3',
    sand_inner2='#F1DFB6',
    sand_inner3='#EAD096',
    sand_stroke='#C2881E',
    sand_focus='#F7D560',
    coral_outer='#FBF0F2',
    coral_mid='#F6DFE4',
    coral_inner='#EFCCD4',
    coral_stroke='#BE4B64',
    teal_outer='#EBF4F6',
    teal_mid='#DCECEF',
    teal_inner='#CCE3E8',
    teal_stroke='#2E7588',
    slate_outer='#EDF2F7',
    slate_mid='#E2E9F0',
    slate_inner='#D6E0EB',
    slate_stroke='#475569',
    ink='#0F172A',
    ink_sub='#1E293B',
)

FORMULAS: dict[str, str] = {
    'b1': r'$B_1$',
    'b2': r'$B_2$',
    'b3': r'$B_3$',
    'x_dim': r'$x, x_0 \in \mathbb{R}^{D}$',
    't_rho': r'$\tau \in \mathbb{R}^{1},\; c$',
    'c1_cond': r'$c = c_0:\; x_{\mathrm{eff}} = x$',
    'cne1_cond': r'$c \neq c_0:\; \mathrm{FiLM}(e_c)$',
    'ec_def': r'$e_c = \Delta c \cdot \mathrm{Emb}(c)$',
    'ominus': r'$\ominus$',
    'dx_def': r'$\Delta x = x_{\mathrm{eff}} - x_0$',
    'gate_mlp': r'$\mathrm{MLP}_{3D\to 24\to 3}+\sigma$',
    'a1': r'$\alpha_1\;\mathrm{Band}\;1$',
    'a2': r'$\alpha_2\;\mathrm{Band}\;2$',
    'a3': r'$\alpha_3\;\mathrm{Band}\;3$',
    'otimes': r'$\otimes$',
    'dxg_def': r'$\widetilde{\Delta x} = \Delta x \odot \alpha$',
    'oplus': r'$\oplus$',
    'h_dim': r'$\mathbf{h} \in \mathbb{R}^{d}$',
    't1': r'$T_1:\mathrm{Band}_1$',
    't2': r'$T_2:\mathrm{Band}_2$',
    't3': r'$T_3:\mathrm{Band}_3$',
    'tref': r'$T_{\mathrm{ref}}:x_0$',
    'tchg': r'$T_{\mathrm{chg}}:\widetilde{\Delta x}$',
    'ttim': r'$T_{\tau}:\tau$',
    'ppos': r'$P_{\mathrm{pos}}$',
    'q_mat': r'$\mathbf{Q}$',
    'k_mat': r'$\mathbf{K}$',
    'v_mat': r'$\mathbf{V}$',
    'd_gelu': r'$d=48,\;\mathrm{GELU}$',
    'z_b': r'$\mathbf{Z}=E_{1:3}$',
    'z_b_dim': r'$\mathbb{R}^{3\times d}$',
    'u1_base': r'$\hat{u}_1^{\mathrm{base}}$',
    'u1_res': r'$+\,\Delta c\,\delta_1(\mathbf{h},\tau,e_c)$',
    'u1_out': r'$\hat{u}_1 \in \mathbb{R}^{1}$',
    'u2_out': r'$\hat{u}_2 \in \mathbb{R}^{1}$',
    'fact_id': r'$\begin{array}{c}y=\dfrac{\Phi}{\Phi_0}=\dfrac{A\cdot M}{A_0\cdot M_0}=u_1\cdot u_2\\[6pt]\Longrightarrow\;\hat{y}=\hat{u}_1\cdot\hat{u}_2\end{array}$',
    'cal_eq': r'$q_{t+1}=q_t+\gamma(\alpha-\mathrm{err}_t)$',
    'tail_trio': r'$\mathrm{MAE}\!\downarrow \quad \mathrm{RMSE}\!\downarrow \quad \mathrm{Tail}\!\downarrow$',
    'z1_lbl': r'$z_1:\mathrm{Subspace}\;1$',
    'z2_lbl': r'$z_2:\mathrm{Subspace}\;2$',
    'z3_lbl': r'$z_3:\mathrm{Subspace}\;3$',
    'z1_m': r'$z_1$',
    'z2_m': r'$z_2$',
    'z3_m': r'$z_3$',
    'mat_1': r'$\mathbf{1.0}$',
    'mat_0': r'$\to 0$',
    'cos_mat': r'$S=\hat{\mathbf{Z}}\hat{\mathbf{Z}}^{\top}\in\mathbb{R}^{3\times 3}$',
    'l_decorr': r'$\mathcal{L}_{\mathrm{decorr}}=\|\hat{\mathbf{Z}}\hat{\mathbf{Z}}^{\top}-I_3\|_F^2$',
    'tok_tens': r'$\mathbf{T}\in\mathbb{R}^{6\times d}$',
    'width_d': r'$\mathrm{width}\;d=48$',
    'at_x0': r'$x_0$',
    'at_dx': r'$\widetilde{\Delta x}$',
    'at_t': r'$\tau$',
    'h_fuse_b': r'$\mathbf{h}=\bar{\mathbf{Z}}+\mathrm{Fuse}(\bar{\mathbf{Z}}\|\bar{E}_{4:6})$',
    'loss_w1': r'$1.0\times$',
    'loss_w2': r'$w_+\times$',
    'err_x': r'$\hat{y}-y$',
    'pde_s': r'$s=(\hat{u}_1-1)/\sigma_{\mathrm{norm}}$',
    'pde_d': r'$\partial_x s,\;\partial_{\tau} s$',
    'l_phys': r'$\mathcal{L}_{\mathrm{phys}}=\|\mathcal{F}-\partial_{\tau} s\|_2^2$',
    'l_total': r'$\mathcal{L}=\frac{1}{3}(\mathcal{L}_{\mathrm{asym}}^{y}+\mathcal{L}_{\mathrm{asym}}^{1}+\mathcal{L}_2)+\lambda_1\mathcal{L}_{\mathrm{decorr}}+\lambda_2\mathcal{L}_{\mathrm{phys}}+\lambda_3\mathcal{L}_{\mathrm{reg}}$',
}


def _pts(coords: list[tuple[float, float]]) -> str:
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in coords)


def _wave_points(x0: float, y0: float, w: float, h: float, ys: list[float]) -> list[tuple[float, float]]:
    n = len(ys)
    return [(x0 + w * i / max(n - 1, 1), y0 + h * (1.0 - v)) for i, v in enumerate(ys)]


def build_symmetric_svg(tex_map: dict[str, dict]) -> tuple[str, list]:
    """Generate the generic 1380x716 SVG architecture diagram with strict 4-side symmetry."""
    y0_off = Y_SHIFT

    def sy(y: float) -> float:
        return y + y0_off

    el: list[str] = []
    audit: list = []
    add = el.append

    def tx(key: str, cx: float, cy: float, scale: float = 1.60, max_w: float | None = None, max_h: float | None = None, color: str = '#0F172A') -> str:
        return place_tex(tex_map, key, cx, cy, scale, max_w=max_w, max_h=max_h, color=color, audit=audit)

    add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="13.8in" height="7.16in" viewBox="0 0 {W} {H}">')
    add('''<defs>
  <style>
    .sec   { font-family: "Times New Roman", Times, serif; font-size: 15.5px; font-weight: 700; fill: #0F172A; }
    .lbl   { font-family: "Times New Roman", Times, serif; font-size: 13.5px; fill: #0F172A; }
    .lblb  { font-family: "Times New Roman", Times, serif; font-size: 13.5px; font-weight: 700; fill: #0F172A; }
    .sm    { font-family: "Times New Roman", Times, serif; font-size: 12.5px; fill: #1E293B; }
    .smb   { font-family: "Times New Roman", Times, serif; font-size: 12.5px; font-weight: 700; fill: #0F172A; }
  </style>
  <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#334155"/>
  </marker>
  <marker id="arr-blue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#2563EB"/>
  </marker>
  <marker id="arr-rose" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#BE4B64"/>
  </marker>
  <marker id="arr-teal" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#2E7588"/>
  </marker>
</defs>''')

    add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{C["canvas"]}"/>')
    add(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" rx="12" fill="{C["frame_fill"]}" stroke="{C["frame_stroke"]}" stroke-width="1.3"/>')

    # 1. Multi-Channel Signal Input
    add(f'<rect x="24" y="{sy(68)}" width="174" height="354" rx="11" fill="{C["blue_outer"]}" stroke="{C["blue_stroke"]}" stroke-width="1.5" stroke-dasharray="6,4"/>')
    add(f'<text x="111" y="{sy(91)}" text-anchor="middle" class="sec">1. Signal Input</text>')
    add(f'<text x="111" y="{sy(109)}" text-anchor="middle" class="sm">3 Spectral Bands (D bins)</text>')

    px, py, pw, ph = 36, sy(120), 150, 162
    add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="7" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}" stroke-width="1.0"/>')
    bw = pw / 3.0
    add(f'<rect x="{px}" y="{py}" width="{bw:.1f}" height="{ph}" fill="#DBEAFE" opacity="0.65"/>')
    add(f'<rect x="{px+bw:.1f}" y="{py}" width="{bw:.1f}" height="{ph}" fill="#F6ECD3" opacity="0.65"/>')
    add(f'<rect x="{px+2*bw:.1f}" y="{py}" width="{bw:.1f}" height="{ph}" fill="#F6DFE4" opacity="0.60"/>')
    add(f'<line x1="{px+bw:.1f}" y1="{py}" x2="{px+bw:.1f}" y2="{py+ph}" stroke="#64748B" stroke-dasharray="3,2" stroke-width="0.9"/>')
    add(f'<line x1="{px+2*bw:.1f}" y1="{py}" x2="{px+2*bw:.1f}" y2="{py+ph}" stroke="#64748B" stroke-dasharray="3,2" stroke-width="0.9"/>')
    add(tx('b1', px + bw * 0.5, py + 13, scale=1.35, max_w=36, max_h=20))
    add(tx('b2', px + bw * 1.5, py + 13, scale=1.35, max_w=36, max_h=20))
    add(tx('b3', px + bw * 2.5, py + 13, scale=1.35, max_w=36, max_h=20))

    x0_ys = [0.78, 0.77, 0.75, 0.72, 0.67, 0.61, 0.54, 0.48, 0.43, 0.39, 0.35, 0.32, 0.29, 0.27, 0.24, 0.21, 0.19, 0.17]
    xk_ys = [0.64, 0.63, 0.60, 0.56, 0.50, 0.43, 0.36, 0.31, 0.28, 0.25, 0.23, 0.21, 0.19, 0.17, 0.15, 0.13, 0.12, 0.10]
    q_ys  = [0.22, 0.26, 0.32, 0.40, 0.51, 0.64, 0.72, 0.76, 0.71, 0.62, 0.54, 0.47, 0.41, 0.36, 0.31, 0.27, 0.24, 0.20]
    add(f'<polyline fill="none" stroke="#1D4ED8" stroke-width="2.1" points="{_pts(_wave_points(px+6, py+24, pw-12, ph-34, x0_ys))}"/>')
    add(f'<polyline fill="none" stroke="#C2410C" stroke-width="2.0" points="{_pts(_wave_points(px+6, py+24, pw-12, ph-34, xk_ys))}"/>')
    add(f'<polyline fill="none" stroke="#0F766E" stroke-width="1.7" stroke-dasharray="4,2" points="{_pts(_wave_points(px+6, py+24, pw-12, ph-34, q_ys))}"/>')

    add(f'<line x1="38" y1="{sy(301)}" x2="52" y2="{sy(301)}" stroke="#1D4ED8" stroke-width="2.1"/><text x="56" y="{sy(305)}" class="sm">Ref</text>')
    add(f'<line x1="86" y1="{sy(301)}" x2="100" y2="{sy(301)}" stroke="#C2410C" stroke-width="2.0"/><text x="104" y="{sy(305)}" class="sm">Obs</text>')
    add(f'<line x1="136" y1="{sy(301)}" x2="150" y2="{sy(301)}" stroke="#0F766E" stroke-width="1.8" stroke-dasharray="3,2"/><text x="154" y="{sy(305)}" class="sm">Grad</text>')

    add(f'<rect x="36" y="{sy(322)}" width="150" height="40" rx="6" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}"/>')
    add(tx('x_dim', 111, sy(342), scale=1.55, max_w=134, max_h=30))
    add(f'<rect x="36" y="{sy(370)}" width="150" height="38" rx="6" fill="{C["blue_inner"]}" stroke="{C["blue_stroke"]}"/>')
    add(tx('t_rho', 111, sy(389), scale=1.55, max_w=134, max_h=28))

    # 2a. Domain Conditioning
    add(f'<rect x="220" y="{sy(68)}" width="136" height="198" rx="10" fill="{C["teal_outer"]}" stroke="{C["teal_stroke"]}" stroke-width="1.4" stroke-dasharray="5,3"/>')
    add(f'<text x="288" y="{sy(91)}" text-anchor="middle" class="sec">2a. Domain Align</text>')
    add(f'<rect x="230" y="{sy(106)}" width="116" height="40" rx="6" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    add(tx('c1_cond', 288, sy(126), scale=1.42, max_w=104, max_h=30))
    add(f'<rect x="230" y="{sy(154)}" width="116" height="46" rx="6" fill="{C["teal_inner"]}" stroke="{C["teal_stroke"]}"/>')
    add(tx('cne1_cond', 288, sy(177), scale=1.42, max_w=104, max_h=34))
    add(f'<rect x="230" y="{sy(208)}" width="116" height="46" rx="6" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    add(tx('ec_def', 288, sy(231), scale=1.42, max_w=104, max_h=34))

    add(f'<circle cx="288" cy="{sy(304)}" r="16" fill="{C["slate_mid"]}" stroke="{C["slate_stroke"]}" stroke-width="1.5"/>')
    add(tx('ominus', 288, sy(304), scale=1.55, max_w=24, max_h=24))
    add(f'<rect x="222" y="{sy(346)}" width="132" height="50" rx="7" fill="{C["slate_mid"]}" stroke="{C["slate_stroke"]}" stroke-width="1.3"/>')
    add(tx('dx_def', 288, sy(371), scale=1.48, max_w=118, max_h=36))

    # 2b. 3-Band Gate
    add(f'<rect x="374" y="{sy(68)}" width="134" height="354" rx="10" fill="{C["sand_outer"]}" stroke="{C["sand_stroke"]}" stroke-width="1.5"/>')
    add(f'<text x="441" y="{sy(91)}" text-anchor="middle" class="sec">2b. 3-Band Gate</text>')
    add(f'<rect x="384" y="{sy(106)}" width="114" height="42" rx="6" fill="{C["sand_mid"]}" stroke="{C["sand_stroke"]}"/>')
    add(tx('gate_mlp', 441, sy(127), scale=1.38, max_w=102, max_h=30))

    for idx, (gc, tk) in enumerate([(C['sand_inner1'], 'a1'), (C['sand_inner2'], 'a2'), (C['sand_inner3'], 'a3')]):
        gy = sy(160 + idx * 36)
        add(f'<rect x="384" y="{gy}" width="114" height="30" rx="5" fill="{gc}" stroke="{C["sand_stroke"]}" stroke-width="1.2"/>')
        add(tx(tk, 441, gy + 15, scale=1.35, max_w=104, max_h=22))

    add(f'<circle cx="441" cy="{sy(304)}" r="16" fill="{C["sand_focus"]}" stroke="{C["sand_stroke"]}" stroke-width="1.5"/>')
    add(tx('otimes', 441, sy(304), scale=1.55, max_w=24, max_h=24))
    add(f'<rect x="382" y="{sy(346)}" width="118" height="50" rx="7" fill="{C["sand_mid"]}" stroke="{C["sand_stroke"]}" stroke-width="1.3"/>')
    add(tx('dxg_def', 441, sy(371), scale=1.52, max_w=106, max_h=36))

    add(f'<line x1="198" y1="{sy(175)}" x2="218" y2="{sy(175)}" stroke="#2563EB" stroke-width="1.7" marker-end="url(#arr-blue)"/>')
    add(f'<line x1="198" y1="{sy(304)}" x2="270" y2="{sy(304)}" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>')
    add(f'<line x1="288" y1="{sy(266)}" x2="288" y2="{sy(286)}" stroke="#2E7588" stroke-width="1.5" marker-end="url(#arr-teal)"/>')
    add(f'<line x1="288" y1="{sy(320)}" x2="288" y2="{sy(344)}" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>')
    add(f'<polyline points="354,{sy(371)} 364,{sy(371)} 364,{sy(304)} 423,{sy(304)}" fill="none" stroke="#334155" stroke-width="1.5" marker-end="url(#arr)"/>')
    add(f'<line x1="356" y1="{sy(127)}" x2="382" y2="{sy(127)}" stroke="#334155" stroke-width="1.4" marker-end="url(#arr)"/>')
    add(f'<line x1="441" y1="{sy(148)}" x2="441" y2="{sy(158)}" stroke="#854D0E" stroke-width="1.4" marker-end="url(#arr)"/>')
    add(f'<line x1="441" y1="{sy(262)}" x2="441" y2="{sy(286)}" stroke="#854D0E" stroke-width="1.4" marker-end="url(#arr)"/>')
    add(f'<line x1="441" y1="{sy(320)}" x2="441" y2="{sy(344)}" stroke="#854D0E" stroke-width="1.5" marker-end="url(#arr)"/>')

    # 3. Token-Attention Encoder (100% horizontal layout)
    add(f'<rect x="524" y="{sy(68)}" width="358" height="354" rx="12" fill="{C["blue_outer"]}" stroke="{C["blue_stroke"]}" stroke-width="1.7" stroke-dasharray="6,4"/>')
    add(f'<text x="703" y="{sy(91)}" text-anchor="middle" class="sec">3. Token-Attention Encoder</text>')

    add(f'<rect x="532" y="{sy(108)}" width="88" height="296" rx="9" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}" stroke-width="1.25"/>')
    add(f'<text x="576" y="{sy(127)}" text-anchor="middle" class="smb">6 Tokens</text>')
    tok_specs = [
        (C['sand_inner1'], C['sand_stroke'], 't1'),
        (C['sand_inner2'], C['sand_stroke'], 't2'),
        (C['sand_inner3'], C['sand_stroke'], 't3'),
        (C['blue_inner'], C['blue_stroke'], 'tref'),
        (C['blue_accent'], C['blue_stroke'], 'tchg'),
        (C['teal_inner'], C['teal_stroke'], 'ttim'),
    ]
    for tidx, (tf, ts, tk) in enumerate(tok_specs):
        ty = sy(138 + tidx * 43)
        add(f'<rect x="538" y="{ty}" width="76" height="34" rx="5" fill="{tf}" stroke="{ts}" stroke-width="1.15"/>')
        add(tx(tk, 576, ty + 17, scale=1.32, max_w=68, max_h=24))

    add(f'<circle cx="641" cy="{sy(264)}" r="10" fill="{C["blue_accent"]}" stroke="{C["blue_stroke"]}" stroke-width="1.25"/>')
    add(tx('oplus', 641, sy(264), scale=1.20, max_w=16, max_h=16))
    add(tx('ppos', 641, sy(240), scale=1.28, max_w=28, max_h=18))

    tx_x, ty_y, tw, th = 666, sy(114), 120, 286
    add(f'<rect x="{tx_x}" y="{ty_y}" width="{tw}" height="{th}" rx="10" fill="{C["sand_outer"]}" stroke="{C["sand_stroke"]}" stroke-width="1.4"/>')
    add(f'<text x="{tx_x+tw/2:.1f}" y="{ty_y+21}" text-anchor="middle" class="smb">Transformer × 2</text>')

    qy = ty_y + 38
    for qkey, qx in (('q_mat', tx_x + 10), ('k_mat', tx_x + 46), ('v_mat', tx_x + 82)):
        add(f'<rect x="{qx+4}" y="{qy+4}" width="26" height="26" rx="4" fill="#DCE7F8" stroke="#64748B"/>')
        add(f'<rect x="{qx+2}" y="{qy+2}" width="26" height="26" rx="4" fill="#EBF1FB" stroke="#475569"/>')
        add(f'<rect x="{qx}" y="{qy}" width="26" height="26" rx="4" fill="{C["sand_mid"]}" stroke="#334155" stroke-width="1.25"/>')
        add(tx(qkey, qx + 13, qy + 13, scale=1.38, max_w=20, max_h=18))
        add(f'<line x1="{qx+13}" y1="{qy+30}" x2="{qx+13}" y2="{ty_y+88}" stroke="#475569" stroke-width="1.2" marker-end="url(#arr)"/>')

    add(f'<rect x="{tx_x+8}" y="{ty_y+91}" width="{tw-16}" height="52" rx="7" fill="{C["sand_focus"]}" stroke="{C["sand_stroke"]}" stroke-width="1.35"/>')
    add(f'<text x="{tx_x+tw/2:.1f}" y="{ty_y+121}" text-anchor="middle" class="smb">4-Head MHSA</text>')
    add(f'<line x1="{tx_x+tw/2:.1f}" y1="{ty_y+143}" x2="{tx_x+tw/2:.1f}" y2="{ty_y+168}" stroke="#475569" stroke-width="1.3" marker-end="url(#arr)"/>')

    add(f'<rect x="{tx_x+8}" y="{ty_y+171}" width="{tw-16}" height="50" rx="7" fill="{C["sand_inner2"]}" stroke="{C["sand_stroke"]}" stroke-width="1.25"/>')
    add(f'<text x="{tx_x+tw/2:.1f}" y="{ty_y+200}" text-anchor="middle" class="smb">FFN &amp; LN</text>')
    add(tx('d_gelu', tx_x + tw / 2.0, ty_y + 256, scale=1.32, max_w=108, max_h=20))

    add(f'<rect x="806" y="{sy(118)}" width="60" height="76" rx="7" fill="{C["blue_inner"]}" stroke="{C["blue_stroke"]}" stroke-width="1.3"/>')
    add(tx('z_b', 836, sy(144), scale=1.32, max_w=54, max_h=24))
    add(tx('z_b_dim', 836, sy(174), scale=1.30, max_w=54, max_h=22))

    add(f'<rect x="806" y="{sy(212)}" width="60" height="62" rx="7" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}" stroke-width="1.3"/>')
    add(f'<text x="836" y="{sy(238)}" text-anchor="middle" class="sm">Mean</text><text x="836" y="{sy(256)}" text-anchor="middle" class="sm">&amp; Fuse</text>')

    add(f'<rect x="798" y="{sy(316)}" width="76" height="46" rx="8" fill="{C["blue_accent"]}" stroke="{C["blue_stroke"]}" stroke-width="1.6"/>')
    add(tx('h_dim', 836, sy(339), scale=1.28, max_w=68, max_h=28))

    add(f'<line x1="620" y1="{sy(264)}" x2="629" y2="{sy(264)}" stroke="#2563EB" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    add(f'<line x1="651" y1="{sy(264)}" x2="664" y2="{sy(264)}" stroke="#2563EB" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    add(f'<line x1="786" y1="{sy(156)}" x2="804" y2="{sy(156)}" stroke="#2563EB" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    add(f'<line x1="786" y1="{sy(243)}" x2="804" y2="{sy(243)}" stroke="#2563EB" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    add(f'<line x1="836" y1="{sy(274)}" x2="836" y2="{sy(314)}" stroke="#2563EB" stroke-width="1.4" marker-end="url(#arr-blue)"/>')
    add(f'<polyline points="500,{sy(371)} 516,{sy(371)} 516,{sy(232)} 528,{sy(232)}" fill="none" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)"/>')

    # 4. Dual-Branch Factorized Heads
    add(f'<rect x="894" y="{sy(68)}" width="248" height="354" rx="12" fill="{C["slate_outer"]}" stroke="{C["slate_stroke"]}" stroke-width="1.5"/>')
    add(f'<text x="1018" y="{sy(91)}" text-anchor="middle" class="sec">4. Dual-Branch Heads</text>')

    add(f'<rect x="906" y="{sy(100)}" width="182" height="122" rx="9" fill="{C["coral_outer"]}" stroke="{C["coral_stroke"]}" stroke-width="1.4"/>')
    add(f'<text x="997" y="{sy(118)}" text-anchor="middle" class="smb">Primary Branch</text>')
    add(f'<rect x="915" y="{sy(126)}" width="76" height="38" rx="6" fill="{C["coral_mid"]}" stroke="{C["coral_stroke"]}"/>')
    add(tx('u1_base', 953, sy(145), scale=1.42, max_w=68, max_h=28))
    add(f'<rect x="1008" y="{sy(126)}" width="70" height="38" rx="6" fill="{C["coral_inner"]}" stroke="{C["coral_stroke"]}" stroke-width="1.5"/>')
    add(tx('u1_out', 1043, sy(145), scale=1.42, max_w=62, max_h=28))
    add(f'<line x1="991" y1="{sy(145)}" x2="1006" y2="{sy(145)}" stroke="#BE4B64" stroke-width="1.4" marker-end="url(#arr-rose)"/>')

    add(f'<rect x="915" y="{sy(172)}" width="163" height="42" rx="6" fill="{C["coral_mid"]}" stroke="{C["coral_stroke"]}" stroke-dasharray="4,2"/>')
    add(tx('u1_res', 996.5, sy(193), scale=1.32, max_w=150, max_h=28))

    add(f'<rect x="906" y="{sy(232)}" width="182" height="92" rx="9" fill="{C["teal_outer"]}" stroke="{C["teal_stroke"]}" stroke-width="1.4"/>')
    add(f'<text x="997" y="{sy(250)}" text-anchor="middle" class="smb">Modulator Branch</text>')
    add(f'<rect x="915" y="{sy(262)}" width="78" height="48" rx="6" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    add(f'<text x="954" y="{sy(282)}" text-anchor="middle" class="sm">Mean</text><text x="954" y="{sy(300)}" text-anchor="middle" class="sm">Response</text>')
    add(f'<rect x="1008" y="{sy(264)}" width="70" height="44" rx="6" fill="{C["teal_inner"]}" stroke="{C["teal_stroke"]}" stroke-width="1.5"/>')
    add(tx('u2_out', 1043, sy(286), scale=1.42, max_w=62, max_h=28))
    add(f'<line x1="993" y1="{sy(286)}" x2="1006" y2="{sy(286)}" stroke="#2E7588" stroke-width="1.4" marker-end="url(#arr-teal)"/>')

    add(f'<circle cx="1114" cy="{sy(216)}" r="17" fill="{C["sand_focus"]}" stroke="{C["sand_stroke"]}" stroke-width="1.8"/>')
    add(tx('otimes', 1114, sy(216), scale=1.60, max_w=24, max_h=24))
    add(f'<polyline points="1088,{sy(145)} 1114,{sy(145)} 1114,{sy(197)}" fill="none" stroke="#BE4B64" stroke-width="1.5" marker-end="url(#arr-rose)"/>')
    add(f'<polyline points="1088,{sy(286)} 1114,{sy(286)} 1114,{sy(235)}" fill="none" stroke="#2E7588" stroke-width="1.5" marker-end="url(#arr-teal)"/>')

    add(f'<rect x="902" y="{sy(334)}" width="232" height="78" rx="7" fill="{C["sand_mid"]}" stroke="{C["sand_stroke"]}" stroke-width="1.3"/>')
    add(tx('fact_id', 1018, sy(373), scale=1.35, max_w=220, max_h=70))

    hy = sy(347)
    add(f'<polyline points="864,{hy} 882,{hy} 882,{sy(145)} 904,{sy(145)}" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#arr-blue)"/>')
    add(f'<polyline points="882,{hy} 882,{sy(286)} 904,{sy(286)}" fill="none" stroke="#2563EB" stroke-width="1.6" marker-end="url(#arr-blue)"/>')

    # 5. Adaptive Calibration Output
    add(f'<rect x="1164" y="{sy(68)}" width="192" height="354" rx="12" fill="{C["teal_outer"]}" stroke="{C["teal_stroke"]}" stroke-width="1.5"/>')
    add(f'<text x="1260" y="{sy(91)}" text-anchor="middle" class="sec">5. Adaptive Calibration</text>')

    add(f'<rect x="1174" y="{sy(108)}" width="172" height="62" rx="7" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    add(f'<text x="1260" y="{sy(128)}" text-anchor="middle" class="smb">Conformal Update</text>')
    add(tx('cal_eq', 1260, sy(152), scale=1.35, max_w=160, max_h=24))

    ox, oy, ow, oh = 1174, sy(180), 172, 172
    add(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="7" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    split_x = ox + ow * 0.70
    add(f'<rect x="{split_x:.1f}" y="{oy}" width="{ow*0.30:.1f}" height="{oh}" fill="{C["coral_mid"]}" opacity="0.72"/>')
    add(f'<line x1="{split_x:.1f}" y1="{oy}" x2="{split_x:.1f}" y2="{oy+oh}" stroke="#BE4B64" stroke-dasharray="4,3" stroke-width="1.2"/>')
    add(f'<text x="{split_x+4:.1f}" y="{oy+17}" class="sm" fill="#9F1239">Tail 20%</text>')
    add(f'<text x="{ox+8}" y="{oy+17}" class="sm">Pred + Band</text>')

    tr_y = [0.90, 0.89, 0.87, 0.85, 0.82, 0.79, 0.75, 0.71, 0.66, 0.60, 0.53, 0.44, 0.34, 0.24]
    hi_y = [min(0.97, v + 0.06 + 0.005 * i) for i, v in enumerate(tr_y)]
    lo_y = [max(0.06, v - 0.06 - 0.005 * i) for i, v in enumerate(tr_y)]
    pts_hi = _wave_points(ox + 8, oy + 26, ow - 16, oh - 40, hi_y)
    pts_lo = list(reversed(_wave_points(ox + 8, oy + 26, ow - 16, oh - 40, lo_y)))
    add(f'<polygon fill="#93C5FD" opacity="0.55" points="{_pts(pts_hi + pts_lo)}"/>')
    add(f'<polyline fill="none" stroke="#1E293B" stroke-width="1.8" stroke-dasharray="3,2" points="{_pts(_wave_points(ox+8, oy+26, ow-16, oh-40, tr_y))}"/>')
    pr_y = [v - 0.015 for v in tr_y]
    add(f'<polyline fill="none" stroke="#1D4ED8" stroke-width="2.1" points="{_pts(_wave_points(ox+8, oy+26, ow-16, oh-40, pr_y))}"/>')

    add(f'<rect x="1174" y="{sy(364)}" width="172" height="44" rx="7" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}"/>')
    add(tx('tail_trio', 1260, sy(386), scale=1.42, max_w=158, max_h=28))
    add(f'<line x1="1131" y1="{sy(216)}" x2="1172" y2="{sy(216)}" stroke="#0F172A" stroke-width="1.9" marker-end="url(#arr)"/>')

    # Zoom-in Connectors
    add(f'<line x1="394" y1="{sy(422)}" x2="64" y2="{sy(468)}" stroke="#C2881E" stroke-width="1.3" stroke-dasharray="5,4"/>')
    add(f'<line x1="490" y1="{sy(422)}" x2="438" y2="{sy(468)}" stroke="#C2881E" stroke-width="1.3" stroke-dasharray="5,4"/>')
    add(f'<line x1="556" y1="{sy(422)}" x2="464" y2="{sy(468)}" stroke="#3B6EC2" stroke-width="1.3" stroke-dasharray="5,4"/>')
    add(f'<line x1="848" y1="{sy(422)}" x2="884" y2="{sy(468)}" stroke="#3B6EC2" stroke-width="1.3" stroke-dasharray="5,4"/>')
    add(f'<line x1="924" y1="{sy(422)}" x2="914" y2="{sy(468)}" stroke="#BE4B64" stroke-width="1.3" stroke-dasharray="5,4"/>')
    add(f'<line x1="1114" y1="{sy(422)}" x2="1346" y2="{sy(468)}" stroke="#BE4B64" stroke-width="1.3" stroke-dasharray="5,4"/>')

    # (a) Subspace Decorrelation
    add(f'<rect x="24" y="{sy(470)}" width="418" height="266" rx="11" fill="{C["sand_outer"]}" stroke="{C["sand_stroke"]}" stroke-width="1.4" stroke-dasharray="6,4"/>')
    add(f'<text x="233" y="{sy(494)}" text-anchor="middle" class="sec">(a) Subspace Decorrelation</text>')

    add(f'<rect x="38" y="{sy(508)}" width="174" height="212" rx="8" fill="{C["sand_mid"]}" stroke="{C["sand_stroke"]}"/>')
    add(f'<text x="125" y="{sy(529)}" text-anchor="middle" class="smb">Band Embeddings</text>')
    for zi, (zc, zk) in enumerate([(C['sand_inner1'], 'z1_lbl'), (C['sand_inner2'], 'z2_lbl'), (C['sand_inner3'], 'z3_lbl')]):
        zy = sy(542 + zi * 42)
        add(f'<rect x="48" y="{zy}" width="154" height="33" rx="5" fill="{zc}" stroke="{C["sand_stroke"]}" stroke-width="1.15"/>')
        add(tx(zk, 125, zy + 16.5, scale=1.38, max_w=142, max_h=24))
    add(f'<rect x="48" y="{sy(672)}" width="154" height="38" rx="5" fill="{C["sand_focus"]}" stroke="{C["sand_stroke"]}"/>')
    add(tx('l_decorr', 125, sy(691), scale=1.22, max_w=142, max_h=28))

    add(f'<rect x="224" y="{sy(508)}" width="204" height="212" rx="8" fill="{C["sand_mid"]}" stroke="{C["sand_stroke"]}"/>')
    add(tx('cos_mat', 326, sy(529), scale=1.38, max_w=186, max_h=24))
    mx, my, cs = 262, sy(548), 46
    z_m_keys = ('z1_m', 'z2_m', 'z3_m')
    for r in range(3):
        add(tx(z_m_keys[r], mx - 13, my + r * cs + 21, scale=1.42, max_w=22, max_h=22))
        add(tx(z_m_keys[r], mx + r * cs + (cs - 4) / 2.0, my + 3 * cs + 11, scale=1.42, max_w=26, max_h=22))
        for c in range(3):
            diag = (r == c)
            cf = '#2563EB' if diag else C['blue_inner']
            tf = '#FFFFFF' if diag else '#1E3A8A'
            rx_p, ry_p = mx + c * cs, my + r * cs
            add(f'<rect x="{rx_p}" y="{ry_p}" width="{cs-4}" height="{cs-4}" rx="5" fill="{cf}" stroke="{C["blue_stroke"]}"/>')
            add(tx('mat_1' if diag else 'mat_0', rx_p + (cs - 4) / 2.0, ry_p + (cs - 4) / 2.0, scale=1.38, max_w=34, max_h=24, color=tf))

    # (b) Token Tensor & Self-Attention
    add(f'<rect x="462" y="{sy(470)}" width="426" height="266" rx="11" fill="{C["blue_outer"]}" stroke="{C["blue_stroke"]}" stroke-width="1.4" stroke-dasharray="6,4"/>')
    add(f'<text x="675" y="{sy(494)}" text-anchor="middle" class="sec">(b) Token Tensor &amp; Self-Attention</text>')
    add(f'<rect x="476" y="{sy(508)}" width="194" height="212" rx="8" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}"/>')
    add(tx('tok_tens', 602, sy(526), scale=1.42, max_w=172, max_h=26))
    t_cols = [C['sand_inner1'], C['sand_inner2'], C['sand_inner3'], C['blue_inner'], C['blue_accent'], C['teal_inner']]
    t_names = ['Band 1', 'Band 2', 'Band 3', 'Ref', 'Delta', 'Aux']
    for i, (tc, tn) in enumerate(zip(t_cols, t_names)):
        by = sy(548 + i * 25)
        add(f'<polygon points="642,{by} 654,{by-7} 654,{by+12} 642,{by+19}" fill="{C["slate_mid"]}" stroke="#475569" stroke-width="0.8"/>')
        if i == 0:
            add(f'<polygon points="540,{by} 552,{by-7} 654,{by-7} 642,{by}" fill="{C["blue_outer"]}" stroke="#475569" stroke-width="0.8"/>')
        add(f'<rect x="540" y="{by}" width="102" height="19" rx="2" fill="{tc}" stroke="#334155" stroke-width="0.9"/>')
        add(f'<text x="510" y="{by+13.5}" text-anchor="middle" class="sm">{tn}</text>')
        for gx in range(560, 640, 20):
            add(f'<line x1="{gx}" y1="{by}" x2="{gx}" y2="{by+19}" stroke="#334155" stroke-width="0.6" opacity="0.45"/>')
    add(tx('width_d', 590, sy(707), scale=1.35, max_w=110, max_h=20))

    add(f'<rect x="682" y="{sy(508)}" width="192" height="212" rx="8" fill="{C["blue_mid"]}" stroke="{C["blue_stroke"]}"/>')
    add(f'<text x="778" y="{sy(529)}" text-anchor="middle" class="smb">4-Head Attention (6×6)</text>')
    attn_shades = [
        [0.85, 0.45, 0.30, 0.70, 0.65, 0.40],
        [0.40, 0.90, 0.55, 0.50, 0.75, 0.45],
        [0.25, 0.50, 0.88, 0.40, 0.60, 0.80],
        [0.65, 0.45, 0.35, 0.82, 0.70, 0.30],
        [0.60, 0.72, 0.58, 0.68, 0.86, 0.52],
        [0.35, 0.45, 0.78, 0.30, 0.55, 0.92],
    ]
    ax0, ay0, ac = 724, sy(540), 20
    attn_keys = ('z1_m', 'z2_m', 'z3_m', 'at_x0', 'at_dx', 'at_t')
    for r in range(6):
        add(tx(attn_keys[r], ax0 - 15, ay0 + r * ac + 9, scale=1.22, max_w=24, max_h=16))
        add(tx(attn_keys[r], ax0 + r * ac + 9, ay0 + 6 * ac + 10, scale=1.22, max_w=18, max_h=16))
        for c in range(6):
            v = attn_shades[r][c]
            fill_c = '#1E40AF' if v > 0.80 else ('#3B82F6' if v > 0.62 else ('#93C5FD' if v > 0.45 else C['blue_outer']))
            add(f'<rect x="{ax0+c*ac}" y="{ay0+r*ac}" width="{ac-2}" height="{ac-2}" rx="2" fill="{fill_c}" stroke="{C["blue_mid"]}"/>')
    add(f'<rect x="692" y="{sy(684)}" width="172" height="28" rx="5" fill="{C["blue_inner"]}" stroke="{C["blue_stroke"]}"/>')
    add(tx('h_fuse_b', 778, sy(698), scale=1.22, max_w=160, max_h=22))

    # (c) Composite Training Objective
    add(f'<rect x="908" y="{sy(470)}" width="448" height="266" rx="11" fill="{C["coral_outer"]}" stroke="{C["coral_stroke"]}" stroke-width="1.4" stroke-dasharray="6,4"/>')
    add(f'<text x="1132" y="{sy(494)}" text-anchor="middle" class="sec">(c) Asymmetric &amp; Physics Objective (Training Only)</text>')

    lx, ly, lw, lh = 922, sy(508), 198, 138
    add(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="{C["coral_mid"]}" stroke="{C["coral_stroke"]}"/>')
    add(f'<text x="{lx+lw/2:.1f}" y="{ly+19}" text-anchor="middle" class="smb">Asymmetric Penalty Loss</text>')
    cx, cy = lx + lw * 0.48, ly + lh - 28
    add(f'<line x1="{lx+14}" y1="{cy}" x2="{lx+lw-14}" y2="{cy}" stroke="#475569" stroke-width="1"/>')
    add(f'<line x1="{cx}" y1="{ly+28}" x2="{cx}" y2="{cy+4}" stroke="#475569" stroke-dasharray="3,2" stroke-width="1"/>')
    sym_pts, asym_pts = [], []
    for k in range(-10, 11):
        u = k / 10.0
        px_i = cx + u * 74
        sym_pts.append((px_i, cy - (u * u) * 66))
        w_as = 1.60 if u > 0 else 1.0
        asym_pts.append((px_i, cy - min(1.04, w_as * u * u) * 66))
    add(f'<polyline fill="none" stroke="#64748B" stroke-width="1.4" stroke-dasharray="3,2" points="{_pts(sym_pts)}"/>')
    add(f'<polyline fill="none" stroke="#BE123C" stroke-width="2.2" points="{_pts(asym_pts)}"/>')
    add(tx('loss_w1', cx - 42, ly + 38, scale=1.28, max_w=46, max_h=20))
    add(tx('loss_w2', cx + 28, ly + 38, scale=1.32, max_w=54, max_h=22, color='#9F1239'))
    add(tx('err_x', lx + lw / 2.0, ly + lh - 12, scale=1.35, max_w=100, max_h=20))

    add(f'<rect x="1130" y="{sy(508)}" width="212" height="138" rx="8" fill="{C["teal_mid"]}" stroke="{C["teal_stroke"]}"/>')
    add(f'<text x="1236" y="{sy(527)}" text-anchor="middle" class="smb">Physics Residual Constraint</text>')
    add(f'<rect x="1142" y="{sy(538)}" width="188" height="30" rx="5" fill="{C["teal_inner"]}" stroke="{C["teal_stroke"]}"/>')
    add(tx('pde_s', 1236, sy(553), scale=1.32, max_w=176, max_h=24))
    add(f'<rect x="1142" y="{sy(574)}" width="188" height="28" rx="5" fill="{C["teal_outer"]}" stroke="{C["teal_stroke"]}"/>')
    add(tx('pde_d', 1236, sy(588), scale=1.35, max_w=176, max_h=22))
    add(tx('l_phys', 1236, sy(625), scale=1.28, max_w=196, max_h=26))

    add(f'<rect x="922" y="{sy(656)}" width="420" height="64" rx="8" fill="{C["coral_mid"]}" stroke="{C["coral_stroke"]}"/>')
    add(tx('l_total', 1132, sy(688), scale=1.32, max_w=404, max_h=52))

    add('</svg>')
    return '\n'.join(el), audit


def build_symmetric_drawio() -> str:
    """Build synchronized 4-side symmetric Draw.io XML for the generic example architecture."""
    def sy(y: float) -> float:
        return y + Y_SHIFT

    mxfile = ET.Element('mxfile', host='app.diagrams.net', type='device')
    diagram = ET.SubElement(mxfile, 'diagram', id='example_arch', name='Example-Architecture')
    model = ET.SubElement(
        diagram, 'mxGraphModel',
        dx='1380', dy='716', grid='1', gridSize='10', guides='1',
        tooltips='1', connect='1', arrows='1', fold='1', page='1',
        pageScale='1', pageWidth='1380', pageHeight='716', math='1', shadow='0'
    )
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')
    cid = 2

    def next_id() -> str:
        nonlocal cid
        cid += 1
        return f'e_{cid}'

    def add_box(cell_id: str, value: str, x: float, y: float, w: float, h: float, style: str) -> str:
        cell = ET.SubElement(root, 'mxCell', id=cell_id, value=value, style=style, vertex='1', parent='1')
        ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as': 'geometry'})
        return cell_id

    def add_edge(src: str, dst: str, label: str = '', style: str = 'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#334155;strokeWidth=1.5;endArrow=classic;endFill=1;fontFamily=Times New Roman;') -> None:
        cell = ET.SubElement(root, 'mxCell', id=next_id(), value=label, style=style, edge='1', parent='1', source=src, target=dst)
        ET.SubElement(cell, 'mxGeometry', relative='1', **{'as': 'geometry'})

    add_box('sec1', '<b>1. Signal Input</b><br>3 Spectral Bands (D bins)', 24, sy(68), 174, 354,
            'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#EAF1FB;strokeColor=#3B6EC2;strokeWidth=1.5;verticalAlign=top;fontFamily=Times New Roman;fontSize=14;spacingTop=8;')
    add_box('in_z', '\\(B_1, B_2, B_3\\)', 36, sy(130), 150, 148,
            'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCE7F8;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=13;')
    add_box('in_x', '\\(x, x_0 \\in \\mathbb{R}^{D}\\)', 36, sy(304), 150, 44,
            'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCE7F8;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=13;')
    add_box('in_t', '\\(\\tau \\in \\mathbb{R}^{1},\\; c\\)', 36, sy(360), 150, 42,
            'rounded=1;whiteSpace=wrap;html=1;fillColor=#CFE0F5;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=13;')

    add_box('sec2a', '<b>2a. Domain Align</b>', 220, sy(68), 136, 198,
            'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=5 3;fillColor=#EBF4F6;strokeColor=#2E7588;strokeWidth=1.4;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=8;')
    add_box('da_1', '\\(c=c_0:\\; x_{\\mathrm{eff}}=x\\)', 230, sy(106), 116, 40, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCECEF;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=12;')
    add_box('da_2', '\\(c\\neq c_0:\\; \\mathrm{FiLM}(e_c)\\)', 230, sy(154), 116, 46, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#CCE3E8;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=12;')
    add_box('da_3', '\\(e_c=\\Delta c\\cdot\\mathrm{Emb}(c)\\)', 230, sy(208), 116, 46, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCECEF;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=11.5;')
    add_box('op_sub', '\\(\\ominus\\)', 272, sy(288), 32, 32, 'ellipse;whiteSpace=wrap;html=1;fillColor=#E2E9F0;strokeColor=#475569;fontFamily=Times New Roman;fontSize=14;')
    add_box('box_dx', '\\(\\Delta x = x_{\\mathrm{eff}} - x_0\\)', 222, sy(346), 132, 50, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#E2E9F0;strokeColor=#475569;fontFamily=Times New Roman;fontSize=12.5;')

    add_box('sec2b', '<b>2b. 3-Band Gate</b>', 374, sy(68), 134, 354,
            'rounded=1;whiteSpace=wrap;html=1;fillColor=#FBF5E6;strokeColor=#C2881E;strokeWidth=1.5;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=8;')
    add_box('g_mlp', '\\(\\mathrm{MLP}_{3D\\to 24\\to 3}+\\sigma\\)', 384, sy(106), 114, 42, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F5E9CE;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12;')
    add_box('g_1', '\\(\\alpha_1\\;\\mathrm{Band}\\;1\\)', 384, sy(160), 114, 30, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F6ECD3;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12;')
    add_box('g_2', '\\(\\alpha_2\\;\\mathrm{Band}\\;2\\)', 384, sy(196), 114, 30, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F1DFB6;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12;')
    add_box('g_3', '\\(\\alpha_3\\;\\mathrm{Band}\\;3\\)', 384, sy(232), 114, 30, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#EAD096;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12;')
    add_box('op_mg', '\\(\\otimes\\)', 425, sy(288), 32, 32, 'ellipse;whiteSpace=wrap;html=1;fillColor=#F7D560;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=14;')
    add_box('box_dxg', '\\(\\widetilde{\\Delta x}=\\Delta x\\odot\\alpha\\)', 382, sy(346), 118, 50, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F5E9CE;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12;')

    add_box('sec3', '<b>3. Token-Attention Encoder</b>', 524, sy(68), 358, 354,
            'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#EAF1FB;strokeColor=#3B6EC2;strokeWidth=1.7;verticalAlign=top;fontFamily=Times New Roman;fontSize=14;spacingTop=8;')
    for idx, (col, st, lbl) in enumerate([
        ('#F6ECD3', '#C2881E', '\\(T_1:\\mathrm{Band}_1\\)'),
        ('#F1DFB6', '#C2881E', '\\(T_2:\\mathrm{Band}_2\\)'),
        ('#EAD096', '#C2881E', '\\(T_3:\\mathrm{Band}_3\\)'),
        ('#CFE0F5', '#3B6EC2', '\\(T_{\\mathrm{ref}}:x_0\\)'),
        ('#C1D5F4', '#3B6EC2', '\\(T_{\\mathrm{chg}}:\\widetilde{\\Delta x}\\)'),
        ('#CCE3E8', '#2E7588', '\\(T_\\tau:\\tau\\)'),
    ]):
        add_box(f'bt_{idx+1}', lbl, 538, sy(138 + idx * 43), 76, 34, f'rounded=1;whiteSpace=wrap;html=1;fillColor={col};strokeColor={st};fontFamily=Times New Roman;fontSize=11.5;')
    add_box('b_ppos', '\\(\\oplus\\) \\(P_{\\mathrm{pos}}\\)', 631, sy(254), 20, 20, 'ellipse;whiteSpace=wrap;html=1;fillColor=#C1D5F4;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=11;')
    add_box('b_trf', '<b>Transformer × 2</b><br><b>Q  K  V</b><br>4-Head MHSA<br>FFN &amp; LN<br>\\(d=48,\\;\\mathrm{GELU}\\)', 666, sy(114), 120, 286, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FBF5E6;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=12.5;')
    add_box('b_z', '\\(\\mathbf{Z}=E_{1:3}\\)<br>\\(\\mathbb{R}^{3\\times d}\\)', 806, sy(118), 60, 76, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#CFE0F5;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=12;')
    add_box('b_fuse', 'Mean &amp; Fuse', 806, sy(212), 60, 62, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCE7F8;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=12;')
    add_box('e_h', '\\(\\mathbf{h}\\in\\mathbb{R}^{d}\\)', 798, sy(316), 76, 46, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#C1D5F4;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=12;')
    add_edge('bt_4', 'b_ppos'); add_edge('b_ppos', 'b_trf'); add_edge('b_trf', 'b_z'); add_edge('b_trf', 'b_fuse'); add_edge('b_fuse', 'e_h')

    add_box('sec4', '<b>4. Dual-Branch Heads</b>', 894, sy(68), 248, 354, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#EDF2F7;strokeColor=#475569;strokeWidth=1.5;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=8;')
    add_box('hq', '<b>Primary Branch</b><br>\\(\\hat{u}_1^{\\mathrm{base}} + \\Delta c\\,\\delta_1(\\mathbf{h},\\tau,e_c) \\to \\hat{u}_1\\in\\mathbb{R}^1\\)', 906, sy(100), 182, 122, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#FBF0F2;strokeColor=#BE4B64;fontFamily=Times New Roman;fontSize=12;')
    add_box('hv', '<b>Modulator Branch</b><br>Mean Response → \\(\\hat{u}_2\\in\\mathbb{R}^1\\)', 906, sy(232), 182, 92, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#EBF4F6;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=12;')
    add_box('op_prod', '\\(\\otimes\\)', 1097, sy(199), 34, 34, 'ellipse;whiteSpace=wrap;html=1;fillColor=#F7D560;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=15;')
    add_box('fact_id', '\\(y=\\dfrac{\\Phi}{\\Phi_0}=\\dfrac{A\\cdot M}{A_0\\cdot M_0}=u_1\\cdot u_2\\Longrightarrow \\hat{y} = \\hat{u}_1 \\cdot \\hat{u}_2\\)', 902, sy(334), 232, 78, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#F5E9CE;strokeColor=#C2881E;fontFamily=Times New Roman;fontSize=11.5;')

    add_box('sec5', '<b>5. Adaptive Calibration</b>', 1164, sy(68), 192, 354, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#EBF4F6;strokeColor=#2E7588;strokeWidth=1.5;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=8;')
    add_box('cal_b', 'Conformal Update<br>\\(q_{t+1}=q_t+\\gamma(\\alpha-\\mathrm{err}_t)\\)', 1174, sy(108), 172, 62, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCECEF;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=11.5;')
    add_box('out_c', 'Pred + Band (Tail 20%)', 1174, sy(180), 172, 172, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCECEF;strokeColor=#2E7588;fontFamily=Times New Roman;fontSize=12;')
    add_box('tail_b', '\\(\\mathrm{MAE}\\!\\downarrow\\quad\\mathrm{RMSE}\\!\\downarrow\\quad\\mathrm{Tail}\\!\\downarrow\\)', 1174, sy(364), 172, 44, 'rounded=1;whiteSpace=wrap;html=1;fillColor=#DCE7F8;strokeColor=#3B6EC2;fontFamily=Times New Roman;fontSize=12;')

    add_box('zoom_a', '<b>(a) Subspace Decorrelation</b><br><br>\\(S = \\hat{\\mathbf{Z}}\\hat{\\mathbf{Z}}^\\top\\in\\mathbb{R}^{3\\times 3}\\)<br><br>\\(\\mathcal{L}_{\\mathrm{decorr}} = \\|\\hat{\\mathbf{Z}}\\hat{\\mathbf{Z}}^\\top - I_3\\|_F^2\\)',
            24, sy(470), 418, 266, 'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#FBF5E6;strokeColor=#C2881E;strokeWidth=1.4;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=12;')
    add_box('zoom_b', '<b>(b) Token Tensor &amp; Self-Attention</b><br><br>\\(\\mathbf{T}\\in\\mathbb{R}^{6\\times d}\\)   4-Head Attention (6×6)<br><br>\\(\\mathbf{h} = \\bar{\\mathbf{Z}} + \\mathrm{Fuse}(\\bar{\\mathbf{Z}}\\|\\bar{E}_{4:6})\\)',
            462, sy(470), 426, 266, 'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#EAF1FB;strokeColor=#3B6EC2;strokeWidth=1.4;verticalAlign=top;fontFamily=Times New Roman;fontSize=13.5;spacingTop=12;')
    add_box('zoom_c', '<b>(c) Asymmetric &amp; Physics Objective (Training Only)</b><br><br>Asymmetric Penalty Loss   \\(\\mathcal{L}_{\\mathrm{phys}}=\\|\\mathcal{F}-\\partial_\\tau s\\|_2^2\\)<br><br>\\(\\mathcal{L} = \\frac{1}{3}(\\mathcal{L}_{\\mathrm{asym}}^y + \\mathcal{L}_{\\mathrm{asym}}^1 + \\mathcal{L}_2) + \\lambda_1\\mathcal{L}_{\\mathrm{decorr}} + \\lambda_2\\mathcal{L}_{\\mathrm{phys}} + \\lambda_3\\mathcal{L}_{\\mathrm{reg}}\\)',
            908, sy(470), 448, 266, 'rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#FBF0F2;strokeColor=#BE4B64;strokeWidth=1.4;verticalAlign=top;fontFamily=Times New Roman;fontSize=13;spacingTop=12;')

    add_edge('in_x', 'da_2'); add_edge('in_x', 'op_sub'); add_edge('da_3', 'op_sub')
    add_edge('op_sub', 'box_dx'); add_edge('da_1', 'g_mlp'); add_edge('g_mlp', 'g_1')
    add_edge('g_3', 'op_mg'); add_edge('box_dx', 'op_mg'); add_edge('op_mg', 'box_dxg')
    add_edge('box_dxg', 'sec3'); add_edge('e_h', 'hq'); add_edge('e_h', 'hv')
    add_edge('hq', 'op_prod'); add_edge('hv', 'op_prod'); add_edge('op_prod', 'out_c')
    dash_st = 'edgeStyle=straight;dashed=1;dashPattern=5 4;strokeColor=#64748B;strokeWidth=1.3;endArrow=none;'
    add_edge('sec2b', 'zoom_a', style=dash_st)
    add_edge('sec3', 'zoom_b', style=dash_st)
    add_edge('sec4', 'zoom_c', style=dash_st)

    tree = ET.ElementTree(mxfile)
    ET.indent(tree, space='  ')
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(mxfile, encoding='unicode')


def main() -> None:
    parser = argparse.ArgumentParser(description='Generate generic 4-side symmetric architecture diagram example.')
    parser.add_argument('--out', type=Path, default=Path('./dist'), help='Output directory')
    args = parser.parse_args()

    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    tex_map = compile_tex_formulas(FORMULAS, pad_pt=2.2)
    print(f'[TeX] Compiled {len(tex_map)} padded vector formulas.', flush=True)

    svg_str, audit = build_symmetric_svg(tex_map)
    shrunk = [(k, sc, mw) for (k, sc, w, h, mw, mh) in audit if sc < 1.20]
    print(f'[BBox Audit] total_formulas={len(audit)} shrunk_below_1.2={shrunk}', flush=True)

    svg_path = out_dir / 'Example_Architecture.svg'
    pdf_path = out_dir / 'Example_Architecture.pdf'
    png_std_path = out_dir / 'Example_Architecture.png'
    png_600_path = out_dir / 'Example_Architecture_600dpi.png'
    drawio_path = out_dir / 'Example_Architecture.drawio'

    svg_path.write_text(svg_str, encoding='utf-8')
    drawio_path.write_text(build_symmetric_drawio(), encoding='utf-8')

    export_svg_to_pdf_and_png(
        svg_path=svg_path,
        pdf_path=pdf_path,
        page_w_in=13.8,
        page_h_in=7.16,
        png_specs=[(png_std_path, 185), (png_600_path, 600)],
        bg_hex='#FBFBFD',
        bg_rgb=(251, 251, 253),
        enforce_symmetry=True,
    )
    print(f'[Done] Exported SVG, PDF, 185 DPI PNG, 600 DPI PNG, and Draw.io to {out_dir}', flush=True)


if __name__ == '__main__':
    main()
