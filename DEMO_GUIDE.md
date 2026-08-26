# SpecKit Live Demo — Step-by-Step Guide

Expense Tracker (Java / Spring Boot) — brownfield → SpecKit walkthrough,
presented with **GitHub Copilot** (VS Code chat and/or the Copilot CLI)

---

## 0. Before anything else

Verify the build works in **your** environment, on this machine, now — not
the night before your talk:

```bash
cd expense-tracker
mvn clean install
mvn spring-boot:run
```

Confirm the log shows `Started ExpenseTrackerApplication` and the process
stays running, then `Ctrl+C` to stop it. If it doesn't start cleanly, fix it
here, in private, with time to spare.

---

## 1. Prerequisites

Run every command below and confirm real output before you move on — don't
assume any of this is already in place.

1. **Java 25** — `pom.xml` pins `<java.version>25</java.version>`; an older
   JDK fails the Maven build.
   ```bash
   java -version
   ```
   Verified against `openjdk version "25.0.1"` (Corretto build) — any Java
   25 distribution works.

2. **Maven 3.9+**:
   ```bash
   mvn -version
   ```
   Verified against Apache Maven 3.10.0.

3. **Git**:
   ```bash
   git --version
   ```

4. **A GitHub account with an active Copilot subscription** (Individual,
   Business, or Enterprise) — both surfaces below need it.

5. **Visual Studio Code** (latest stable) with two extensions installed and
   signed in:
   - `GitHub.copilot`
   - `GitHub.copilot-chat`

   To verify: open the Extensions view (`Cmd+Shift+X`), search "GitHub
   Copilot", confirm both show **Installed**. Then check the Accounts icon
   in the bottom-left corner of the VS Code window — it should list your
   GitHub account. If you're not signed in, click it → **Sign in with
   GitHub** and complete the browser flow.

6. **GitHub Copilot CLI** (the `copilot` command) — this guide's
   terminal-based alternative to VS Code chat:
   ```bash
   copilot --version
   ```
   Verified against `GitHub Copilot CLI 1.0.77`. If it's not installed
   (macOS):
   ```bash
   brew install --cask copilot-cli
   ```
   Other platforms: see
   https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli.

   Then confirm you're authenticated:
   ```bash
   copilot
   ```
   First run only: if asked to trust the folder, choose **Yes**; if asked
   to log in, follow the `/login` instructions (opens a browser). Once you
   reach the normal chat prompt, type `/exit` — you've confirmed auth and
   don't need to keep the session open yet.

