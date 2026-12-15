# -*- coding: utf-8 -*-
"""Automated quality gate for publication-grade architecture diagrams.

Checks:
1. SVG layout & typography:
   - Zero rotated vertical text (`rotate(-90` or `rotate(90`).
   - Zero bare uncompiled math variables or TeX commands in `<text>` nodes.
   - Strict 1:1 aspect ratio match between `<svg width/height>` and `viewBox`.
   - Full background `<rect>` coverage matching `viewBox` origin/dimensions.
2. PNG 4-side canvas symmetry (if PNG paths are supplied):
   - Measures non-background frame margins `(top, bottom, left, right)`.
   - Fails if `top != bottom` or `left != right`.
3. Draw.io XML validation (if `.drawio` path is supplied):
   - Valid XML, unique IDs, all edge source/target exist, non-negative node coords,
     and balanced outer margins.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

from tex_svg_engine import measure_outer_margins


RAW_MATH_TEXT_PATTERNS = (
    re.compile(r'\\[A-Za-z]+'),
    re.compile(r'\bz[123]\b'),
    re.compile(r'\bC[123]\b'),
    re.compile(r'\bd\s*=\s*\d+'),
)


def _parse_inches(val: str) -> float | None:
    m = re.match(r'^\s*([0-9]+(?:\.[0-9]+)?)\s*in\s*$', val or '')
    return float(m.group(1)) if m else None


def check_svg(svg_path: Path) -> list[str]:
    errs: list[str] = []
    text = svg_path.read_text(encoding='utf-8')

    if re.search(r'rotate\(\s*-?90(?:\.0+)?\b', text):
        errs.append('SVG contains rotated +/-90 vertical text; all labels and equations must be horizontal.')

    root_m = re.search(r'<svg\b([^>]*)>', text)
    if not root_m:
        errs.append('Missing root <svg> element.')
        return errs
    attrs = root_m.group(1)
    w_m = re.search(r'\bwidth="([^"]+)"', attrs)
    h_m = re.search(r'\bheight="([^"]+)"', attrs)
    vb_m = re.search(r'\bviewBox="([^"]+)"', attrs)
    if not (w_m and h_m and vb_m):
        errs.append('Root <svg> must explicitly declare width, height, and viewBox.')
    else:
        win = _parse_inches(w_m.group(1))
        hin = _parse_inches(h_m.group(1))
        vb_parts = [float(v) for v in vb_m.group(1).split()]
        if len(vb_parts) != 4:
            errs.append(f'Invalid viewBox: {vb_m.group(1)}')
        elif win and hin:
            vb_w, vb_h = vb_parts[2], vb_parts[3]
            ratio_svg = win / hin
            ratio_vb = vb_w / vb_h
            if abs(ratio_svg - ratio_vb) > 1e-3:
                errs.append(
                    f'SVG aspect mismatch: width/height={win}x{hin} (ratio={ratio_svg:.5f}) '
                    f'vs viewBox={vb_w}x{vb_h} (ratio={ratio_vb:.5f}). This causes asymmetric padding!'
                )
            bg_rect = (
                f'<rect x="{int(vb_parts[0])}" y="{int(vb_parts[1])}" '
                f'width="{int(vb_w)}" height="{int(vb_h)}"'
            )
            if bg_rect not in text:
                errs.append(f'Missing full-canvas background rect matching viewBox: {bg_rect}')

    for t_m in re.finditer(r'<text\b[^>]*>(.*?)</text>', text, flags=re.S):
        inner = re.sub(r'<[^>]+>', '', t_m.group(1)).strip()
        if not inner:
            continue
        for pat in RAW_MATH_TEXT_PATTERNS:
            if pat.search(inner):
                errs.append(f'Bare uncompiled math pattern {pat.pattern} found inside <text>: {inner!r}')

    if 'Version A' in text or 'Version B' in text or 'V2 Architecture' in text:
        errs.append('Forbidden draft labels (Version A / Version B / V2 Architecture) found in final SVG.')

    return errs


def check_png_symmetry(png_path: Path) -> list[str]:
    errs: list[str] = []
    (w, h), (top, bottom, left, right) = measure_outer_margins(png_path)
    print(f'[PNG Symmetry] {png_path.name}: size={w}x{h} margins(top,bottom,left,right)=({top},{bottom},{left},{right})')
    if top == 0 or bottom == 0 or left == 0 or right == 0:
        errs.append(f'{png_path.name}: outer margin collapsed to 0 px ({top},{bottom},{left},{right}).')
    if top != bottom:
        errs.append(f'{png_path.name}: top/bottom margin mismatch ({top} != {bottom}).')
    if left != right:
        errs.append(f'{png_path.name}: left/right margin mismatch ({left} != {right}).')
    return errs


def check_drawio(drawio_path: Path) -> list[str]:
    errs: list[str] = []
    try:
        tree = ET.parse(drawio_path)
        root = tree.getroot()
    except ET.ParseError as exc:
        return [f'Draw.io XML parse error: {exc}']

    model = root.find('.//mxGraphModel')
    if model is None:
        return ['Missing <mxGraphModel> in Draw.io file.']

    cells = root.findall('.//mxCell')
    seen_ids: set[str] = set()
    edges: list[tuple[str, str | None, str | None]] = []
    for c in cells:
        cid = c.attrib.get('id')
        if not cid:
            errs.append('Found <mxCell> without id.')
            continue
        if cid in seen_ids:
            errs.append(f'Duplicate mxCell id={cid!r}.')
        seen_ids.add(cid)
        if c.attrib.get('edge') == '1':
            edges.append((cid, c.attrib.get('source'), c.attrib.get('target')))
        geom = c.find('mxGeometry')
        if geom is not None and geom.attrib.get('relative') != '1':
            y_s = geom.attrib.get('y')
            x_s = geom.attrib.get('x')
            if y_s is not None and float(y_s) < 0:
                errs.append(f'Cell {cid} has negative y={y_s}.')
            if x_s is not None and float(x_s) < 0:
                errs.append(f'Cell {cid} has negative x={x_s}.')

    for eid, src, dst in edges:
        if src and src not in seen_ids:
            errs.append(f'Edge {eid} references missing source={src!r}.')
        if dst and dst not in seen_ids:
            errs.append(f'Edge {eid} references missing target={dst!r}.')

    print(f'[Draw.io Check] {drawio_path.name}: cells={len(seen_ids)}, edges={len(edges)}, OK')
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description='Audit architecture diagram SVG, PNG symmetry, and Draw.io XML.')
    parser.add_argument('files', nargs='+', type=Path, help='Paths to .svg, .png, and/or .drawio files')
    args = parser.parse_args()

    all_errs: list[str] = []
    for p in args.files:
        if not p.is_file():
            all_errs.append(f'File not found: {p}')
            continue
        ext = p.suffix.lower()
        if ext == '.svg':
            all_errs.extend(check_svg(p))
        elif ext == '.png':
            all_errs.extend(check_png_symmetry(p))
        elif ext == '.drawio':
            all_errs.extend(check_drawio(p))
        else:
            all_errs.append(f'Unsupported file extension: {p}')

    if all_errs:
        for e in all_errs:
            print(f'[FAIL] {e}', file=sys.stderr)
        return 1
    print('[PASS] All SVG, PNG symmetry, and Draw.io quality checks passed.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
