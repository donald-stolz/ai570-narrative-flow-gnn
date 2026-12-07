// AI 570 pilot: ask Jev (TypeSafe System One) to grade narrative flow for each text in a folder.
//   node --env-file=eval/.env .ai570-autolabel/jev_pilot.ts <textsDir> <out.jsonl>
import { readdirSync, readFileSync, appendFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { choice, createJevClient, noul, score } from "../eval/src/judges/jev.ts";

const [textsDir, out] = process.argv.slice(2);
const jev = createJevClient({ model: process.env.JEV_MODEL ?? "jev-latest" });

const WHAT =
  "The text is a step-by-step learning project. Grade its narrative flow only: does it read as one story the learner lives through, where a problem they recognize leads to a build, each step's result feeds the next, and the build ends in something they would keep using? Ignore technical accuracy, length, formatting and typos. Do not credit template connecting sentences such as \"Your X is ready. Next, you'll Y\"; judge what the steps make the learner do.";
const D = "No real build, or the promise is not kept in the main steps: a feature tour or admin chores done as test exercises; the promised thing does not exist or does not do its job by the last numbered step; fewer than half the steps add a working part to the promised thing.";
const C = "The promise is kept and at least half the steps build the promised thing, but the thread lives mainly in the connecting sentences: two or more kinds of weak spot (staged demos, long ceremonial setup, paste-and-confirm runs, a specialist problem the learner does not own, broken order, weak payoff, a visible content defect). For at least one whole step the reader asks why they are doing this.";
const B = "The problem and the build are real and the thread holds, with one kind of weak spot: a detour or generic exercise step, a stretch of abstract wording, an obstacle that feels a little staged, or a narrower payoff (sample data, a sandbox, a demo).";
const A = "A problem the learner owns, one build that grows step by step with the learner's own material running from start to end, limits met while doing the real task, short setup, concrete plain voice, and a payoff useful in their life or work. No weak spots beyond local slips.";

const questions = {
  grade: score(WHAT + " Give the level.", [D, C, B, A]),
  letter: choice(WHAT + " Choose the grade.", { A, B, C, D }),
  promise_not_kept: noul("At the end of the last numbered step, the thing the title and intro promise does not exist or does not do its promised job (for example it only happens in the secret mission, or the build stops at a mock-up, plan or handoff)."),
  not_building: noul("Fewer than half of the main steps add a working part to the promised thing, run it on its job, or change it in a way the learner keeps."),
  course_machinery: noul("The main steps end on the course's own machinery (a tracker, a handoff note for a later project, unlocking the next part) in place of the promised result."),
  content_defect: noul("The text has a visible content defect: \"[Invalid content removed]\", placeholder text, or an empty block or step."),
  problem_not_owned: noul("The opening problem is abstract, belongs to a specialist the learner is not, or exists only to justify the tool."),
  feature_tour: noul("The steps exercise features one at a time, and their results do not feed each other."),
  staged_limit: noul("A failure or limit is announced in advance or rigged with fixed samples, and is not met while the learner does the real task."),
  ceremony: noul("At least one whole step is setup ceremony or a demo that the build does not need."),
  abstract_voice: noul("Abstract nouns (outcome, increment, contract, evidence, proof) stand in for the concrete thing the learner is making."),
  weak_payoff: noul("The end product is a toy, sample or sandbox the learner would not use or show afterwards."),
  broken_order: noul("A step tears down or contradicts something a later step or the secret mission needs."),
};

const done = new Set(existsSync(out) ? readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l).id) : []);
const files = readdirSync(textsDir).filter((f) => f.endsWith(".txt") && !done.has(f.slice(0, -4)));
let i = 0;
async function worker() {
  while (i < files.length) {
    const f = files[i++];
    const id = f.slice(0, -4);
    const text = readFileSync(join(textsDir, f), "utf8");
    try {
      const r = await jev.ask(text, questions);
      appendFileSync(out, JSON.stringify({ id, model: r.model, usage: r.usage, answers: r.answers }) + "\n");
      console.log("ok", id, JSON.stringify(r.answers.grade), r.usage.inputTokens);
    } catch (e) {
      console.log("ERR", id, text.length, (e as Error).name, (e as Error).message.slice(0, 200));
    }
  }
}
await Promise.all([worker(), worker(), worker()]);
