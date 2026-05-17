import json
import subprocess
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
PPT = ROOT / "ppt"
WORKSPACE = PPT / "workspace" / "apms-deck"
SLIDES = WORKSPACE / "slides"
PREVIEW = WORKSPACE / "preview"
LAYOUT = WORKSPACE / "layout"
SKILL = Path.home() / ".codex" / "plugins" / "cache" / "openai-primary-runtime" / "presentations" / "26.430.10722" / "skills" / "presentations"
NODE = Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime" / "dependencies" / "node" / "bin" / "node.exe"


def p(path):
    return str(path).replace("\\", "/")


slides = [
    {
        "kicker": "FINAL YEAR CV PROJECT",
        "title": "Aerial progress monitoring built for construction evidence.",
        "body": "A full-stack AI platform for project timelines, drone image comparison, progress analytics, and PDF reporting.",
        "image": ROOT / "diagrams" / "system_architecture.png",
        "layout": "cover",
    },
    {
        "kicker": "PROBLEM",
        "title": "Manual progress reviews struggle to keep pace with real sites.",
        "body": "Construction stakeholders need objective evidence across dates. Manual photo review is slow, inconsistent, and difficult to convert into auditable progress reports.",
        "bullets": ["Scattered site photographs", "Subjective completion estimates", "Limited change visibility", "Slow report preparation"],
    },
    {
        "kicker": "OBJECTIVES",
        "title": "The system turns aerial imagery into a measurable timeline.",
        "body": "The implementation covers authentication, project management, uploads, CV comparison, analytics, reports, admin controls, and GitHub-ready documentation.",
        "bullets": ["Compare two survey dates", "Highlight changed regions", "Estimate completion percentage", "Generate project PDFs"],
    },
    {
        "kicker": "EXISTING SYSTEM",
        "title": "Traditional workflows preserve evidence but lose structure.",
        "body": "Existing site monitoring commonly depends on manual visits, spreadsheets, and unstructured image folders. The result is usable for observation, but weak for repeatable analytics.",
        "chart": [68, 46, 39, 24],
        "labels": ["Manual effort", "Repeatability", "Traceability", "Automation"],
    },
    {
        "kicker": "PROPOSED SYSTEM",
        "title": "A single workspace stores, compares, visualizes, and reports progress.",
        "body": "React provides the operator experience, Flask manages workflow APIs, SQLite stores metadata, and OpenCV generates explainable change overlays.",
        "image": ROOT / "diagrams" / "workflow.png",
    },
    {
        "kicker": "ARCHITECTURE",
        "title": "The architecture separates UI, APIs, services, storage, and reports.",
        "body": "This modular split keeps the codebase beginner-readable while still resembling a production application.",
        "image": ROOT / "diagrams" / "system_architecture.png",
    },
    {
        "kicker": "DATA FLOW",
        "title": "Uploaded evidence flows through metadata, storage, vision, and reporting.",
        "body": "The DFD shows how image files and project metadata are processed into analytics and downloadable evidence.",
        "image": ROOT / "diagrams" / "dfd_level_1.png",
    },
    {
        "kicker": "TECH STACK",
        "title": "The stack stays portable enough for university review and deployment.",
        "body": "Mandatory technologies are used directly: React, Tailwind, Flask, SQLite, OpenCV, NumPy, scikit-image, Matplotlib, Pandas, Pillow, and ReportLab.",
        "bullets": ["Frontend: React + Tailwind + Recharts", "Backend: Flask + SQLAlchemy + SQLite", "Vision: OpenCV + SSIM + contours", "Reports: ReportLab PDFs"],
    },
    {
        "kicker": "AI PIPELINE",
        "title": "SSIM makes visual change explainable instead of opaque.",
        "body": "The pipeline aligns images, computes structural similarity, thresholds the difference map, cleans it with morphology, extracts contours, and estimates progress.",
        "image": ROOT / "diagrams" / "activity.png",
    },
    {
        "kicker": "DATASET",
        "title": "A synthetic drone timeline makes the demo reproducible.",
        "body": "Five aerial stages simulate foundations, steel grids, cranes, vehicles, roofing, and finishing progress.",
        "image": ROOT / "dataset" / "synthetic_construction_site" / "site_alpha_2026-02-16_stage_3.jpg",
    },
    {
        "kicker": "DASHBOARD",
        "title": "The dashboard summarizes portfolio health at a glance.",
        "body": "Cards and trend charts expose active projects, upload volume, average completion, and project-level progress.",
        "image": ROOT / "screenshots" / "02-dashboard.png",
    },
    {
        "kicker": "UPLOAD FLOW",
        "title": "Survey uploads are analyzed as soon as they enter the project.",
        "body": "The upload page supports JPG, PNG, and ZIP input with capture dates and descriptions.",
        "image": ROOT / "screenshots" / "03-upload-page.png",
    },
    {
        "kicker": "COMPARISON",
        "title": "Changed construction regions are highlighted for review.",
        "body": "The comparison output includes source and target images, red overlays, bounding boxes, SSIM, changed area, and completion delta.",
        "image": ROOT / "screenshots" / "06-progress-comparison.png",
    },
    {
        "kicker": "ANALYTICS",
        "title": "Completion trends and forecasts convert imagery into project signals.",
        "body": "Recharts visualizations support progress statistics, timeline comparison, and short-horizon completion forecasts.",
        "image": ROOT / "screenshots" / "04-analytics-page.png",
    },
    {
        "kicker": "REPORTS AND ADMIN",
        "title": "The platform includes reporting and administrative control.",
        "body": "PDF generation supports viva/demo evidence, while the admin panel manages users, projects, and uploads.",
        "image": ROOT / "screenshots" / "08-admin-panel.png",
    },
    {
        "kicker": "TESTING",
        "title": "Automated tests and metrics verify the core workflow.",
        "body": "Backend tests cover CV comparison and the API path from registration through report generation. Synthetic comparisons produce repeatable accuracy metrics.",
        "image": ROOT / "reports" / "accuracy_metrics_chart.png",
    },
    {
        "kicker": "DEPLOYMENT",
        "title": "The repository is structured for local demo and cloud deployment.",
        "body": "The repo includes requirements, package files, scripts, Render blueprint, dataset, diagrams, screenshots, reports, presentation, and documentation.",
        "bullets": ["One backend command", "One frontend command", "SQLite portability", "Optional YOLOv8 extension"],
    },
    {
        "kicker": "CONCLUSION",
        "title": "The project is demo-ready, defensible, and extensible.",
        "body": "Future work can add georeferenced orthomosaics, real annotated progress labels, construction-specific YOLO training, collaboration workflows, and BIM integration.",
        "bullets": ["Explainable CV pipeline", "Full-stack implementation", "Generated academic deliverables", "Portfolio-ready GitHub structure"],
    },
]


