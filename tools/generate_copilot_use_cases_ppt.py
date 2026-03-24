from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUTPUT = Path(__file__).resolve().parents[1] / "GitHub-Copilot-Use-Cases.pptx"


def add_title(slide, text, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Aptos Display"
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = RGBColor(17, 24, 39)
    paragraph.alignment = PP_ALIGN.LEFT
    return box


def add_footer(slide, text):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12.0), Inches(0.3))
    frame = box.text_frame
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Aptos"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(75, 85, 99)


def add_card(slide, left, top, width, height, title, items, fill):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = fill

    title_box = slide.shapes.add_textbox(left + Inches(0.16), top + Inches(0.10), width - Inches(0.32), Inches(0.35))
    title_frame = title_box.text_frame
    title_p = title_frame.paragraphs[0]
    title_run = title_p.add_run()
    title_run.text = title
    title_run.font.name = "Aptos"
    title_run.font.size = Pt(17)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(255, 255, 255)

    content_box = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.55), width - Inches(0.36), height - Inches(0.65))
    content_frame = content_box.text_frame
    content_frame.word_wrap = True
    content_frame.vertical_anchor = MSO_ANCHOR.TOP

    for index, item in enumerate(items):
        paragraph = content_frame.paragraphs[0] if index == 0 else content_frame.add_paragraph()
        paragraph.text = item
        paragraph.level = 0
        paragraph.bullet = True
        paragraph.space_after = Pt(6)
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(12)
        paragraph.font.color.rgb = RGBColor(255, 255, 255)


def build_presentation():
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)

    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)

    banner = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.32))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(9, 105, 218)
    banner.line.color.rgb = RGBColor(9, 105, 218)

    accent = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(9.9), Inches(0.55), Inches(2.75), Inches(0.55))
    accent.fill.solid()
    accent.fill.fore_color.rgb = RGBColor(230, 244, 255)
    accent.line.color.rgb = RGBColor(230, 244, 255)
    accent.text_frame.text = "Across the full dev lifecycle"
    accent.text_frame.paragraphs[0].font.name = "Aptos"
    accent.text_frame.paragraphs[0].font.size = Pt(13)
    accent.text_frame.paragraphs[0].font.bold = True
    accent.text_frame.paragraphs[0].font.color.rgb = RGBColor(9, 105, 218)
    accent.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    add_title(slide, "GitHub Copilot Use Cases", Inches(0.6), Inches(0.58), Inches(8.6), Inches(0.6))

    subtitle = slide.shapes.add_textbox(Inches(0.6), Inches(1.2), Inches(8.5), Inches(0.55))
    subtitle_frame = subtitle.text_frame
    subtitle_frame.word_wrap = True
    subtitle_p = subtitle_frame.paragraphs[0]
    subtitle_run = subtitle_p.add_run()
    subtitle_run.text = "From assisted coding to repo-wide implementation, review, debugging, and planning."
    subtitle_run.font.name = "Aptos"
    subtitle_run.font.size = Pt(15)
    subtitle_run.font.color.rgb = RGBColor(71, 85, 105)

    cards = [
        (
            Inches(0.65),
            Inches(2.0),
            "Build Faster",
            [
                "Generate boilerplate, models, DTOs, tests",
                "Autocomplete functions and multi-line logic",
                "Create scripts, config, and API usage examples",
            ],
            RGBColor(9, 105, 218),
        ),
        (
            Inches(4.45),
            Inches(2.0),
            "Improve Quality",
            [
                "Explain unfamiliar code and suggest refactors",
                "Find root causes for errors and failing tests",
                "Highlight risky or insecure implementation patterns",
            ],
            RGBColor(2, 132, 199),
        ),
        (
            Inches(8.25),
            Inches(2.0),
            "Work At Scale",
            [
                "Review pull requests and summarize diffs",
                "Explore large codebases and answer design questions",
                "Implement multi-file changes in agent mode",
            ],
            RGBColor(14, 116, 144),
        ),
    ]

    for left, top, title, items, color in cards:
        add_card(slide, left, top, Inches(3.45), Inches(3.25), title, items, color)

    add_footer(slide, "Examples: code generation, debugging, documentation, security review, refactoring, architecture guidance")
    presentation.save(OUTPUT)


if __name__ == "__main__":
    build_presentation()
    print(OUTPUT)