# The spec contract

Every artifact is built from one JSON object — the **spec**. Your planner LLM's
only job is to turn the user's goal + extracted source text into a spec that
matches this contract; the deterministic builders do the rest.

Three rules for the planner:

1. Output **only** valid JSON — no prose, no markdown fences.
2. Always include `doc_type` (`"proposal"`, `"report"`, or `"presentation"`).
3. Put any numbers you computed where the schema expects them; the builders
   don't invent data.

A `theme` block is optional everywhere. Defaults are used for anything omitted.

```json
"theme": { "primary": "#0B5FA5", "accent": "#1F76C8", "text": "#1A1A1A", "bg": "#FFFFFF", "muted": "#5A5A5A" }
```

---

## proposal → .docx

```json
{
  "doc_type": "proposal",
  "title": "string",
  "subtitle": "string (optional)",
  "theme": { "primary": "#0B5FA5" },
  "meta": [ { "label": "Prepared for", "value": "..." } ],
  "sections": [
    {
      "heading": "string",
      "body": "paragraph text; use a blank line (\\n\\n) to separate paragraphs",
      "bullets": ["optional", "list", "of", "points"],
      "table": {
        "columns": ["Col A", "Col B"],
        "rows": [["a1", "b1"], ["a2", "b2"]]
      }
    }
  ]
}
```

A section may have any combination of `body`, `bullets`, and `table`.

## report → .xlsx

```json
{
  "doc_type": "report",
  "title": "string",
  "theme": { "primary": "#0B5FA5" },
  "sheets": [
    {
      "name": "Summary",
      "kpis": [ { "label": "Total Revenue", "value": 451264.59 } ],
      "tables": [
        {
          "title": "Revenue by Region",
          "columns": ["Region", "Q1", "Q2"],
          "rows": [["APAC", 120000.50, 138000.75]],
          "total_row": true,
          "chart": true
        }
      ]
    }
  ]
}
```

- `total_row: true` adds a **live `SUM()` formula** row over every numeric column
  (the first column is treated as the label). Recalculate the workbook once so
  cached totals appear.
- `chart: true` adds a bar chart from the table's numeric columns.
- A flat `"tables": [...]` at the top level (no `sheets`) is also accepted and
  goes onto a single sheet.

## presentation → .pptx  (16:9)

```json
{
  "doc_type": "presentation",
  "title": "string",
  "theme": { "primary": "#0B5FA5" },
  "slides": [
    { "layout": "title",   "title": "...", "subtitle": "..." },
    { "layout": "section", "title": "..." },
    { "layout": "bullets", "title": "...", "bullets": ["...", "..."] },
    { "layout": "table",   "title": "...", "columns": ["A","B"], "rows": [["1","2"]] },
    { "layout": "text",    "title": "...", "body": "free text" },
    { "layout": "closing", "title": "...", "subtitle": "..." }
  ]
}
```

`layout` is one of: `title`, `section`, `bullets`, `table`, `text`, `closing`.
The theme's `primary` color drives title bars and accents; text color on the bar
is auto-chosen (black or white) for contrast.
