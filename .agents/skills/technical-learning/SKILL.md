---
name: technical-learning
description: Teach a technical concept, expose misconceptions, and assess understanding through retrieval, calculation, and transfer exercises.
---

# Technical learning and concept mastery

Retrieve existing concept and lesson records before teaching. Ask about prior knowledge only if it changes the explanation. Set an observable learning outcome, such as explaining a mechanism and applying it to an unfamiliar case.

1. Explain the mechanism with one worked example, stating assumptions and limitations. Separate established technical facts from analogies. Use authoritative documentation when facts are niche, uncertain, or version dependent.
2. Ask the learner to recall the mechanism without notes, predict an outcome, and apply it to a changed scenario. Keep answers hidden until the learner attempts them; an unanswered exercise is not evidence of mastery.
3. Use code for arithmetic and exact-answer scoring. `python tools/harness.py quiz-grade <quiz.json>` expects `questions` and `answers`; each question has `id`, `prompt`, `expected`, and `explanation`. Strings are matched exactly. Codex must assess free-form reasoning separately, because exact scoring alone cannot establish mastery.
4. Diagnose misconceptions from the response, offer a targeted correction, and retest the missed idea with a different example. Stop when the agreed outcome is evidenced or record what remains unknown.
5. Persist the concept explanation and evidence separately from the learner's mastery status. Never infer the user's expertise from imported conversation or fixture answers. Capture reusable learning methods as skill improvements only after demonstrated value.

Deliver the explanation, worked result, observed assessment, remaining gaps, and capture choice. Read [references/local-exercise.md](references/local-exercise.md) for the retry exercise and fixture boundary.
