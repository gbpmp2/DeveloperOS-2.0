# Evaluate Microsoft FreeHand

FreeHand is an optional agent harness for controlled DeveloperOS experiments. It gives the model a shell, control over session context and a meter for time, cost and context. The published results motivate a local comparison with the current harness. Use the existing evaluation workflow to decide whether it fits a specific model and task class.

## Prepare a trial

1. Start from [v0.1.5](https://github.com/microsoft/FreeHand/tree/50ffa8842478ff61982d1b2b543fe8486412566c) and record the tested version and source revision. Follow the upstream installation instructions inside a disposable Linux VM or restricted Linux container. On Windows use a dedicated Linux VM or container. A regular WSL terminal with mounted host drives is an unsuitable boundary.
2. FreeHand runs shell commands with the process's permissions. Give the runner a disposable copy of a synthetic fixture, no host mounts or GitHub write credentials, and only the network access needed for an approved model endpoint. Inject a short-lived restricted model credential through the runner. Enforce wall time and spend outside the harness.
3. Follow [Evaluate an agent change](../.agents/skills/evaluate-agent-change/SKILL.md). Hold model version, starting revision, task, allowed inputs, limits and grading constant across both harnesses. Try a small implementation, a documentation change and a recovery from a checkpoint. Reset fixtures between runs.

## Decide from evidence

Run product checks and inspect the resulting diff independently. Compare accepted outcomes, cost per accepted outcome, input and output tokens, and elapsed time. Record every attempt, including failures. Compare durable checkpoints and restart behavior. Adopt only for the tested model and task class if it meets the predeclared quality and cost thresholds. Continue to use the product's required CI, review and GitHub checkpoint workflow.

[Microsoft FreeHand on GitHub](https://github.com/microsoft/FreeHand) · [Research and benchmark results](https://microsoft.github.io/FreeHand/)

## Run a trial from a generated project

Provision the isolated Linux runner above and configure a provider-side budget before launching. Install the chosen FreeHand revision and authenticate inside that runner. Store the approved task as plain text outside the clean disposable checkout. Run this from the generated project or use an absolute path to the script.

    bash factory/run-freehand.sh /tmp/trial-checkout /tmp/approved-task.txt 600

The launcher passes the task and repository guidance to FreeHand, applies a timeout and reports where it saved the session output, exit code, elapsed time, start and end revisions, and a patch of every change, including new files that `.gitignore` does not exclude. Inspect the Git status and the checkout for ignored or new files. Record actual model usage from the provider ledger. Keep raw logs private. The VM or container must enforce the overall deadline and terminate any detached processes.