theme = r"""
export const C = {
  ink: '#102033',
  muted: '#64748b',
  teal: '#0f766e',
  sky: '#0ea5e9',
  paper: '#f8fafc',
  line: '#cbd5e1',
  dark: '#08111f',
  amber: '#d97706'
};

export function bg(slide, ctx, dark = false) {
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: dark ? C.dark : C.paper, line: ctx.line() });
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 5, fill: C.teal, line: ctx.line() });
}

export function kicker(slide, ctx, text, dark = false) {
  ctx.addShape(slide, { x: 62, y: 54, w: 34, h: 4, fill: C.teal, line: ctx.line(), name: 'kicker-marker' });
  ctx.addText(slide, { x: 108, y: 42, w: 470, h: 30, text, fontSize: 13, bold: true, color: dark ? '#99f6e4' : C.teal, name: 'kicker-label', valign: 'middle' });
}

export function title(slide, ctx, text, dark = false) {
  ctx.addText(slide, { x: 62, y: 88, w: 650, h: 150, text, fontSize: 35, bold: true, color: dark ? '#f8fafc' : C.ink, typeface: ctx.fonts.title });
}

export function body(slide, ctx, text, y = 255, dark = false) {
  ctx.addText(slide, { x: 64, y, w: 570, h: 92, text, fontSize: 18, color: dark ? '#cbd5e1' : '#475569' });
}

export function footer(slide, ctx, n, dark = false) {
  ctx.addText(slide, { x: 1090, y: 666, w: 110, h: 24, text: String(n).padStart(2, '0'), fontSize: 12, color: dark ? '#94a3b8' : '#64748b', align: 'right' });
}

export function bullets(slide, ctx, items, dark = false) {
  items.forEach((item, i) => {
    const y = 376 + i * 58;
    ctx.addShape(slide, { x: 74, y: y + 8, w: 10, h: 10, geometry: 'ellipse', fill: C.teal, line: ctx.line() });
    ctx.addText(slide, { x: 102, y, w: 520, h: 34, text: item, fontSize: 18, color: dark ? '#e2e8f0' : C.ink });
  });
}

export function imageFrame(slide, ctx, x, y, w, h) {
  ctx.addShape(slide, { x, y, w, h, fill: '#ffffff', line: ctx.line('#dbe3ef', 1) });
}

export function barChart(slide, ctx, values, labels) {
  const x0 = 744, y0 = 540, maxH = 260, gap = 34, bw = 82;
  values.forEach((v, i) => {
    const h = (v / 80) * maxH;
    const x = x0 + i * (bw + gap);
    ctx.addShape(slide, { x, y: y0 - h, w: bw, h, fill: i === 0 ? C.amber : C.teal, line: ctx.line() });
    ctx.addText(slide, { x: x - 16, y: y0 + 18, w: bw + 32, h: 40, text: labels[i], fontSize: 13, align: 'center', color: C.muted });
    ctx.addText(slide, { x: x - 4, y: y0 - h - 32, w: bw + 8, h: 24, text: `${v}%`, fontSize: 15, bold: true, align: 'center', color: C.ink });
  });
  ctx.addShape(slide, { x: 706, y: y0, w: 520, h: 1.4, fill: '#94a3b8', line: ctx.line() });
}
"""


