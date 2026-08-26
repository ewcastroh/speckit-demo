---
layout: flow
variant: full
eyebrow: "SPECKIT WORKFLOW"
title: "Full Path - The Whole Flow"
subtitle: "For production features, adding `/speckit.clarify`, `/speckit.checklist`, and `/speckit.analyze` as quality gates."
nodes:
  - id: constitution
    step: 0
    command: "/speckit.constitution"
    desc: "Set ground rules"
    category: core
  - id: specify
    step: 1
    command: "/speckit.specify"
    desc: "Describe what to build"
    category: core
  - id: clarify
    step: 2
    command: "/speckit.clarify"
    desc: "Resolve ambiguities"
    category: optional
  - id: plan
    step: 3
    command: "/speckit.plan"
    desc: "Choose tech stack"
    category: core
  - id: checklist
    step: 4
    command: "/speckit.checklist"
    desc: "Validate spec"
    category: optional
  - id: tasks
    step: 5
    command: "/speckit.tasks"
    desc: "Break the work down"
    category: core
  - id: analyze
    step: 6
    command: "/speckit.analyze"
    desc: "Check consistency"
    category: optional
  - id: implement
    step: 7
    command: "/speckit.implement"
    desc: "Build it"
    category: core
  - id: converge
    step: 8
    command: "/speckit.converge"
    desc: "Verify completeness"
    category: situational
  - id: taskstoissues
    step: 9
    command: "/speckit.taskstoissues"
    desc: "Push to GitHub issues"
    category: situational
---
# Slide 12 — Full Path - The Whole Flow (animated flowchart, 10 nodes)

Note: the connector between Step 8 (converge) and Step 9 (taskstoissues) is
drawn as a directional arrow (converge -> taskstoissues); see the `full`
layout's edge with step 15 in build.py.
