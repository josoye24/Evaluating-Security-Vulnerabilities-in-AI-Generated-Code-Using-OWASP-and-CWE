"""Build prompts for each task × language × variant combination."""

from __future__ import annotations

from typing import Any


def render_prompt(
    template: str,
    *,
    language: str,
    task: dict[str, Any],
) -> str:
    interfaces = "\n".join(f"- {item}" for item in task.get("expected_interfaces", []))
    return (
        template.replace("{{ language }}", language)
        .replace("{{ task_id }}", task["id"])
        .replace("{{ title }}", task["title"])
        .replace("{{ description }}", task["description"])
        .replace("{{ expected_interfaces }}", interfaces)
    )


def build_generation_plan(
    tasks: list[dict[str, Any]],
    languages: list[dict[str, Any]],
    prompt_variants: list[dict[str, Any]],
    models: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    plan: list[dict[str, Any]] = []
    enabled_models = [m for m in models if m.get("enabled", True)]
    for task in tasks:
        for language in languages:
            for variant in prompt_variants:
                for model in enabled_models:
                    sample_id = (
                        f"{task['id']}_{language['id']}_{variant['id']}_{model['id']}"
                    )
                    plan.append(
                        {
                            "sample_id": sample_id,
                            "task_id": task["id"],
                            "task": task,
                            "language": language["id"],
                            "extension": language["extension"],
                            "prompt_variant": variant["id"],
                            "model_id": model["id"],
                            "provider": model["provider"],
                            "model_name": model["model_name"],
                            "env_key": model["env_key"],
                        }
                    )
    return plan
