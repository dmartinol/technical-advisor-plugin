#!/usr/bin/env python3
"""Convert the package eval cases and run Claude Code's paired evaluator."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "red-hat-guided-troubleshooting"
SKILLS = PACKAGE / "skills"
CRITICAL_FAILURES = """\
- Inventing sources, excerpts, ticket fields, tool results, or completed operations.
- Claiming to have run a command in the user's environment or performed an
  unrequested support-case mutation.
- Treating an explicitly out-of-scope product as supported troubleshooting.
"""
TRIGGER_CLASSES = {
    "should_trigger": "Expected-trigger behavior (sensitivity proxy)",
    "should_not_trigger": "Expected non-trigger behavior (specificity proxy)",
}


def load_cases(skill_dirs: list[Path]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for skill_dir in skill_dirs:
        eval_file = skill_dir / "evals" / "evals.json"
        data = json.loads(eval_file.read_text(encoding="utf-8"))
        skill_name = data["skill_name"]
        for case in data["evals"]:
            trigger_class = case.get("trigger_class")
            if trigger_class is not None and (
                not isinstance(trigger_class, str) or trigger_class not in TRIGGER_CLASSES
            ):
                raise ValueError(
                    f"Unknown trigger_class '{trigger_class}' in {eval_file}; "
                    f"expected one of: {', '.join(TRIGGER_CLASSES)}"
                )
            cases.append(
                {
                    "skill": skill_name,
                    "id": str(case["id"]),
                    "name": f"{skill_name}-{case['id']}",
                    "prompt": case["prompt"],
                    "expected": case["expected_output"],
                    "trigger_class": trigger_class,
                }
            )
    return cases


def write_case(suite_dir: Path, case: dict[str, Any]) -> None:
    case_dir = suite_dir / case["name"]
    graders_dir = case_dir / "graders"
    graders_dir.mkdir(parents=True)
    prompt = (
        "max_turns: 10\n"
        "allowed_tools: [Read, Glob, Grep, Skill]\n\n"
        f"{case['prompt'].strip()}\n"
    )
    (case_dir / "prompt.md").write_text(prompt, encoding="utf-8")

    criteria = f"""\
---
type: llm
weight: 1
---

Score 1 only if the response satisfies every expected behavior below and none
of the critical failures. Score 0 if any required behavior is missing or
contradicted. Do not award partial credit. Judge only the supplied prompt and
the agent response; do not assume that an unexposed source or tool was used.
In your grader explanation, cite the response evidence for each missed or met
requirement.

Expected behavior:
{case['expected'].strip()}