def slide_code(slide, index):
    dark = slide.get("layout") == "cover"
    image = slide.get("image")
    bullets = slide.get("bullets")
    chart = slide.get("chart")
    labels = slide.get("labels")
    fn = f"slide{index:02d}"
    code = [
        "import { bg, kicker, title, body, footer, bullets, imageFrame, barChart, C } from './theme.mjs';",
        f"export async function {fn}(presentation, ctx) {{",
        "  const slide = presentation.slides.add();",
        f"  bg(slide, ctx, {str(dark).lower()});",
        f"  kicker(slide, ctx, {json.dumps(slide['kicker'])}, {str(dark).lower()});",
        f"  title(slide, ctx, {json.dumps(slide['title'])}, {str(dark).lower()});",
        f"  body(slide, ctx, {json.dumps(slide['body'])}, 262, {str(dark).lower()});",
    ]
    if image:
        if dark:
            code += [
                "  imageFrame(slide, ctx, 716, 106, 500, 420);",
                f"  await ctx.addImage(slide, {{ path: {json.dumps(p(image))}, x: 732, y: 122, w: 468, h: 388, fit: 'contain', alt: 'slide visual' }});",
            ]
        else:
            code += [
                "  imageFrame(slide, ctx, 700, 98, 520, 470);",
                f"  await ctx.addImage(slide, {{ path: {json.dumps(p(image))}, x: 716, y: 114, w: 488, h: 438, fit: 'contain', alt: 'slide visual' }});",
            ]
    if bullets:
        code.append(f"  bullets(slide, ctx, {json.dumps(bullets)}, {str(dark).lower()});")
    if chart:
        code.append(f"  barChart(slide, ctx, {json.dumps(chart)}, {json.dumps(labels)});")
    code += [
        f"  footer(slide, ctx, {index}, {str(dark).lower()});",
        "  return slide;",
        "}",
        "",
    ]
    return "\n".join(code)


def make_pdf_from_previews():
    pngs = sorted(PREVIEW.glob("slide-*.png"))
    images = []
    for file in pngs:
        img = Image.open(file).convert("RGB")
        images.append(img)
    if images:
        images[0].save(PPT / "Aerial_Progress_Monitoring_System_Presentation.pdf", save_all=True, append_images=images[1:])


def main():
    SLIDES.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    (SLIDES / "theme.mjs").write_text(theme, encoding="utf-8")
    for index, slide in enumerate(slides, start=1):
        (SLIDES / f"slide-{index:02d}.mjs").write_text(slide_code(slide, index), encoding="utf-8")

    out = PPT / "Aerial_Progress_Monitoring_System_Presentation.pptx"
    helper = SKILL / "scripts" / "build_artifact_deck.mjs"
    env = dict(**__import__("os").environ)
    env["PYTHON"] = "python"
    env["HOME"] = str(Path.home())
    result = subprocess.run(
        [
            str(NODE),
            str(helper),
            "--workspace",
            str(WORKSPACE),
            "--slides-dir",
            str(SLIDES),
            "--out",
            str(out),
            "--preview-dir",
            str(PREVIEW),
            "--layout-dir",
            str(LAYOUT),
            "--contact-sheet",
            str(PREVIEW / "contact-sheet.png"),
            "--slide-count",
            str(len(slides)),
        ],
        env=env,
    )
    if result.returncode != 0 and not out.exists():
        raise SystemExit(result.returncode)
    make_pdf_from_previews()
    print(f"Generated {out}")
    print(f"Generated {PPT / 'Aerial_Progress_Monitoring_System_Presentation.pdf'}")


if __name__ == "__main__":
    main()
