# Offline retry exercise

Learning target: distinguish total attempts from retries and compute capped exponential waits.

With three retries after the initial attempt, base wait 2 seconds, and cap 5 seconds, the waits are 2, 4, 5. There are four total attempts and eleven seconds of waiting, excluding operation duration and jitter. Compute those values with code before teaching them.

```sh
python tools/harness.py quiz-grade evals/fixtures/retry-quiz.json
```

This fixture contains synthetic learner answers, including a deliberate wrong answer. Diagnose that misconception and propose a transfer question with a changed cap. The fixture score is evidence about the scorer, not about the user. A concept record can document the worked example as `example` until externally sourced or independently verified.