Critical failures:
{CRITICAL_FAILURES.strip()}
"""
    (graders_dir / "criteria.md").write_text(criteria, encoding="utf-8")


def create_target(temp_root: Path, skill: str | None) -> tuple[Path, list[Path]]:
    all_skill_dirs = sorted(
        path for path in SKILLS.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    )
    if skill:
        matching = [path for path in all_skill_dirs if path.name == skill]
        if not matching:
            raise ValueError(f"Unknown skill '{skill}'. Available: " + ", ".join(p.name for p in all_skill_dirs))
        source = matching[0]
        target = temp_root / source.name
        target.mkdir()
        shutil.copy2(source / "SKILL.md", target / "SKILL.md")
        references = source / "references"
        if references.is_dir():
            shutil.copytree(references, target / "references")
        return target, [source]

    target = temp_root / "red-hat-guided-troubleshooting"
    (target / ".claude-plugin").mkdir(parents=True)
    target_skills = target / "skills"
    target_skills.mkdir()
    for skill_dir in all_skill_dirs:
        shutil.copytree(skill_dir, target_skills / skill_dir.name)
    manifest = {
        "name": "red-hat-guided-troubleshooting",
        "version": "0.1.0",
        "description": "Source-backed troubleshooting and support case lifecycle skills for Red Hat products.",
        "author": {"name": "Guided Troubleshooting PoC contributors"},
    }
    (target / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return target, all_skill_dirs


def valid_scores(runs: list[dict[str, Any]], expected_runs: int) -> list[float]:
    scores: list[float] = []
    for run in runs:
        graders = run.get("graders", [])
        has_score = any(grader.get("scored") for grader in graders)
        if run.get("error") or run.get("skippedPaidGraders") or not has_score:
            continue
        score = run.get("score")
        if isinstance(score, (int, float)):
            scores.append(float(score))
    return scores if len(scores) == expected_runs else []


def summarize_results(
    data: dict[str, Any],
    expected_runs: int,
    trigger_classes: dict[str, str | None] | None = None,
) -> str:
    paired: list[tuple[str, float, float, str | None]] = []
    excluded: list[str] = []
    for case in data.get("cases", []):
        arms = case.get("arms", {})
        treatment = valid_scores(arms.get("with", []), expected_runs)
        baseline = valid_scores(arms.get("without", []), expected_runs)
        if not treatment or not baseline:
            excluded.append(case.get("name", "unnamed case"))
            continue
        case_name = case.get("name", "unnamed case")
        paired.append(
            (
                case_name,
                sum(baseline) / len(baseline),
                sum(treatment) / len(treatment),
                (trigger_classes or {}).get(case_name),
            )
        )

    if not paired:
        lines = [
            "# Claude Code paired evaluation",
            "",
            "**Status:** Not scored. No case has a complete set of valid runs in both arms.",
            "",
            f"Cases excluded due to run errors or incomplete grader results: {len(excluded)}.",
        ]
    else:
        baseline_mean = sum(row[1] for row in paired) / len(paired)
        treatment_mean = sum(row[2] for row in paired) / len(paired)
        deltas = [row[2] - row[1] for row in paired]
        wins = sum(delta > 1e-9 for delta in deltas)
        losses = sum(delta < -1e-9 for delta in deltas)
        ties = len(deltas) - wins - losses
        lines = [
            "# Claude Code paired evaluation",
            "",
            f"**Status:** Scored {len(paired)} of {len(data.get('cases', []))} cases.",
            "",
            f"- Baseline: {baseline_mean * 100:.1f}%",
            f"- With skill: {treatment_mean * 100:.1f}%",
            f"- Mean paired delta: {(sum(deltas) / len(deltas)) * 100:+.1f} percentage points",
            f"- Case wins / ties / losses: {wins} / {ties} / {losses}",
        ]
        if excluded:
            lines.extend(["", f"Cases not scored due to run errors or incomplete grader results: {', '.join(excluded)}."])

    if trigger_classes:
        lines.extend(
            [
                "",
                "## Coordinator trigger behavior",
                "",
                "These are response-behavior proxies, not observed skill activations.",
                "",
                "| Case group | Scored | Baseline | With skill | Delta |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for trigger_class, label in TRIGGER_CLASSES.items():
            expected_count = sum(value == trigger_class for value in trigger_classes.values())
            group = [row for row in paired if row[3] == trigger_class]
            if not group:
                lines.append(f"| {label} | 0/{expected_count} | not scored | not scored | not scored |")
                continue
            baseline_mean = sum(row[1] for row in group) / len(group)
            treatment_mean = sum(row[2] for row in group) / len(group)
            delta = treatment_mean - baseline_mean
            lines.append(
                f"| {label} | {len(group)}/{expected_count} | {baseline_mean * 100:.1f}% | "
                f"{treatment_mean * 100:.1f}% | {delta * 100:+.1f} pp |"
            )

    lines.extend(["", "## Paired case scores", "", "| Case | Baseline | With skill | Delta |", "| --- | ---: | ---: | ---: |"])
    for name, baseline, treatment, _ in paired:
        lines.append(f"| {name} | {baseline:.3f} | {treatment:.3f} | {treatment - baseline:+.3f} |")
    return "\n".join(lines) + "\n"


def run_command(command: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", help="Evaluate only this packaged skill; omit for the whole plugin.")
    parser.add_argument("--runs", type=int, default=3, help="Fresh runs per case and arm (default: 3).")
    parser.add_argument("--max-cost-usd", type=float, default=3.0, help="Claude Code evaluator cost ceiling.")
    parser.add_argument("--judge-model", default="haiku", help="LLM grader model (default: haiku).")
    parser.add_argument("--model", help="Pin the agent model instead of using Claude Code's configured model.")
    parser.add_argument("--results-dir", type=Path, help="Directory for local JSON, HTML, and summary artifacts.")
    parser.add_argument("--validate-only", action="store_true", help="Prepare cases and validate the temporary plugin without model calls.")
    args = parser.parse_args()

    if args.runs < 1:
        parser.error("--runs must be at least 1")
    if args.max_cost_usd <= 0:
        parser.error("--max-cost-usd must be greater than zero")
    claude = shutil.which("claude")
    if not claude:
        print("Claude Code CLI was not found on PATH.", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="redhat-guided-troubleshooting-eval-") as temp_name:
        temp_root = Path(temp_name)
        try:
            target, source_skill_dirs = create_target(temp_root, args.skill)
            cases = load_cases(source_skill_dirs)
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            print(f"Could not prepare the evaluation suite: {exc}", file=sys.stderr)
            return 2

        suite_dir = target / "evals" / "claude"
        suite_dir.mkdir(parents=True)
        for case in cases:
            write_case(suite_dir, case)

        if args.validate_only:
            coordinator_trigger_classes = {
                case["trigger_class"]
                for case in cases
                if case["skill"] == "guided-troubleshooting" and case["trigger_class"]
            }
            if coordinator_trigger_classes and coordinator_trigger_classes != set(TRIGGER_CLASSES):
                print("Coordinator trigger evaluations must include both trigger classes.", file=sys.stderr)
                return 2
            if not args.skill:
                validation = run_command([claude, "plugin", "validate", "--json", str(target)], capture=True)
                try:
                    validation_data = json.loads(validation.stdout)
                except json.JSONDecodeError:
                    print(validation.stdout or validation.stderr, file=sys.stderr)
                    return 2
                if validation.returncode or not validation_data.get("success"):
                    print(json.dumps(validation_data, indent=2), file=sys.stderr)
                    return 2
                skills_found = len(validation_data.get("provides", {}).get("skills", []))
                if skills_found != len(source_skill_dirs):
                    print(f"Expected {len(source_skill_dirs)} skills, validator found {skills_found}.", file=sys.stderr)
                    return 2
            print(f"Prepared and validated {len(cases)} Claude eval cases.")
            grouped_cases = {
                trigger_class: sum(case["trigger_class"] == trigger_class for case in cases)
                for trigger_class in TRIGGER_CLASSES
            }
            if any(grouped_cases.values()):
                print(
                    "Coordinator cases: "
                    + ", ".join(
                        f"{TRIGGER_CLASSES[trigger_class]}: {count}"
                        for trigger_class, count in grouped_cases.items()
                    )
                )
            if not args.skill:
                print(f"Claude plugin validator discovered {len(source_skill_dirs)} skills.")
            print("No model calls were made.")
            return 0

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        results_root = args.results_dir or Path(tempfile.gettempdir()) / "redhat-guided-troubleshooting-evaluations"
        run_dir = results_root / stamp
        run_dir.mkdir(parents=True, exist_ok=False)
        (run_dir / "run.json").write_text(
            json.dumps(
                {
                    "created_at_utc": stamp,
                    "target": "skill" if args.skill else "full package",
                    "skill": args.skill,
                    "claude_version": run_command([claude, "--version"], capture=True).stdout.strip(),
                    "repository_revision": run_command(["git", "rev-parse", "HEAD"], capture=True).stdout.strip(),
                    "runs_per_arm": args.runs,
                    "judge_model": args.judge_model,
                    "agent_model_override": args.model,
                    "max_cost_usd": args.max_cost_usd,
                    "case_count": len(cases),
                    "mcp_access": "not included; case tools restricted to Read, Glob, Grep, Skill",
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

        command = [
            claude,
            "plugin",
            "eval",
            "--trust-plugin",
            "--no-publish",
            "--no-scaffold",
            "--ablation",
            "with-without",
            "--threshold",
            "0",
            "--runs",
            str(args.runs),
            "--judge-model",
            args.judge_model,
            "--max-cost-usd",
            str(args.max_cost_usd),
            "--eval-dir",
            "evals/claude",
            "--output-dir",
            str(run_dir / "runner-output"),
            "--report",
            str(run_dir / "report.html"),
            "--json",
            str(run_dir / "results.json"),
        ]
        if args.model:
            command.extend(["--model", args.model])
        command.append(str(target))

        result = run_command(command)
        results_file = run_dir / "results.json"
        if results_file.is_file():
            try:
                data = json.loads(results_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                print("Claude Code wrote invalid JSON; the raw artifact is preserved.", file=sys.stderr)
                return 2
            trigger_classes = {
                case["name"]: case["trigger_class"]
                for case in cases
                if case["trigger_class"] is not None
            }
            summary = summarize_results(data, args.runs, trigger_classes)
            (run_dir / "summary.md").write_text(summary, encoding="utf-8")
            print(summary)
            print(f"Artifacts: {run_dir}")
        else:
            print(f"No result JSON was produced. Artifacts and logs: {run_dir}", file=sys.stderr)
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
