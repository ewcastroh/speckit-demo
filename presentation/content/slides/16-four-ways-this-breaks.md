---
layout: columns
eyebrow: "WHERE THIS BREAKS"
title: "Four ways this breaks in practice"
columns:
  - icon: broken-chain
    title: "Manual Edits Break the Chain"
    desc:
      - "Hand-editing generated spec files breaks downstream consistency."
      - "Regenerate through prompts, not manual patches."
  - icon: drift
    title: "Spec Drift"
    desc:
      - "Specs rot fast if not updated in the same PR as the code."
      - "Treat the spec like a test: it fails silently if you let it lapse."
  - icon: tokens
    title: "Token Cost in Brownfield"
    desc:
      - "Existing code plus new feature context adds up fast."
      - "Budget more tokens for `/speckit.plan` and `/speckit.implement`."
  - icon: quote
    title: "Outside Critique"
    desc:
      - "Scott Logic's trial run described a sea of Markdown, long agent run times, and unexpected friction."
      - "Martin Fowler's site called the full workflow overkill for small problems — a sledgehammer to crack a nut."
---
# Slide 16 — Four ways this breaks in practice (4 columns)
