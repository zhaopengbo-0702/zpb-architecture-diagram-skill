# -*- coding: utf-8 -*-
"""Cross-platform publication-grade TeX-in-SVG architecture diagram engine.

Core capabilities:
1. Auto-discovers LaTeX (`latex`), `dvisvgm`, `pdftoppm`, and headless Chromium/Edge/Chrome.
2. Pre-compiles mathematical formulas with `mathptmx` + `dvisvgm --exact --no-fonts` into
   font-independent SVG `<path>` graphics with glyph ID scoping.
3. Expands every formula viewBox by +/- `pad_pt` (default 2.2 pt) + `overflow="visible"`
   to eliminate clipped tildes/subscripts/superscripts, and applies micro-stroke compensation
   (`stroke-width="0.22"`) to prevent anti-aliasing thinning.
4. Enforces pixel-exact 4-side outer canvas symmetry (`top == bottom == left == right`)
   on rasterized PNG exports via bounding-box envelope normalization.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Iterable, Sequence, Tuple

import numpy as np
from PIL import Image


def find_executable(env_key: str, names: Sequence[str], extra_globs: Sequence[str] = ()) -> Path:
    """Locate a required CLI executable across env vars, PATH, and standard OS install paths."""
    env_val = os.environ.get(env_key, '').strip()
    if env_val and Path(env_val).is_file():
        return Path(env_val)
    for name in names:
        hit = shutil.which(name)
        if hit:
            return Path(hit)
    for pattern in extra_globs:
        for match in sorted(Path('/').glob(pattern.lstrip('/')), reverse=True) if os.name != 'nt' else []:
            if match.is_file():
                return match
        if os.name == 'nt':
            drive, rest = os.path.splitdrive(pattern)
            if drive and rest:
                base = Path(drive + '\\')
                for match in sorted(base.glob(rest.lstrip('\\/')), reverse=True):
                    if match.is_file():
                        return match
    raise FileNotFoundError(
        f'Executable not found for {env_key} (tried {list(names)}). '
        f'Install the dependency or set environment variable {env_key}.'
    )


def discover_toolchain() -> dict[str, Path]:
    """Discover latex, dvisvgm, pdftoppm, and headless browser executables."""
    latex_exe = find_executable(
        'LATEX_EXE',
        ['latex', 'latex.exe'],
        [
            r'D:\texlive\*\bin\windows\latex.exe',
            r'C:\texlive\*\bin\windows\latex.exe',
            r'C:\Program Files\MiKTeX\miktex\bin\x64\latex.exe',
            '/Library/TeX/texbin/latex',
            '/usr/bin/latex',
        ],
    )
    dvisvgm_exe = find_executable(
        'DVISVGM_EXE',
        ['dvisvgm', 'dvisvgm.exe'],
        [
            r'D:\texlive\*\bin\windows\dvisvgm.exe',
            r'C:\texlive\*\bin\windows\dvisvgm.exe',
            r'C:\Program Files\MiKTeX\miktex\bin\x64\dvisvgm.exe',
            '/Library/TeX/texbin/dvisvgm',
            '/usr/bin/dvisvgm',
        ],
    )
    pdftoppm_exe = find_executable(
        'PDFTOPPM_EXE',
        ['pdftoppm', 'pdftoppm.exe'],
        [
            r'D:\texlive\*\bin\windows\pdftoppm.exe',
            r'C:\texlive\*\bin\windows\pdftoppm.exe',
            r'C:\Program Files\poppler*\Library\bin\pdftoppm.exe',
            '/opt/homebrew/bin/pdftoppm',
            '/usr/bin/pdftoppm',
        ],
    )
    browser_exe = find_executable(
        'BROWSER_EXE',
        ['msedge', 'msedge.exe', 'google-chrome', 'chrome', 'chrome.exe', 'chromium', 'chromium-browser'],
        [
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
            r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
            '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        ],
    )
    return {
        'latex': latex_exe,
        'dvisvgm': dvisvgm_exe,
        'pdftoppm': pdftoppm_exe,
        'browser': browser_exe,
    }


def compile_tex_formulas(
    formulas: dict[str, str],
    pad_pt: float = 2.2,
    latex_exe: Path | None = None,
    dvisvgm_exe: Path | None = None,
) -> dict[str, dict]:
    """Compile all LaTeX formulas into padded, ID-scoped vector SVG snippets."""
    if latex_exe is None or dvisvgm_exe is None:
        tools = discover_toolchain()
        latex_exe = latex_exe or tools['latex']
        dvisvgm_exe = dvisvgm_exe or tools['dvisvgm']

    keys = list(formulas.keys())
    if not keys:
        return {}

    with tempfile.TemporaryDirectory(prefix='arch_tex_') as tmpdir:
        tmp = Path(tmpdir)
        pages = '\n\\newpage\n'.join(formulas[k] for k in keys)
        tex_src = (
            '\\documentclass[11pt]{article}\n'
            '\\usepackage[paperwidth=9in,paperheight=1.5in,margin=0.05in]{geometry}\n'
            '\\usepackage{amsmath,amssymb,mathptmx}\n'
            '\\pagestyle{empty}\n'
            '\\setlength{\\parindent}{0pt}\n'
            '\\begin{document}\n'
            f'{pages}\n'
            '\\end{document}\n'
        )
        (tmp / 'eqs.tex').write_text(tex_src, encoding='utf-8')
        subprocess.run(
            [str(latex_exe), '-interaction=nonstopmode', 'eqs.tex'],
            cwd=tmp, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        subprocess.run(
            [str(dvisvgm_exe), '--exact', '--no-fonts', '--page=1-', '-v', '0', '-o', 'eq-%p.svg', 'eqs.dvi'],
            cwd=tmp, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

        svg_files = sorted(tmp.glob('eq-*.svg'))
        if len(svg_files) != len(keys):
            raise RuntimeError(f'Expected {len(keys)} TeX SVGs, got {len(svg_files)}')

        parsed: dict[str, dict] = {}
        for idx, (k, fpath) in enumerate(zip(keys, svg_files)):
            raw = fpath.read_text(encoding='utf-8')
            vb_m = re.search(r"viewBox=['\"]([^'\"]+)['\"]", raw)
            if not vb_m:
                raise RuntimeError(f'Missing viewBox in compiled TeX SVG for key={k}')
            vx, vy, vbw, vbh = [float(x) for x in vb_m.group(1).split()]
            vb_padded = f'{vx - pad_pt:.3f} {vy - pad_pt:.3f} {vbw + 2 * pad_pt:.3f} {vbh + 2 * pad_pt:.3f}'
            defs_m = re.search(r'<defs>(.*?)</defs>', raw, flags=re.S)
            defs_inner = defs_m.group(1) if defs_m else ''
            body_m = re.search(r"(<g id=['\"]page[^'\"]*['\"]>.*?</g>)", raw, flags=re.S)
            if not body_m:
                raise RuntimeError(f'Missing page group in compiled TeX SVG for key={k}')
            body_inner = body_m.group(1)

            prefix = f'tx{idx}_'
            defs_scoped = re.sub(r"id=(['\"])([^'\"]+)\1", rf"id=\1{prefix}\2\1", defs_inner)
            defs_scoped = re.sub(r"xlink:href=(['\"])#([^'\"]+)\1", rf"xlink:href=\1#{prefix}\2\1", defs_scoped)
            body_scoped = re.sub(r"xlink:href=(['\"])#([^'\"]+)\1", rf"xlink:href=\1#{prefix}\2\1", body_inner)
            body_scoped = re.sub(r"id=(['\"])([^'\"]+)\1", rf"id=\1{prefix}\2\1", body_scoped)

            parsed[k] = dict(
                vb=vb_padded,
                w=vbw + 2 * pad_pt,
                h=vbh + 2 * pad_pt,
                raw_w=vbw,
                raw_h=vbh,
                defs=defs_scoped,
                body=body_scoped,
            )
    return parsed


def place_tex(
    tex_map: dict[str, dict],
    key: str,
    cx: float,
    cy: float,
    scale: float = 1.60,
    *,
    max_w: float | None = None,
    max_h: float | None = None,
    color: str = '#0F172A',
    stroke_w: float = 0.22,
    audit: list | None = None,
) -> str:
    """Place a padded vector TeX formula centered horizontally at (cx, cy), auto-fitting within (max_w, max_h)."""
    info = tex_map[key]
    eff_scale = scale
    if max_w is not None and info['w'] * eff_scale > max_w:
        eff_scale = min(eff_scale, max_w / info['w'])
    if max_h is not None and info['h'] * eff_scale > max_h:
        eff_scale = min(eff_scale, max_h / info['h'])

    w = info['w'] * eff_scale
    h = info['h'] * eff_scale
    x = cx - w / 2.0
    y = cy - h / 2.0
    if audit is not None:
        audit.append((key, eff_scale, w, h, max_w, max_h))

    return (
        f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'viewBox="{info["vb"]}" overflow="visible">'
        f'<defs>{info["defs"]}</defs>'
        f'<g fill="{color}" stroke="{color}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round" paint-order="stroke fill">{info["body"]}</g>'
        f'</svg>'
    )


def measure_outer_margins(png_path: Path, bg_threshold: int = 235) -> Tuple[Tuple[int, int], Tuple[int, int, int, int]]:
    """Measure (W, H) and (top, bottom, left, right) pixel margins of the outermost non-background frame."""
    with Image.open(png_path) as im:
        arr = np.array(im.convert('RGB'))
    h, w = arr.shape[:2]
    mask = arr.min(axis=2) < bg_threshold
    ys, xs = np.where(mask)
    if len(ys) == 0 or len(xs) == 0:
        return (w, h), (0, 0, 0, 0)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    return (w, h), (y0, h - 1 - y1, x0, w - 1 - x1)


def enforce_exact_canvas_symmetry(
    png_path: Path,
    bg_rgb: Tuple[int, int, int] = (251, 251, 253),
    bg_threshold: int = 235,
) -> Tuple[int, int, int, int]:
    """Re-center outer frame so top == bottom == left == right (0 px asymmetry)."""
    with Image.open(png_path) as im:
        arr = np.array(im.convert('RGB'))
    h, w = arr.shape[:2]
    mask = arr.min(axis=2) < bg_threshold
    ys, xs = np.where(mask)
    if len(ys) == 0 or len(xs) == 0:
        return (0, 0, 0, 0)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    top, bottom = y0, h - 1 - y1
    left, right = x0, w - 1 - x1
    target_m = max(1, int(round((top + bottom + left + right) / 4.0)))
    core = arr[y0:y1 + 1, x0:x1 + 1]
    out_h = core.shape[0] + 2 * target_m
    out_w = core.shape[1] + 2 * target_m
    canvas = np.empty((out_h, out_w, 3), dtype=np.uint8)
    canvas[:, :] = bg_rgb
    canvas[target_m:target_m + core.shape[0], target_m:target_m + core.shape[1]] = core
    Image.fromarray(canvas).save(png_path)
    return (target_m, target_m, target_m, target_m)


def export_svg_to_pdf_and_png(
    svg_path: Path,
    pdf_path: Path,
    page_w_in: float,
    page_h_in: float,
    png_specs: Iterable[Tuple[Path, int]],
    *,
    bg_hex: str = '#FBFBFD',
    bg_rgb: Tuple[int, int, int] = (251, 251, 253),
    enforce_symmetry: bool = True,
    browser_exe: Path | None = None,
    pdftoppm_exe: Path | None = None,
) -> None:
    """Export SVG -> Vector PDF (headless browser) -> DPI-locked PNGs with exact canvas symmetry."""
    if browser_exe is None or pdftoppm_exe is None:
        tools = discover_toolchain()
        browser_exe = browser_exe or tools['browser']
        pdftoppm_exe = pdftoppm_exe or tools['pdftoppm']

    svg_text = svg_path.read_text(encoding='utf-8')
    html_path = svg_path.parent / f'.tmp_{svg_path.stem}.html'
    html_text = (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        f'<style>@page{{size:{page_w_in:.4f}in {page_h_in:.4f}in;margin:0}}'
        f'html,body{{margin:0;padding:0;background:{bg_hex};overflow:hidden}}'
        f'svg{{display:block;width:{page_w_in:.4f}in;height:{page_h_in:.4f}in}}</style>'
        f'</head><body>{svg_text}</body></html>'
    )
    html_path.write_text(html_text, encoding='utf-8')
    try:
        subprocess.run(
            [
                str(browser_exe), '--headless', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf_path}', html_path.resolve().as_uri(),
            ],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        for png_out, dpi in png_specs:
            stem = png_out.with_suffix('')
            subprocess.run(
                [str(pdftoppm_exe), '-png', '-r', str(dpi), '-singlefile', str(pdf_path), str(stem)],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            if enforce_symmetry:
                enforce_exact_canvas_symmetry(png_out, bg_rgb=bg_rgb)
    finally:
        if html_path.exists():
            html_path.unlink()
