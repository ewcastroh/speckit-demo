# Expense Tracker — SpecKit Brownfield Demo

A minimal Java/Spring Boot REST API intentionally left incomplete — built as a **brownfield scaffold** for demonstrating [SpecKit](https://github.com/github/spec-kit) in live talks and workshops, presented with **GitHub Copilot** (VS Code chat and/or the Copilot CLI).

The app tracks expenses but has **no categories**. That absence is the whole point: the demo adds categories end-to-end using the SpecKit workflow (constitution → specify → plan → tasks → implement → converge → implement) in about ten minutes.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Java 25 |
| Framework | Spring Boot 4.1 |
| Persistence | Spring Data JPA + H2 (in-memory) |
| Build | Maven 3.9+ |
| AI pair programmer | GitHub Copilot (VS Code + Copilot CLI) |

---

## Prerequisites

- Java 25+ — `java -version` (verified against 25.0.1)
- Maven 3.9+ — `mvn -version` (verified against 3.10.0)
- Git
- A GitHub account with an active Copilot subscription
- **Visual Studio Code** (latest stable) with the `GitHub.copilot` and
  `GitHub.copilot-chat` extensions installed and signed in — check via the
  Extensions view (`Cmd+Shift+X`) and the Accounts icon (bottom-left)
- **GitHub Copilot CLI** — `copilot --version` (verified against 1.0.77).
  Install (macOS): `brew install --cask copilot-cli` (other platforms:
  [installation guide](https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli)).
  First run: `copilot`, then follow the `/login` prompt if asked.
- [SpecKit CLI](https://github.com/github/spec-kit) — `specify --version`
  (verified against 0.15.2):
  ```bash
  uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
  ```

---

## Running the App

```bash
mvn spring-boot:run
```

The app starts on **port 8080** with 7 seeded expenses loaded from `data.sql`. H2 is in-memory — the database is recreated clean on every restart.

### Endpoints

```bash
# List all expenses
curl http://localhost:8080/expenses

# Get a single expense
curl http://localhost:8080/expenses/1

# Create an expense
curl -X POST http://localhost:8080/expenses \
  -H "Content-Type: application/json" \
  -d '{"description":"Coffee","amount":4.50,"date":"2026-07-28"}'
```

> **Note:** There is intentionally no `category` field and no `/expenses/summary` endpoint. Adding both is the goal of the SpecKit demo.

---

## SpecKit Demo Walkthrough

> Run the full sequence **privately at least once** before presenting. Time yourself — there is no slack in the ~10.5-minute budget.
>
> Every SpecKit step below can be run two ways — **VS Code Chat** (type `/speckit....` directly in the Chat view) or **GitHub Copilot CLI** (`/agent speckit.<name>` in an interactive `copilot` session). Pick one track for your live demo; both are shown so you can rehearse either.

### Setup: Initialize Git and SpecKit

```bash
git init
git add .
git commit -m "Brownfield base: expense tracker without categories"

specify init --here --integration copilot --script sh --force

git add .
git commit -m "Initialize SpecKit for GitHub Copilot"
git tag clean-start
```

`--integration copilot` scaffolds `.github/prompts/*.prompt.md` (VS Code
slash commands) and `.github/agents/*.agent.md` (the command instructions,
also usable directly from the Copilot CLI). `--script sh` picks the bash
helper scripts explicitly, and `--force` skips the "directory not empty"
prompt — safe here since it only adds files under `.github/` and
`.specify/`. You may see a "Copilot legacy markdown mode is deprecated"
warning; that's expected and safe to ignore — this mode is what gives you
both VS Code and CLI support in one step.

---

### Step 1 — Constitution (~1.5 min)

**VS Code Chat** — type:
```
/speckit.constitution Java 25, Spring Boot 4.1, Maven, Spring Data JPA with H2 in-memory database, RESTful conventions, no authentication for this demo, all endpoints return JSON.
```

**Copilot CLI** — type `/agent speckit.constitution`, then on the next line:
```
Java 25, Spring Boot 4.1, Maven, Spring Data JPA with H2 in-memory database, RESTful conventions, no authentication for this demo, all endpoints return JSON.
```

---

### Step 2 — Specify (~1.5 min)

**VS Code Chat** — type:
```
/speckit.specify Add expense categories. Each expense can be tagged with a category (Food, Transport, Housing, Entertainment, Other). Add a summary endpoint returning the total spent per category, and the percentage each category represents of total spending.
```

**Copilot CLI** — type `/agent speckit.specify`, then on the next line:
```
Add expense categories. Each expense can be tagged with a category (Food, Transport, Housing, Entertainment, Other). Add a summary endpoint returning the total spent per category, and the percentage each category represents of total spending.
```

Verify the generated `spec.md` captured all three things: the category field, the totals, and the percentages.

---

### Step 3 — Plan (~1 min)

**VS Code Chat** — type:
```
/speckit.plan Add a category enum field to the existing Expense entity. Extend ExpenseRepository with a query to aggregate totals by category. Add GET /expenses/summary returning totals and percentages, consistent with existing controller conventions.
```

**Copilot CLI** — type `/agent speckit.plan`, then on the next line:
```
Add a category enum field to the existing Expense entity. Extend ExpenseRepository with a query to aggregate totals by category. Add GET /expenses/summary returning totals and percentages, consistent with existing controller conventions.
```

---

### Step 4 — Tasks (~45 sec)

**VS Code Chat** — type:
```
/speckit.tasks
```

**Copilot CLI** — type `/agent speckit.tasks`, then send an empty message (just press Enter).

Expect roughly three tasks: entity/schema change, repository aggregation query, and the summary endpoint. Note the exact task IDs — you'll reference them by name in the next step.

---

### Step 5 — Implement (scoped on purpose) (~2 min)

**VS Code Chat** — type:
```
/speckit.implement Execute [first two task IDs] only.
```

**Copilot CLI** — type `/agent speckit.implement`, then on the next line:
```
Execute [first two task IDs] only.
```

Replace `[first two task IDs]` with the actual IDs from the previous step (e.g. `T001 and T002`). This **deliberately** leaves the summary endpoint incomplete — don't run the full task list here. That's the setup for the converge step.

Confirm the entity has a `category` field and the repository has the aggregation query, but `/expenses/summary` is missing or incomplete.

---

### Step 6 — Restart Spring Boot

```bash
# Ctrl+C, then:
mvn spring-boot:run
```

Narrate out loud during the restart — 15–30 seconds of silence reads as a problem even when nothing is wrong.

---

### Step 7 — Converge (~1 min)

**VS Code Chat** — type:
```
/speckit.converge
```

**Copilot CLI** — type `/agent speckit.converge`, then send an empty message (just press Enter).

`/speckit.converge` is **append-only**: it assesses the codebase against `spec.md`/`plan.md`/`tasks.md` and appends whatever's still missing as new tasks in `tasks.md` — it does **not** write any application code itself. It will explicitly recommend running `/speckit.implement` next, which is exactly the point: it should call out that the summary endpoint and its percentages are still missing.

---

### Step 8 — Implement again, to close the gap (~1.25 min)

**VS Code Chat** — type:
```
/speckit.implement
```

**Copilot CLI** — type `/agent speckit.implement`, then send an empty message (just press Enter).

No arguments this time — `/speckit.implement` processes every remaining unchecked task, including the convergence phase `/speckit.converge` just appended. This is the call that actually writes the summary endpoint.

---

### Step 9 — Restart and Verify the Payoff

```bash
# Ctrl+C, then:
mvn spring-boot:run
```

```bash
curl http://localhost:8080/expenses/summary
```

This should return per-category totals and percentages that did not exist ten minutes ago. This is the closing frame — the moment the demo's thesis becomes visible instead of asserted.

---

## Timing Summary

| Step | Target |
|---|---|
| Constitution | 1.5 min |
| Specify | 1.5 min |
| Plan | 1 min |
| Tasks | 0.75 min |
| Implement (scoped) | 2 min |
| Restart | 0.5 min |
| Converge (assess + append tasks) | 1 min |
| Implement (close the gap) | 1.25 min |
| Restart + verify | 0.5 min |
| **Total** | **~10.5 min** |

---

## Resetting Between Runs

H2 is in-memory — the database resets automatically on every restart. To fully reset SpecKit artifacts and git history:

```bash
git reset --hard clean-start
```

---

## Fallback Plan

Screen-record one full clean run of steps 4–9, using whichever track (VS Code Chat or Copilot CLI) you plan to present with, before the talk. If any live step stalls for more than ~20 seconds, cut to the recording and narrate over it as if it's still live — don't announce the switch.
