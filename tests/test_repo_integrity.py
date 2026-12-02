import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_AGENTS = ["reader", "format", "drafter", "verifier", "refiner", "overseer"]
EXPECTED_CASE_SKILLS = [
    "arbitration-clause-draft",
    "commercial-service-agreement-draft",
    "employment-agreement-draft",
    "gpa-spa-draft",
    "lease-deed-draft",
    "loan-agreement-draft",
    "nda-draft",
    "sale-deed-draft",
    "shareholders-agreement-draft",
    "will-draft",
]


def _parse_frontmatter(md_path: Path) -> dict[str, str]:
    text = md_path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    assert match is not None, f"Missing YAML frontmatter in {md_path}"
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def test_plugin_manifest_and_changelog_version_match():
    manifest_path = REPO_ROOT / ".claude-plugin" / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key in ("name", "version", "description", "license", "repository"):
        assert key in manifest and manifest[key]
    assert isinstance(manifest["repository"], str)

    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{manifest['version']}]" in changelog


def test_agents_frontmatter_and_pipeline_consistency():
    for agent_name in EXPECTED_AGENTS:
        agent_path = REPO_ROOT / "agents" / agent_name / f"{agent_name}.md"
        assert agent_path.exists()
        fm = _parse_frontmatter(agent_path)
        assert fm.get("name") == agent_name
        assert fm.get("description")
        assert fm.get("allowed-tools")

    reader_path = REPO_ROOT / "agents" / "reader" / "reader.md"
    reader_fm = _parse_frontmatter(reader_path)
    reader_tools = [t.strip() for t in reader_fm["allowed-tools"].split(",")]
    assert "Write" in reader_tools
    assert "Edit" in reader_tools
    assert "Bash" not in reader_tools

    reader_text = reader_path.read_text(encoding="utf-8")
    assert "case-facts.md" not in reader_text
    assert "chosen_governing_law" not in reader_text
    assert "deal-facts-questions.md" not in reader_text

    format_path = REPO_ROOT / "agents" / "format" / "format.md"
    format_fm = _parse_frontmatter(format_path)
    format_tools = [t.strip() for t in format_fm["allowed-tools"].split(",")]
    assert "Write" in format_tools
    assert "Edit" in format_tools
    assert "Bash" not in format_tools
    format_text = format_path.read_text(encoding="utf-8")
    assert "deal-facts-questions.md" not in format_text
    assert "{{contract_config.arbitration_institution_rules}}" in format_text

    verifier_text = (REPO_ROOT / "agents" / "verifier" / "verifier.md").read_text(
        encoding="utf-8"
    )
    assert "Section 1(b)" not in verifier_text
    assert "Section 10 Indian Contract Act" in verifier_text

    overseer_text = (REPO_ROOT / "agents" / "overseer" / "overseer.md").read_text(
        encoding="utf-8"
    )
    assert "pair_md_to_docx.sh" in overseer_text
    assert "final-draft.md" not in overseer_text


def test_skills_inventory_and_no_missing_questions_refs():
    for skill_name in EXPECTED_CASE_SKILLS + ["_drafting_common", "_contract_drafting_base"]:
        skill_path = REPO_ROOT / "skills" / skill_name / "SKILL.md"
        assert skill_path.exists()
        fm = _parse_frontmatter(skill_path)
        assert fm.get("name") == skill_name
        assert fm.get("description")
        assert fm.get("allowed-tools")

    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "deal-facts-questions.md" not in readme_text


def test_no_unnegated_false_privacy_claims():
    general_negation_re = re.compile(r"\b(no|not|never|do not|don't)\b", re.IGNORECASE)
    denial_re = re.compile(r"\b(no|not|do not|don't)\b", re.IGNORECASE)
    never_phrased_claims = (
        "never touches disk",
        "cloud llm vendors never see",
        "never leaves your machine",
    )
    other_claims = (
        "desanitize()",
        "llm-blind",
        "zero data egress",
        "strictly on the user's local machine",
        "reader agent invokes the gateway",
    )
    checked_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "PRIVACY.md",
        REPO_ROOT / "NOTICE.md",
        REPO_ROOT / "agents" / "reader" / "reader.md",
        REPO_ROOT / "agents" / "refiner" / "refiner.md",
        REPO_ROOT / "skills" / "_drafting_common" / "SKILL.md",
    ]
    for path in checked_files:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            lower = line.lower()
            if not general_negation_re.search(lower):
                for claim in other_claims:
                    if claim in lower:
                        raise AssertionError(
                            f"False privacy claim {claim!r} in {path}:{lineno}"
                        )
            if not denial_re.search(lower):
                for claim in never_phrased_claims:
                    if claim in lower:
                        raise AssertionError(
                            f"False privacy claim {claim!r} in {path}:{lineno}"
                        )
