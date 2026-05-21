# Visual Style and PPT Generation

Use this to keep all slides visually consistent.

## Style Spec

Create a style spec before rendering:

```text
Canvas: 16:9 widescreen
Language:
Font:
Title size:
Body size:
Color palette:
Grid/margins:
Figure style:
Table style:
Equation style:
Citation style:
Footer:
```

## Slide Image Rules

- Render every slide to an image for visual QA.
- Ensure text fits and does not overlap with figures.
- Keep margins consistent.
- Use the same color and typographic system across all slides.
- Use high-resolution images for figures and diagrams.
- Do not use decorative visual effects that hide the paper's content.

## Recommended Deck Structure

Use a professional research style:

- title slide
- section divider slides only when they help navigation
- content slides with claim title, evidence visual, and short explanation
- conclusion slide with clear takeaway and limitations

## Quality Checklist

- Every slide has one clear message.
- Every figure/table/equation has provenance.
- Slide order follows the paper logic.
- Claims are supported by paper evidence.
- Citations are visible or captured in notes.
- Visual style is consistent.
- All slide images render correctly.
- Final `.pptx` opens without missing assets.

## Deliverable Folder

Recommended output:

```text
paper-to-ppt-output/
  deck.pptx
  slide-images/
    slide-001.png
    slide-002.png
  paper-logic-map.md
  slide-content-map.md
  citation-provenance.md
  quality-check.md
```
