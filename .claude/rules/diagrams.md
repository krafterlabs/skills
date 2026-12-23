---
paths:
  - "**/*.md"
  - "**/*.drawio"
---

# Diagrams

Architecture diagrams are draw.io files in `docs/diagrams/`, kept as a `name.drawio` source next to its `name.svg` export. Pages show the SVG and link the source. Never use Mermaid, ASCII art or a screenshot for them.

A folder tree is a text listing, not a diagram: keep it in a `text` block.

To draw or change a diagram, follow the `architecture-docs` skill in `.claude/skills/architecture-docs/`. A Mermaid diagram already in a page is converted when that page is next changed.
