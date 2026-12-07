# Narrative-flow rubric v3 (Don's answers to review-v3 Q1-Q7 applied 2026-12-06; v2 kept in RUBRIC-v2.md)

**What you grade.** Does the main path build the one thing the project promises? Each step should make or use that thing, and the promise should be delivered by the last numbered step. Grade the spine, not the polish.

**These never lower a grade on their own:**
- one setup step (installs, accounts, keys, cloning a starter)
- pasting supplied code or config, as long as a later step runs it
- a failure announced in advance ("The limitation is intentional"), when a later step fixes it or reacts to it on the same thing
- sample, synthetic or canned data; a local or toy-scale system; an example everyone uses
- the reason for learning it: interview prep, a portfolio, a company's problem, a textbook idea, part of a course series
- voice: abstract nouns, "evidence" or "proof" wording, jargon, density
- technical accuracy, length, formatting, typos, wrong step numbers, a missing command (but see visible content defects in step 3)

**The template earns nothing either.** "Your X is ready. Next, you'll Y.", "In this step, get ready to:", "You should see…" and predict-the-result questions appear in almost every project. Judge what the steps make the learner do.

## How to grade

**1. Find the promise.** Read the title, the "In this project, you will…" sentence and "What You'll Build". Write down the one thing the learner will have and what it will do. The secret mission is not part of the promise.

**2. Label each main step.** Main steps run from Step 2 through the last numbered step; skip Step 1 and the secret mission.
- **Core.** The step adds a working part to the promised thing, runs it on its job, or changes it in a way the learner keeps. These also count as core:
  - writing the thing's own code or files, which a later step runs
  - the first run of the thing
  - a baseline run that a later step compares against
  - breaking the thing on purpose, when a later step fixes the break or reacts to it
  - turning on a feature that stays on in what the learner keeps
  - practicing a concept that the final build reuses (same function, same logic)
- **Setup.** Installs, sign-ins, API keys, cloning a starter, creating the lab or environment.
- **Filler.** Everything else:
  - chores: permissions, tokens, agent pools, registering agents, plugins
  - filing: folders, moving or renaming files, copying a file, pasting template text with "Replace with…" slots
  - checks: re-verifying earlier work, proving, reading logs as the result, ticking a box to show it works, polishing what is already done
  - quizzes, knowledge gates and concept worksheets
  - drills: a feature or command tried on a throwaway test
  - tangents: work the promise doesn't need
- **Threads.** Sometimes the steps split into parts whose results never feed each other: features tried one at a time, commands drilled, or unrelated tools bundled as a showcase. Then count as core only the steps in the largest connected part.

**3. Check the D triggers.** Either one makes the grade D.
- **D1. Promise not kept.** At the end of the last numbered step, the promised thing does not exist or does not do its promised job. Examples: the title's central claim happens only in the secret mission; the build stops at an earlier stage (a mock-up, a plan, a handoff note for a later project); the main path ends on the course's own machinery (a tracker that unlocks the next project, a handoff note for a later part) in place of the promised result; the title names tools the project never uses.
- **D2. Mostly not building.** Fewer than half of the main steps are core.

**Visible content defect.** Broken content the learner sees: a removal notice such as "[Invalid content removed]", an unfilled placeholder, or an empty block or empty step where content should be. Any one makes the grade C at best, and D unless the rest of the project clearly earns C.

**4. If neither trigger applies, count the weak spots.** Count each kind once, even if it spans several steps. Only whole steps count; a slip inside a step is not a weak spot.
- **Extra setup.** A second (or third) whole setup step.
- **Filler step.** A main step labeled filler.
- **Thrown-away work.** A whole step whose work doesn't end up in the final product. Examples: practice in scratch files that the final build retypes; a version built to fail that a later step replaces, not extends. A baseline that a later step compares against is not thrown away.
- **Rigged failure.** The failure comes from samples written to make it fail ("a guaranteed false positive"), not from the real thing or the learner's input.
- **Fix waits.** A step that doesn't help fix a problem sits between the problem and its fix.
- **Prescribed input on a personal promise.** The intro promises a result for the learner's own life (a purchase, their notes, their video), but every learner must use the same prescribed item.
- **Broken order.** A step tears down or contradicts something a later step needs, such as cleanup before a mission that reuses the resource.

**No weak spots: A. One: B. Two or more: C.**

Give a letter grade only. Do not compute a number score or convert one to a letter.

**5. Write the reason.** Name the promise, the core count (e.g. "4 of 5 core"), and the D trigger or weak spots that decided the grade.

## Grades in one line

- **A.** The promise is kept, and every main step except one setup step is core, with no weak spots.
- **B.** The promise is kept and the steps are mostly core, with one kind of weak spot.
- **C.** The promise is kept and at least half the steps are core, with two or more kinds of weak spot.
- **D.** The promise is not kept in the main path, or fewer than half the main steps are core.

## Calibration anchors (Claude's reading of Don's grades)

- **Clean and Analyze Excel Data with Claude: A.** One workbook goes from messy to clean, gets checked formulas, a dashboard and a manager summary, and each step uses the last step's result. The made-up company file and the "evidence" wording cost nothing.
- **Edit Videos with AI: A.** A long install step, then the learner's own clip is cut, styled, reviewed and exported. One setup step is free.
- **Build a Rail-Crossing Safety Sandbox: B.** The naive rule fails on purpose and is kept as the baseline, which is fine. One weak spot: the vision-adapter step sits between the failure and its fix.
- **Build an Ubuntu Sovereign Dock: B.** One weak spot: Step 3 builds a URL-only icon just to watch it fail, and Step 4 replaces it.
- **Build Inbox Reply Radar with Gemini: C.** Two weak spots: Step 4's keyword detector is built to fail and then dropped, and its failure is rigged with fixed samples.
- **Build a Focus Island with Vorssaint: D.** Countdown, stopwatch and Pomodoro are each tried once on a one-minute test, and the results never feed each other (D2 through threads).
- **Manage AlmaLinux with Foreman: D.** Neither AlmaLinux nor Foreman appears after the title (D1), and setup, pre-written files and checks fill most steps (D2).
- **Fraud Detection Decision Lab: D.** Markdown worksheets, each closed by a knowledge gate; nothing gets built that detects fraud (D2).
- **Linux & Terminal Mastery: D.** Command drills that the final script doesn't use; only the last step builds anything (D2).
