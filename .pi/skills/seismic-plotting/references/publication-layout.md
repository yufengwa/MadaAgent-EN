# Publication plates with compact LaTeX layouts

## Fix coordinates before laying out the plate

1. Define the test plate in `trials/SConstruct.report`. After acceptance, declare formal plate dependencies on verified formal RSF/VPL/PDF in the root `SConstruct`. Do not consume trial plates or modify stage QC figures. Match actual axis ranges, ticks, orientations, plot area sizes, clip, and color map across comparison panels. Check the alignment of plot areas against actual lines and times before sharing labels. Preserve margins when hiding duplicate labels. Alignment of PDF page edges alone is insufficient.
2. Use one or two columns sized to the journal column width or report body. Space columns for the final dimensions. Comparisons may use rows for sections and columns for algorithms, or rows for shots/CMPs and columns for steps. The default Stage 3 comparison can use a 2×2 layout with inline and crossline as rows and 1D/3D RMS trial stacks as columns. If labels are too small, use a separate figure for each line. Preserve all valid data. Keep separate units and color bars for panels showing different physical quantities.
3. In LaTeX, use `graphicx` to include accepted PDFs from the first four stages' `figures/`. Use `minipage`, `tabular`, or publisher-supported `subcaption` for consistent layout and titles. Share axis names and color bars only when physical meaning and scale match. Use `trim`/`clip` for whitespace only. Preserve coordinates, color bars, traces, and valid grid points. Re-export the source figure if axis ranges or ticks need changing. Keep aspect ratios and avoid forcing separate scales on the two axes.
4. Save trial layouts and compile logs in `work/report/trial/`, and formal plate `.tex` and PDF in `work/report/figures/`. Reference them from report Markdown, for example `figures/plate_stack.pdf`. In captions or a record in the same directory, identify each panel's original stage path, line/shot/CMP ID, displayed quantity and window, shared scale, and processing differences. When reproducible plates are requested, declare the `.tex`, source PDFs, and output PDF in the task-root `SConstruct` without a child build graph. If LaTeX dependencies are missing, retain available panels and report that the plate was not compiled.

## Minimal example: two trial stacks on one line

Replace these placeholder filenames with two existing PDFs from the task on matching axes and scales. An already completed no-NMO stack is optional. The standalone plate example needs LaTeX `standalone` and `graphicx`. Run layout from the task root and review the figure at the **actual report or journal size**. The example's 174 mm width is illustrative.

```tex
% work/report/figures/plate_stack.tex
\documentclass[border=1pt]{standalone}
\usepackage{graphicx}
\newcommand{\stackpanel}[2]{%
  \begin{minipage}[t]{86mm}%
    \centering\footnotesize\textbf{#1}\par\smallskip
    \includegraphics[width=\linewidth]{#2}\par
  \end{minipage}%
}
\begin{document}
\stackpanel{(a) Brute stack: shared 1D RMS NMO}{work/velocity/figures/inline027_rms1d_trial.pdf}\hspace{2mm}%
\stackpanel{(b) Trial stack: interpolated 3D RMS NMO}{work/velocity/figures/inline027_rms3d_trial.pdf}%
\end{document}
```

When `work/report/trial/` and `work/report/figures/` already exist, compile to `trial/` from the task root. After checking the plate, declare the formal inputs and output in the root graph.

```bash
xelatex -interaction=nonstopmode -halt-on-error \
  -output-directory=work/report/trial work/report/figures/plate_stack.tex

```

Before release, view the trial plate and check alignment of plot areas and ticks, panel order against captions, scales against reference panels, units, and absence of clipping and overlap. At the final print width, text, velocity curves, and seismic events must remain legible. In the root graph, rebuild `work/report/figures/plate_stack.pdf` from accepted `.tex` and formal source PDFs. Use a build directory within `work/report/build/` for the formal `-output-directory` so files like `.aux` and `.log` stay out of `figures/`. Publish only the final PDF. Keep trial auxiliary files and logs in `trial/`.
