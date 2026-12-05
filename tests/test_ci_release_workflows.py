"""Unit checks for reusable setup workflow and CD_release SBOM/SemVer configuration."""

from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parent.parent


def _load_yaml(rel_path: str) -> dict:
    path = ROOT / rel_path
    assert path.exists(), f"Missing workflow or action file: {rel_path}"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _triggers(data: dict) -> dict:
    # PyYAML (YAML 1.1) parses bare `on:` as boolean True unless quoted.
    triggers = data.get("on") if "on" in data else data.get(True)
    assert isinstance(triggers, dict)
    return triggers


def test_reusable_setup_workflow_uses_workflow_call():
    action = _load_yaml(".github/actions/setup-python-env/action.yml")
    assert action["runs"]["using"] == "composite"

    reusable = _load_yaml(".github/workflows/_reusable_setup.yml")
    triggers = _triggers(reusable)
    assert "workflow_call" in triggers

    jobs = reusable["jobs"]
    assert "setup-python" in jobs
    step_uses = [step.get("uses") for step in jobs["setup-python"]["steps"] if "uses" in step]
    assert "./.github/actions/setup-python-env" in step_uses


def test_at_least_two_workflows_call_reusable_setup_and_preserve_required_check_names():
    ci_pytest = _load_yaml(".github/workflows/CI_pytest.yml")
    ci_full = _load_yaml(".github/workflows/CI_full.yml")

    callers = []
    for name, wf in [("CI_pytest.yml", ci_pytest), ("CI_full.yml", ci_full)]:
        reusable_jobs = [
            job_id
            for job_id, job in wf["jobs"].items()
            if job.get("uses") == "./.github/workflows/_reusable_setup.yml"
        ]
        if reusable_jobs:
            callers.append(name)

    assert len(callers) >= 2
    assert "pytest" in ci_pytest["jobs"]
    assert ci_pytest["jobs"]["pytest"]["needs"] == "setup"

    assert ci_full["jobs"]["e2e-selenium"]["name"] == "End-to-End Tests (Selenium)"
    assert ci_full["jobs"]["e2e-selenium"]["needs"] == "setup"
    assert ci_full["jobs"]["docker-build-check"]["name"] == "Verify Render Docker Image Build"


def test_cd_release_workflow_configures_sbom_licenses_and_semver_release():
    release = _load_yaml(".github/workflows/CD_release.yml")
    triggers = _triggers(release)
    assert "workflow_dispatch" in triggers
    assert "v*.*.*" in triggers["push"]["tags"]
    assert release["permissions"]["contents"] == "write"

    steps = release["jobs"]["release-and-sbom"]["steps"]
    uses_list = [step.get("uses", "") for step in steps]
    run_text = "\n".join(step.get("run", "") for step in steps)

    assert any(u.startswith("anchore/sbom-action") for u in uses_list)
    assert r"^v[0-9]+\.[0-9]+\.[0-9]+$" in run_text
    assert "pip-licenses" in run_text
    assert "licenses.md" in run_text
    assert any(u.startswith("actions/upload-artifact") for u in uses_list)

    release_steps = [step for step in steps if step.get("uses", "").startswith("softprops/action-gh-release")]
    assert len(release_steps) == 1
    assert "refs/tags/v" in release_steps[0]["if"]