7. **SpecKit CLI** (`specify`):
   ```bash
   specify --version
   ```
   Verified against `specify 0.15.2`. If it's not installed (requires
   [`uv`](https://docs.astral.sh/uv/) — install with
   `curl -LsSf https://astral.sh/uv/install.sh | sh` if you don't have it):
   ```bash
   uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
   ```
   Then run `specify check` — it should print a tool table without erroring.

---

## 2. Confirm the brownfield app works, on its own, before touching SpecKit

```bash
mvn spring-boot:run
```

In another terminal:

```bash
curl http://localhost:8080/expenses
```

You should see 7 seeded expenses (groceries, Uber, Netflix, etc.), **none of
them with a category** — that absence is the entire point of the demo.

Try the other two existing endpoints too, so you know their exact shape
before you're improvising in front of an audience:

```bash
curl http://localhost:8080/expenses/1
curl -X POST http://localhost:8080/expenses \
  -H "Content-Type: application/json" \
  -d '{"description":"Test","amount":10.00,"date":"2026-07-10"}'
```

Stop the app (Ctrl+C) once you've confirmed this.

---

## 3. Initialize git and SpecKit

```bash
git init
git add .
git commit -m "Brownfield base: expense tracker without categories"
```

Now scaffold SpecKit for **GitHub Copilot**:

```bash
specify init --here --integration copilot --script sh --force
```

Explicitly, each flag:
- `--integration copilot` generates slash commands for GitHub Copilot
  specifically (instead of another assistant).
- `--script sh` picks the bash helper scripts explicitly — you're on
  macOS/Linux. Passing this avoids an interactive "which script type?"
  prompt that could otherwise stall you mid-talk.
- `--force` skips the "this directory isn't empty" confirmation prompt.
  Safe here: it only adds SpecKit's own files under `.github/` and
  `.specify/` — it never touches `src/`.

You'll see a warning like:
```
UserWarning: Copilot legacy markdown mode is deprecated ... pass
--integration-options "--skills" to opt in to Copilot skills mode now.
```
Expected — ignore it. This guide deliberately uses the current default
("legacy markdown") mode because it generates **both** of the things this
guide needs in one step:
- `.github/prompts/*.prompt.md` — makes VS Code chat recognize
  `/speckit.constitution`, `/speckit.specify`, etc. as slash commands.
- `.github/agents/*.agent.md` — the actual instructions for each command;
  also directly usable from the GitHub Copilot CLI (see Track B in step 4).

Confirm what was created:

```bash
ls .github/prompts .github/agents .specify/memory
```

You should see one `speckit.<name>.prompt.md` and one `speckit.<name>.agent.md`
per command (`constitution`, `specify`, `plan`, `tasks`, `implement`,
`converge`, plus a few optional ones), and `.specify/memory/constitution.md`
— currently just a fill-in-the-blanks template; `/speckit.constitution`
(step 4) replaces its contents.

Commit this too, separately, so your git history has a clean "before
SpecKit" and "after SpecKit init" boundary, and tag it so you can jump back
here between rehearsals:

```bash
git add .
git commit -m "Initialize SpecKit for GitHub Copilot"
git tag clean-start
```

---

## 4. Rehearsal pass — run the whole sequence once, privately, before the talk

Start the app again (`mvn spring-boot:run`). Then pick **one** of the two
tracks below for the whole rehearsal — don't switch surfaces mid-run, it
costs you context-switch time on stage. Rehearse the other once too, cold,
so you have a real fallback and not just a theoretical one.

**Track A — VS Code Chat** (recommended if you're presenting with a
projector: the audience watches files change in the editor next to the
chat).

1. Open the project in VS Code: `code .` from the project root (or File >
   Open Folder).
2. Open the Chat view — Command Palette (`Cmd+Shift+P`) → type `Chat: Open
   Chat` → Enter. (Or press `Ctrl+Cmd+I`, or click the chat icon in the
   title bar.)
3. Click into the chat input box and, for every step below, type the
   command exactly as shown (the `/speckit....` part and the text after it
   go in the same message) and press Enter.
4. Watch the response stream in: tool calls and file edits appear inline,
   and changed files open with inline diffs. You may see **Allow**
   confirmation buttons for some file edits or terminal commands — click
   **Allow** (or its "always allow" variant) to keep things moving.
5. Wait for it to finish before starting the next step.

**Track B — GitHub Copilot CLI** (recommended if you're presenting from the
terminal).

1. In a terminal, `cd` into the project root.
2. Run:
   ```bash
   copilot --allow-all-tools
   ```
   `--allow-all-tools` skips the individual per-tool confirmation prompts —
   reasonable here because you've rehearsed and trust every command this
   guide gives you. Don't add this flag to a session in a repo you haven't
   reviewed.
3. First time only: if asked "Do you trust the files in this folder?",
   choose **Yes**.
4. For every step below: type `/agent speckit.<name>` (for example
   `/agent speckit.constitution`) and press Enter to switch to that
   command's agent, then, in your **next message**, type the exact
   descriptive text this guide gives for that step and press Enter. That
   text is what the agent acts on.
5. Wait for it to finish before starting the next step.

Whichever track you pick, time yourself. If any step takes meaningfully
longer than the estimate, that's information you need before you're on
stage, not during.

### Step 1 — Constitution (~1–1.5 min)

**VS Code Chat** — type:
```
/speckit.constitution Java 25, Spring Boot 4.1, Maven, Spring Data JPA with H2 in-memory database, RESTful conventions, no authentication for this demo, all endpoints return JSON.
```

**Copilot CLI** — type `/agent speckit.constitution`, then on the next line:
```
Java 25, Spring Boot 4.1, Maven, Spring Data JPA with H2 in-memory database, RESTful conventions, no authentication for this demo, all endpoints return JSON.
```

### Step 2 — Specify (~1–1.5 min)

**VS Code Chat** — type:
```
/speckit.specify Add expense categories. Each expense can be tagged with a category (Food, Transport, Housing, Entertainment, Other). Add a summary endpoint returning the total spent per category, and the percentage each category represents of total spending.
```

**Copilot CLI** — type `/agent speckit.specify`, then on the next line:
```
Add expense categories. Each expense can be tagged with a category (Food, Transport, Housing, Entertainment, Other). Add a summary endpoint returning the total spent per category, and the percentage each category represents of total spending.
```

Check the generated `spec.md` (under `specs/<NNN>-<short-name>/`) — confirm
it captured all three things: the category field, the totals, and the
percentages. If it missed one, that's useful to know now.

### Step 3 — Plan (~1 min)

**VS Code Chat** — type:
```
/speckit.plan Add a category enum field to the existing Expense entity. Extend ExpenseRepository with a query to aggregate totals by category. Add GET /expenses/summary returning totals and percentages, consistent with existing controller conventions.
```

**Copilot CLI** — type `/agent speckit.plan`, then on the next line:
```
Add a category enum field to the existing Expense entity. Extend ExpenseRepository with a query to aggregate totals by category. Add GET /expenses/summary returning totals and percentages, consistent with existing controller conventions.
```

### Step 4 — Tasks (~45 sec)

**VS Code Chat** — type:
```
/speckit.tasks
```

**Copilot CLI** — type `/agent speckit.tasks`, then send an empty message
(just press Enter) — no extra text is needed; `/speckit.tasks` reads the
plan you already produced.

Expect roughly three tasks: entity/schema change, repository aggregation
query, and the summary endpoint itself (totals **and** percentages). Note
the exact task IDs generated — you'll reference one of them by name in the
next step, and IDs aren't guaranteed to match this guide exactly every run.

### Step 5 — Implement, scoped on purpose (~1.5–2 min)

**VS Code Chat** — type:
```
/speckit.implement Execute [first two task IDs] only.
```

**Copilot CLI** — type `/agent speckit.implement`, then on the next line:
```
Execute [first two task IDs] only.
```

Replace `[first two task IDs]` with whatever `/speckit.tasks` actually named
them (e.g. `T001 and T002`). This is the step that deliberately leaves the
percentages/summary endpoint incomplete — don't run the full task list here.

Confirm the entity now has a category field and the repository has the
aggregation query, but the summary endpoint is missing or incomplete.

### Step 6 — Restart Spring Boot

```bash
# Ctrl+C, then:
mvn spring-boot:run
```

Narrate through this out loud on stage — 15-30 seconds of silence reads as
a problem even when nothing is wrong.

### Step 7 — Converge (~1 min)

**VS Code Chat** — type:
```
/speckit.converge
```

**Copilot CLI** — type `/agent speckit.converge`, then send an empty
message (just press Enter).

`/speckit.converge` is **append-only**: it assesses the codebase against
`spec.md`/`plan.md`/`tasks.md` and appends whatever's still missing as new
tasks under a new "Phase N: Convergence" section in `tasks.md`. It does
**not** write any application code itself, and it will explicitly tell you
to run `/speckit.implement` next. Read its summary out loud on stage — it
will call out that the summary endpoint (and its percentages) is still
missing, which is exactly the point.

### Step 8 — Implement again, to close the gap (~1–1.5 min)

**VS Code Chat** — type:
```
/speckit.implement
```

**Copilot CLI** — type `/agent speckit.implement`, then send an empty
message (just press Enter).

No arguments this time — `/speckit.implement` processes every remaining
unchecked task in `tasks.md`, which now includes the convergence phase
`/speckit.converge` just appended. This is the call that actually writes
the summary endpoint.

### Step 9 — Restart again, verify the payoff

```bash
# Ctrl+C, then:
mvn spring-boot:run
```

```bash
curl http://localhost:8080/expenses/summary
```

This should now return per-category totals and percentages that did not
exist ten minutes ago. This is your closing frame — the moment the talk's
thesis becomes visible instead of asserted.

---

## 5. Reset between rehearsals

The H2 database is in-memory and rebuilds from `data.sql` on every restart,
so you always start from the same clean state there. To fully reset the
SpecKit artifacts and git history between rehearsal runs, use the
`clean-start` tag you created in step 3:

```bash
git reset --hard clean-start
```

If you didn't tag it, find the commit hash first (`git log --oneline`) and
reset to that instead:

```bash
git reset --hard <commit-hash-of-"Initialize SpecKit for GitHub Copilot">
```

---

## 6. Fallback plan

Screen-record one full clean run of steps 4 through 9, using whichever
track (VS Code Chat or Copilot CLI) you plan to present with, before the
talk. If any live step stalls for more than ~20 seconds, cut to the
recording and narrate over it as if it's still live — don't announce the
switch.

---

## 7. Timing summary

| Step | Target time |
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
| **Total** | **~10.5 min, zero buffer** |

This is longer than earlier drafts of this guide because `/speckit.converge`
is append-only — it stages the remaining work as new tasks but does not
build it. Closing the loop needs a second, unscoped `/speckit.implement`
call (step 8). Budget for both, or cut time from Pitfalls or
Greenfield/Brownfield elsewhere in the talk — not from this section.
