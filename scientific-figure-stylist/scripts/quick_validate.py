from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


DEFAULT_SKILL = Path.home() / ".codex" / "skills" / "scientific-figure-stylist"
DEFAULT_BUNDLE = Path("fatigue_layered_rich_prompt_review_v3")

REQUIRED_SCRIPTS = [
    "quick_validate.py",
    "plan_graphical_abstract_from_prompt.py",
    "make_layered_fatigue_graphical_abstract.py",
    "audit_graphical_abstract_bundle.py",
    "audit_pptx_editability.py",
    "make_graphical_abstract_review_board.py",
    "make_graphical_abstract_zoom_inspection_sheet.py",
    "make_graphical_abstract_acceptance_matrix.py",
    "make_graphical_abstract_layer_matrix.py",
    "make_graphical_abstract_narrative_storyboard.py",
    "make_graphical_abstract_design_review_gate.py",
    "make_graphical_abstract_visual_self_critique.py",
    "make_graphical_abstract_ppt_self_correction_report.py",
    "make_graphical_abstract_objective_completion_matrix.py",
    "make_graphical_abstract_preacceptance_safety_audit.py",
    "make_graphical_abstract_confirmation_handoff_audit.py",
    "make_graphical_abstract_completion_evidence_audit.py",
    "make_graphical_abstract_post_acceptance_dry_run_audit.py",
    "make_graphical_abstract_review_index.py",
    "audit_graphical_abstract_review_index.py",
    "make_graphical_abstract_review_index_browser_snapshot.py",
    "graphical_abstract_browser_state.py",
    "make_graphical_abstract_confirmation_packet.py",
    "make_graphical_abstract_design_decision_sheet.py",
    "make_graphical_abstract_design_decision_sheet_image.py",
    "make_graphical_abstract_post_acceptance_runbook.py",
    "make_graphical_abstract_style_seed_candidate.py",
    "make_graphical_abstract_contract_promotion_plan.py",
    "apply_graphical_abstract_style_contract.py",
    "make_graphical_abstract_artifact_manifest.py",
    "record_graphical_abstract_design_decision.py",
    "audit_graphical_abstract_readiness.py",
    "audit_graphical_abstract_goal_completion.py",
    "finalize_graphical_abstract_after_acceptance.py",
]

REQUIRED_DOC_TOKENS = [
    "make_graphical_abstract_review_index.py",
    "audit_graphical_abstract_review_index.py",
    "review_index.html",
    "review_index_audit.json",
    "make_graphical_abstract_review_index_browser_snapshot.py",
    "review_index_browser_snapshot.png",
    "review_index_browser_audit.json",
    "browser-rendered design-decision status",
    "browser decision-state consistency",
    "browser canonical decision-state evidence",
    "decision_state",
    "data-decision-state",
    "canonical_decision_state_visible",
    "decision_state_synchronized",
    "pending_user_design_confirmation",
    "accepted_current_visual_direction",
    "revision_gate_visible",
    "visual_revision_requested",
    "accepted-state browser audit refresh",
    "data-status-badge",
    "READY/WAIT/PENDING/BLOCKED",
    "goal-level visual_review_handoff",
    "readiness visual_review_handoff_sources",
    "design_decision.json",
    "visual_acceptance_revision_matrix.md",
    "make_graphical_abstract_layer_matrix.py",
    "semantic_layer_matrix.md",
    "semantic_layer_matrix.json",
    "make_graphical_abstract_narrative_storyboard.py",
    "narrative_storyboard.md",
    "narrative_storyboard.json",
    "make_graphical_abstract_design_review_gate.py",
    "design_review_gate.md",
    "design_review_gate.json",
    "make_graphical_abstract_visual_self_critique.py",
    "visual_self_critique.md",
    "visual_self_critique.json",
    "make_graphical_abstract_ppt_self_correction_report.py",
    "ppt_self_correction_report.md",
    "ppt_self_correction_report.json",
    "PPT self-correction report",
    "make_graphical_abstract_objective_completion_matrix.py",
    "objective_completion_matrix.md",
    "objective_completion_matrix.json",
    "Objective completion matrix",
    "make_graphical_abstract_preacceptance_safety_audit.py",
    "preacceptance_safety_audit.md",
    "preacceptance_safety_audit.json",
    "Pre-acceptance safety audit",
    "make_graphical_abstract_confirmation_handoff_audit.py",
    "confirmation_handoff_audit.md",
    "confirmation_handoff_audit.json",
    "Confirmation handoff audit",
    "make_graphical_abstract_completion_evidence_audit.py",
    "completion_evidence_audit.md",
    "completion_evidence_audit.json",
    "Completion evidence audit",
    "make_graphical_abstract_post_acceptance_dry_run_audit.py",
    "post_acceptance_dry_run_audit.md",
    "post_acceptance_dry_run_audit.json",
    "Post-acceptance dry-run audit",
    "make_graphical_abstract_design_decision_sheet_image.py",
    "design_decision_sheet.png",
    "Design decision sheet image",
    "localized Chinese decision aliases",
    "localized executable decision commands",
    "unreplaced localized revision placeholders",
    "canonical persisted decision",
    "nature-portfolio-playbook",
    "Nature-guided drawing direction",
    "broad-reader-claim-supported-by-evidence-chain",
    "ppt_layout_self_correction",
    "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
    "Metal-Fatigue Visual Grammar",
    "Metal-fatigue composition brief",
    "Metal-fatigue prompt skeleton",
    "Metal-fatigue accept/revise rubric",
    "Metal-fatigue layer role map",
    "Metal-fatigue revision target map",
    "Metal-fatigue human review order",
    "Metal-fatigue executable workflow summary",
    "Metal-fatigue scope-control rule",
    "Metal-fatigue user handoff response pattern",
    "Advanced technology linkage override",
    "high-tech directed-link aesthetic",
    "weak technology linkage",
    "Skill-authoring mode",
    "Workflow-generation mode",
    "Dominant metal anchor",
    "Horizontal evidence bands",
    "PPT/SVG layer contract",
    "Do not draw a four-box workflow",
    "Do not expand audit plumbing when the task is only skill writing",
    "Escalate to bundle generation only when the user asks for a new candidate",
    "Lead with review_index.html",
    "Summarize machine status in one sentence",
    "Ask for exactly one of the two decision replies",
    "Do not keep polishing after machine gates pass",
    "Plan with the prompt skeleton",
    "Generate the layered bundle",
    "Run the quality gate",
    "Prepare the human review handoff",
    "Record accept/revise only after explicit user wording",
    "Finalize and apply the style contract only after acceptance",
    "engineering-structure",
    "parallel-evidence-bands",
    "dic-field",
    "multiscale-evidence-stack",
    "feature-streams",
    "model-reasoning",
    "prediction-output",
    "Reply with the localized decision phrase",
    "scripts/quick_validate.py",
    "skill-local validator",
]

REQUIRED_BUNDLE_FILES = [
    "ct_dic_fatigue_graphical_abstract.png",
    "ct_dic_fatigue_graphical_abstract.pptx",
    "ct_dic_fatigue_graphical_abstract.svg",
    "ct_dic_fatigue_graphical_abstract.pdf",
    "prompt_plan.json",
    "layer_manifest.json",
    "quality_gate.json",
    "pptx_editability_audit.json",
    "directionality_audit.json",
    "schematic_audit.json",
    "design_confirmation_board.png",
    "design_zoom_inspection_sheet.png",
    "visual_acceptance_revision_matrix.md",
    "semantic_layer_matrix.md",
    "semantic_layer_matrix.json",
    "narrative_storyboard.md",
    "narrative_storyboard.json",
    "design_review_gate.md",
    "design_review_gate.json",
    "visual_self_critique.md",
    "visual_self_critique.json",
    "ppt_self_correction_report.md",
    "ppt_self_correction_report.json",
    "objective_completion_matrix.md",
    "objective_completion_matrix.json",
    "preacceptance_safety_audit.md",
    "preacceptance_safety_audit.json",
    "confirmation_handoff_audit.md",
    "confirmation_handoff_audit.json",
    "completion_evidence_audit.md",
    "completion_evidence_audit.json",
    "post_acceptance_dry_run_audit.md",
    "post_acceptance_dry_run_audit.json",
    "confirmation_packet.md",
    "confirmation_evidence.json",
    "design_decision_sheet.md",
    "design_decision_sheet.png",
    "review_index.html",
    "review_index_audit.json",
    "review_index_browser_audit.json",
    "review_index_browser_snapshot.png",
    "style_seed_candidate.json",
    "style_contract_promotion_plan.json",
    "style_contract_promotion_plan.md",
    "artifact_hash_manifest.json",
    "readiness_pending.json",
    "goal_completion_audit.json",
    "style_contract_application_report.json",
    "post_acceptance_finalization_runbook.md",
]


class Validator:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.notes: list[str] = []

    def fail(self, message: str) -> None:
        self.failures.append(message)

    def require_file(self, path: Path) -> bool:
        if not path.exists():
            self.fail(f"Missing required file: {path}")
            return False
        if path.is_file() and path.stat().st_size == 0:
            self.fail(f"Required file is empty: {path}")
            return False
        return True

    def read_text(self, path: Path) -> str:
        if not self.require_file(path):
            return ""
        return path.read_text(encoding="utf-8")

    def read_json(self, path: Path) -> dict:
        if not self.require_file(path):
            return {}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            self.fail(f"Invalid JSON in {path}: {exc}")
            return {}

    def require_equal(self, value, expected, label: str) -> None:
        if value != expected:
            self.fail(f"{label}: expected {expected!r}, got {value!r}")

    def require_true(self, value, label: str) -> None:
        if value is not True:
            self.fail(f"{label}: expected true, got {value!r}")


def expected_browser_decision_state_tokens(bundle: Path) -> list[str]:
    if (bundle / "design_decision.json").exists():
        return [
            "browser_accepted_gate_visible=True",
            "browser_decision_presence_visible=True",
        ]
    return [
        "browser_pending_gate_visible=True",
        "browser_decision_absence_visible=True",
    ]


def expected_design_decision_state(bundle: Path) -> str:
    decision_path = bundle / "design_decision.json"
    if not decision_path.exists():
        return "pending_user_design_confirmation"
    try:
        decision = json.loads(decision_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return "accepted_current_visual_direction"
    if decision.get("decision") == "request_visual_revision" or decision.get("accepted") is False:
        return "visual_revision_requested"
    return "accepted_current_visual_direction"


def validate_browser_decision_state_summary(bundle: Path, summary: dict, validator: Validator) -> None:
    if (bundle / "design_decision.json").exists():
        validator.require_true(summary.get("accepted_gate_visible"), "browser accepted gate visible")
        validator.require_true(summary.get("decision_presence_visible"), "browser decision presence visible")
        validator.require_equal(
            summary.get("pending_gate_visible"),
            False,
            "browser pending gate visible after acceptance",
        )
        validator.require_equal(
            summary.get("decision_absence_visible"),
            False,
            "browser decision absence visible after acceptance",
        )
        return

    validator.require_true(summary.get("pending_gate_visible"), "browser pending gate visible")
    validator.require_true(summary.get("decision_absence_visible"), "browser decision absence visible")
    validator.require_equal(
        summary.get("accepted_gate_visible"),
        False,
        "browser accepted gate visible before acceptance",
    )
    validator.require_equal(
        summary.get("decision_presence_visible"),
        False,
        "browser decision presence visible before acceptance",
    )


def validate_frontmatter(skill: Path, validator: Validator) -> None:
    skill_md = validator.read_text(skill / "SKILL.md")
    match = re.match(r"---\s*\n(?P<body>.*?)\n---", skill_md, flags=re.S)
    if not match:
        validator.fail("SKILL.md is missing YAML frontmatter")
        return
    frontmatter = match.group("body")
    if not re.search(r"^name:\s*scientific-figure-stylist\s*$", frontmatter, flags=re.M):
        validator.fail("SKILL.md frontmatter must name scientific-figure-stylist")
    if not re.search(r"^description:\s*Use when .+", frontmatter, flags=re.M):
        validator.fail("SKILL.md frontmatter description must start with 'Use when'")


def validate_metadata(skill: Path, validator: Validator) -> None:
    metadata = validator.read_text(skill / "agents" / "openai.yaml")
    searchable = metadata.lower()
    required = [
        "$scientific-figure-stylist",
        "graphical abstract",
        "ppt",
        "svg",
        "editable",
        "design-review",
    ]
    for token in required:
        if token not in searchable:
            validator.fail(f"agents/openai.yaml missing token: {token}")
    if "metal-fatigue" not in searchable and "metal fatigue" not in searchable:
        validator.fail("agents/openai.yaml missing token: metal-fatigue or metal fatigue")


def validate_docs(skill: Path, validator: Validator) -> None:
    skill_md = validator.read_text(skill / "SKILL.md")
    contract = validator.read_text(skill / "references" / "user-style-contract-metal-fatigue.md")
    combined = f"{skill_md}\n{contract}"
    for token in REQUIRED_DOC_TOKENS:
        if token not in combined:
            validator.fail(f"Skill docs missing required token: {token}")


def validate_scripts(skill: Path, validator: Validator) -> None:
    scripts = skill / "scripts"
    for script in REQUIRED_SCRIPTS:
        validator.require_file(scripts / script)


def validate_bundle(bundle: Path, validator: Validator) -> None:
    if not bundle.exists():
        validator.fail(f"Bundle not found: {bundle}")
        return

    for filename in REQUIRED_BUNDLE_FILES:
        validator.require_file(bundle / filename)

    design_decision = bundle / "design_decision.json"
    if design_decision.exists():
        validator.fail(f"design_decision.json should be absent before explicit user acceptance: {design_decision}")
    else:
        validator.notes.append("design_decision.json: absent")

    post_acceptance = bundle / "post_acceptance_finalization_report.json"
    if post_acceptance.exists():
        validator.fail(
            "post_acceptance_finalization_report.json should be absent before explicit user acceptance: "
            f"{post_acceptance}"
        )
    else:
        validator.notes.append("post_acceptance_finalization_report.json: absent")

    quality = validator.read_json(bundle / "quality_gate.json")
    validator.require_true(quality.get("summary", {}).get("passed"), "quality_gate.summary.passed")

    readiness = validator.read_json(bundle / "readiness_pending.json")
    readiness_summary = readiness.get("summary", {})
    validator.require_equal(readiness_summary.get("failed_requirement_count"), 0, "readiness failed count")
    validator.require_equal(
        readiness_summary.get("pending_requirements"),
        ["user_design_confirmation"],
        "readiness pending requirements",
    )
    readiness_requirements = {
        item.get("id"): item
        for item in readiness.get("requirements", [])
        if isinstance(item, dict) and item.get("id")
    }
    readiness_visual = readiness_requirements.get("visual_review_handoff_sources")
    if readiness_visual is None:
        validator.fail("readiness audit missing requirement row: visual_review_handoff_sources")
    else:
        validator.require_equal(
            readiness_visual.get("status"),
            "passed",
            "readiness visual review handoff sources status",
        )
        readiness_visual_evidence = str(readiness_visual.get("evidence") or "")
        for token in [
            "review_index_passed=True",
            "review_index_status_visible=True",
        ]:
            if token not in readiness_visual_evidence:
                validator.fail(
                    "readiness visual review handoff sources evidence missing token: "
                    f"{token}"
                )
        if (bundle / "review_index_browser_audit.json").exists():
            for token in [
                "browser_passed=True",
                "browser_status_visible=True",
                *expected_browser_decision_state_tokens(bundle),
            ]:
                if token not in readiness_visual_evidence:
                    validator.fail(
                        "readiness visual review handoff sources evidence missing token: "
                        f"{token}"
                    )

    goal = validator.read_json(bundle / "goal_completion_audit.json")
    validator.require_equal(goal.get("ready_for_goal_completion"), False, "goal ready_for_goal_completion")
    validator.require_equal(goal.get("completion_blocker"), "user_design_confirmation", "goal completion blocker")
    goal_summary = goal.get("summary", {})
    validator.require_equal(goal_summary.get("failed_requirement_count"), 0, "goal failed count")
    validator.require_equal(goal_summary.get("pending_requirements"), ["user_design_confirmation"], "goal pending")
    goal_requirements = goal.get("requirements", {})
    visual_goal_requirement = goal_requirements.get("visual_review_handoff")
    if visual_goal_requirement is None:
        validator.fail("goal completion audit missing requirement row: visual_review_handoff")
    else:
        validator.require_equal(
            visual_goal_requirement.get("status"),
            "passed",
            "goal visual review handoff requirement status",
        )
        visual_goal_evidence = str(visual_goal_requirement.get("evidence") or "")
        for token in [
            "confirmation_ready=True",
            "review_index_passed=True",
            "review_index_status_visible=True",
        ]:
            if token not in visual_goal_evidence:
                validator.fail(
                    "goal visual review handoff evidence missing token: "
                    f"{token}"
                )
        if (bundle / "review_index_browser_audit.json").exists():
            for token in [
                "browser_passed=True",
                "browser_status_visible=True",
                *expected_browser_decision_state_tokens(bundle),
            ]:
                if token not in visual_goal_evidence:
                    validator.fail(
                        "goal visual review handoff evidence missing token: "
                        f"{token}"
                    )
    validator.notes.append("goal blocker: user_design_confirmation")

    layer_manifest = validator.read_json(bundle / "layer_manifest.json")
    style_basis = layer_manifest.get("style_basis", {})
    validator.require_equal(style_basis.get("nature_reference"), "nature-portfolio-playbook", "nature reference")
    validator.require_equal(
        style_basis.get("nature_visual_direction"),
        "broad-reader-claim-supported-by-evidence-chain",
        "nature visual direction",
    )
    ppt_self = layer_manifest.get("ppt_self_correction", {})
    validator.require_equal(
        ppt_self.get("policy"),
        "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
        "PPT self-correction policy",
    )
    if len(ppt_self.get("applied_corrections", [])) < 4:
        validator.fail("PPT self-correction should record at least four applied corrections")

    design_gate = validator.read_json(bundle / "design_review_gate.json")
    design_summary = design_gate.get("summary", {})
    validator.require_true(design_summary.get("machine_gate_passed"), "design_review_gate machine gate")
    validator.require_equal(
        design_summary.get("pending_user_gate"),
        ["user_design_confirmation"],
        "design_review_gate pending gate",
    )
    if design_summary.get("criteria_count", 0) < 11:
        validator.fail("design_review_gate should include Nature/PPT criteria; expected at least 11 criteria")

    self_critique = validator.read_json(bundle / "visual_self_critique.json")
    self_summary = self_critique.get("summary", {})
    validator.require_equal(
        self_summary.get("review_recommendation"),
        "ready_for_user_confirmation",
        "visual self-critique recommendation",
    )
    validator.require_equal(
        self_summary.get("pending_user_gate"),
        ["user_design_confirmation"],
        "visual self-critique pending gate",
    )
    validator.require_equal(self_summary.get("hard_failure_count"), 0, "visual self-critique hard failures")

    ppt_self_report = validator.read_json(bundle / "ppt_self_correction_report.json")
    ppt_self_summary = ppt_self_report.get("summary", {})
    validator.require_true(ppt_self_summary.get("passed"), "PPT self-correction report summary")
    validator.require_equal(
        ppt_self_summary.get("policy"),
        "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
        "PPT self-correction report policy",
    )
    validator.require_equal(
        ppt_self_summary.get("mode"),
        "manual-layout-judgment",
        "PPT self-correction report mode",
    )
    validator.require_equal(
        ppt_self_summary.get("pending_user_gate"),
        ["user_design_confirmation"],
        "PPT self-correction report pending gate",
    )
    validator.require_equal(
        ppt_self_summary.get("decision_record_exists"),
        False,
        "PPT self-correction report decision record state",
    )
    validator.require_equal(
        ppt_self_summary.get("not_a_design_decision"),
        True,
        "PPT self-correction report design-decision guard",
    )

    objective = validator.read_json(bundle / "objective_completion_matrix.json")
    objective_summary = objective.get("summary", {})
    validator.require_equal(
        objective_summary.get("ready_for_goal_completion"),
        False,
        "objective completion matrix ready_for_goal_completion",
    )
    validator.require_equal(
        objective_summary.get("decision_state"),
        expected_design_decision_state(bundle),
        "objective completion matrix decision state",
    )
    validator.require_equal(
        objective_summary.get("completion_blocker"),
        "user_design_confirmation",
        "objective completion matrix blocker",
    )
    validator.require_true(
        objective_summary.get("machine_side_requirements_passed"),
        "objective completion matrix machine-side requirements",
    )
    validator.require_equal(
        objective_summary.get("total_requirement_count"),
        17,
        "objective completion matrix total requirements",
    )
    validator.require_equal(
        objective_summary.get("passed_requirement_count"),
        15,
        "objective completion matrix passed requirements",
    )
    validator.require_equal(
        objective_summary.get("failed_requirement_count"),
        0,
        "objective completion matrix failed requirements",
    )
    validator.require_equal(
        objective_summary.get("pending_requirements"),
        ["user_design_confirmation", "post_acceptance_finalization_and_contract_application"],
        "objective completion matrix pending requirements",
    )
    validator.require_equal(
        objective_summary.get("decision_record_exists"),
        False,
        "objective completion matrix decision record state",
    )
    validator.require_equal(
        objective_summary.get("not_a_design_decision"),
        True,
        "objective completion matrix design-decision guard",
    )
    objective_passed_requirements = objective_summary.get("passed_requirements") or []
    if "preacceptance_boundary_preserved" not in objective_passed_requirements:
        validator.fail(
            "objective completion matrix passed requirements missing: "
            "preacceptance_boundary_preserved"
        )
    if "confirmation_handoff_synchronized" not in objective_passed_requirements:
        validator.fail(
            "objective completion matrix passed requirements missing: "
            "confirmation_handoff_synchronized"
        )
    if "post_acceptance_closure_dry_run" not in objective_passed_requirements:
        validator.fail(
            "objective completion matrix passed requirements missing: "
            "post_acceptance_closure_dry_run"
        )
    objective_requirements = {
        item.get("id"): item
        for item in objective.get("requirements", [])
        if isinstance(item, dict) and item.get("id")
    }
    visual_review_requirement = objective_requirements.get("visual_review_handoff")
    if visual_review_requirement is None:
        validator.fail(
            "objective completion matrix missing requirement row: "
            "visual_review_handoff"
        )
    else:
        validator.require_equal(
            visual_review_requirement.get("status"),
            "passed",
            "objective visual review handoff requirement status",
        )
        visual_review_evidence = str(visual_review_requirement.get("evidence") or "")
        for required_token in [
            "confirmation_ready=True",
            "review_index_passed=True",
            "review_index_status_visible=True",
            "browser_passed=True",
            "browser_status_visible=True",
            *expected_browser_decision_state_tokens(bundle),
        ]:
            if required_token not in visual_review_evidence:
                validator.fail(
                    "objective visual review handoff evidence missing token: "
                    f"{required_token}"
                )
    preacceptance_requirement = objective_requirements.get("preacceptance_boundary_preserved")
    if preacceptance_requirement is None:
        validator.fail(
            "objective completion matrix missing requirement row: "
            "preacceptance_boundary_preserved"
        )
    else:
        validator.require_equal(
            preacceptance_requirement.get("status"),
            "passed",
            "objective preacceptance boundary requirement status",
        )
        validator.require_equal(
            preacceptance_requirement.get("human_judgment_required"),
            False,
            "objective preacceptance boundary human judgment flag",
        )
        preacceptance_proofs = set(preacceptance_requirement.get("proof_files") or [])
        for required_proof in ["preacceptance_safety_audit.json", "preacceptance_safety_audit.md"]:
            if required_proof not in preacceptance_proofs:
                validator.fail(
                    "objective preacceptance boundary proof files missing: "
                    f"{required_proof}"
                )
        preacceptance_evidence = str(preacceptance_requirement.get("evidence") or "")
        for required_token in [
            "completion_blocker=user_design_confirmation",
            "decision_record_exists=False",
            "post_acceptance_finalization_report_exists=False",
        ]:
            if required_token not in preacceptance_evidence:
                validator.fail(
                    "objective preacceptance boundary evidence missing token: "
                    f"{required_token}"
                )
    handoff_requirement = objective_requirements.get("confirmation_handoff_synchronized")
    if handoff_requirement is None:
        validator.fail(
            "objective completion matrix missing requirement row: "
            "confirmation_handoff_synchronized"
        )
    else:
        validator.require_equal(
            handoff_requirement.get("status"),
            "passed",
            "objective confirmation handoff requirement status",
        )
        validator.require_equal(
            handoff_requirement.get("human_judgment_required"),
            False,
            "objective confirmation handoff human judgment flag",
        )
        handoff_proofs = set(handoff_requirement.get("proof_files") or [])
        for required_proof in ["confirmation_handoff_audit.json", "confirmation_handoff_audit.md"]:
            if required_proof not in handoff_proofs:
                validator.fail(
                    "objective confirmation handoff proof files missing: "
                    f"{required_proof}"
                )
        handoff_evidence = str(handoff_requirement.get("evidence") or "")
        for required_token in [
            "pending_user_gate=['user_design_confirmation']",
            "failed_check_count=0",
            "decision_record_exists=False",
            "post_acceptance_finalization_report_exists=False",
        ]:
            if required_token not in handoff_evidence:
                validator.fail(
                    "objective confirmation handoff evidence missing token: "
                    f"{required_token}"
                )
    dry_run_requirement = objective_requirements.get("post_acceptance_closure_dry_run")
    if dry_run_requirement is None:
        validator.fail(
            "objective completion matrix missing requirement row: "
            "post_acceptance_closure_dry_run"
        )
    else:
        validator.require_equal(
            dry_run_requirement.get("status"),
            "passed",
            "objective post-acceptance dry-run requirement status",
        )
        validator.require_equal(
            dry_run_requirement.get("human_judgment_required"),
            False,
            "objective post-acceptance dry-run human judgment flag",
        )
        dry_run_proofs = set(dry_run_requirement.get("proof_files") or [])
        for required_proof in ["post_acceptance_dry_run_audit.json", "post_acceptance_dry_run_audit.md"]:
            if required_proof not in dry_run_proofs:
                validator.fail(
                    "objective post-acceptance dry-run proof files missing: "
                    f"{required_proof}"
                )
        dry_run_evidence = str(dry_run_requirement.get("evidence") or "")
        for required_token in [
            "dry_run_passed=True",
            "temporary_completion_claim_allowed=True",
            "original_bundle_preserved=True",
            "not_a_design_decision=True",
        ]:
            if required_token not in dry_run_evidence:
                validator.fail(
                    "objective post-acceptance dry-run evidence missing token: "
                    f"{required_token}"
                )

    preacceptance = validator.read_json(bundle / "preacceptance_safety_audit.json")
    preacceptance_summary = preacceptance.get("summary", {})
    validator.require_true(preacceptance_summary.get("passed"), "pre-acceptance safety audit summary")
    validator.require_equal(
        preacceptance_summary.get("policy"),
        "preserve-user-confirmation-boundary-before-style-contract-application",
        "pre-acceptance safety audit policy",
    )
    validator.require_equal(
        preacceptance_summary.get("pending_user_gate"),
        ["user_design_confirmation"],
        "pre-acceptance safety audit pending gate",
    )
    validator.require_equal(
        preacceptance_summary.get("completion_blocker"),
        "user_design_confirmation",
        "pre-acceptance safety audit blocker",
    )
    validator.require_equal(
        preacceptance_summary.get("decision_record_exists"),
        False,
        "pre-acceptance safety audit decision record state",
    )
    validator.require_equal(
        preacceptance_summary.get("post_acceptance_finalization_report_exists"),
        False,
        "pre-acceptance safety audit finalization report state",
    )
    validator.require_equal(
        preacceptance_summary.get("not_a_design_decision"),
        True,
        "pre-acceptance safety audit design-decision guard",
    )

    handoff = validator.read_json(bundle / "confirmation_handoff_audit.json")
    handoff_summary = handoff.get("summary", {})
    validator.require_true(handoff_summary.get("passed"), "confirmation handoff audit summary")
    validator.require_equal(
        handoff_summary.get("mode"),
        "preacceptance-confirmation-handoff-audit",
        "confirmation handoff audit mode",
    )
    validator.require_equal(
        handoff_summary.get("pending_user_gate"),
        ["user_design_confirmation"],
        "confirmation handoff audit pending gate",
    )
    validator.require_equal(
        handoff_summary.get("decision_record_exists"),
        False,
        "confirmation handoff audit decision record state",
    )
    validator.require_equal(
        handoff_summary.get("post_acceptance_finalization_report_exists"),
        False,
        "confirmation handoff audit finalization report state",
    )
    validator.require_equal(
        handoff_summary.get("not_a_design_decision"),
        True,
        "confirmation handoff audit design-decision guard",
    )
    handoff_checks = {
        item.get("id"): item
        for item in handoff.get("checks", [])
        if isinstance(item, dict) and item.get("id")
    }
    status_check = handoff_checks.get("design_decision_sheet_status_semantics")
    if status_check is None:
        validator.fail("confirmation_handoff_audit missing check: design_decision_sheet_status_semantics")
    else:
        validator.require_equal(
            status_check.get("status"),
            "passed",
            "confirmation handoff design decision sheet status semantics",
        )
        status_evidence = str(status_check.get("evidence") or "")
        for token in [
            "badge_sequence=READY,WAIT,PENDING,BLOCKED",
            "user_design_confirmation",
            "ready=false",
        ]:
            if token not in status_evidence:
                validator.fail(
                    "confirmation_handoff_audit design_decision_sheet_status_semantics "
                    f"evidence missing token: {token}"
                )
    state_check = handoff_checks.get("decision_state_synchronized")
    if state_check is None:
        validator.fail("confirmation_handoff_audit missing check: decision_state_synchronized")
    else:
        validator.require_equal(
            state_check.get("status"),
            "passed",
            "confirmation handoff decision state synchronization",
        )
        state_evidence = str(state_check.get("evidence") or "")
        for token in [
            "confirmation_evidence.decision_state=pending_user_design_confirmation",
            "confirmation_evidence.human_review_gate.decision_state=pending_user_design_confirmation",
            "objective_completion_matrix.summary.decision_state=pending_user_design_confirmation",
            "completion_evidence_audit.summary.decision_state=pending_user_design_confirmation",
        ]:
            if token not in state_evidence:
                validator.fail(
                    "confirmation_handoff_audit decision_state_synchronized "
                    f"evidence missing token: {token}"
                )

    completion_evidence = validator.read_json(bundle / "completion_evidence_audit.json")
    completion_summary = completion_evidence.get("summary", {})
    validator.require_equal(
        completion_summary.get("goal_achieved"),
        False,
        "completion evidence audit goal achieved state",
    )
    validator.require_equal(
        completion_summary.get("decision_state"),
        expected_design_decision_state(bundle),
        "completion evidence audit decision state",
    )
    validator.require_equal(
        completion_summary.get("completion_claim_allowed"),
        False,
        "completion evidence audit completion claim state",
    )
    validator.require_equal(
        completion_summary.get("completion_blocker"),
        "user_design_confirmation",
        "completion evidence audit blocker",
    )
    validator.require_equal(
        completion_summary.get("proved_requirement_count"),
        15,
        "completion evidence audit proved requirements",
    )
    validator.require_equal(
        completion_summary.get("blocked_requirement_count"),
        2,
        "completion evidence audit blocked requirements",
    )
    validator.require_equal(
        completion_summary.get("failed_requirement_count"),
        0,
        "completion evidence audit failed requirements",
    )
    validator.require_equal(
        completion_summary.get("weak_or_missing_evidence_count"),
        0,
        "completion evidence audit weak evidence requirements",
    )
    validator.require_equal(
        completion_summary.get("blocking_requirements"),
        ["user_design_confirmation", "post_acceptance_finalization_and_contract_application"],
        "completion evidence audit blocking requirements",
    )
    validator.require_equal(
        completion_summary.get("decision_record_exists"),
        False,
        "completion evidence audit decision record state",
    )
    validator.require_equal(
        completion_summary.get("post_acceptance_finalization_report_exists"),
        False,
        "completion evidence audit finalization report state",
    )
    validator.require_equal(
        completion_summary.get("not_a_design_decision"),
        True,
        "completion evidence audit design-decision guard",
    )
    completion_requirements = {
        item.get("id"): item
        for item in completion_evidence.get("requirements", [])
        if isinstance(item, dict) and item.get("id")
    }
    completion_visual_review = completion_requirements.get("visual_review_handoff")
    if completion_visual_review is None:
        validator.fail("completion evidence audit missing requirement row: visual_review_handoff")
    else:
        validator.require_equal(
            completion_visual_review.get("audit_status"),
            "proved",
            "completion evidence visual review handoff status",
        )
        completion_visual_evidence = str(completion_visual_review.get("current_state_evidence") or "")
        for token in [
            "confirmation_ready=True",
            "review_index_passed=True",
            "review_index_status_visible=True",
            "browser_passed=True",
            "browser_status_visible=True",
            *expected_browser_decision_state_tokens(bundle),
        ]:
            if token not in completion_visual_evidence:
                validator.fail(
                    "completion evidence visual review handoff missing token: "
                    f"{token}"
                )
    validator.notes.append("completion evidence audit: blocked by user_design_confirmation")

    dry_run = validator.read_json(bundle / "post_acceptance_dry_run_audit.json")
    dry_run_summary = dry_run.get("summary", {})
    validator.require_true(dry_run_summary.get("dry_run_passed"), "post-acceptance dry-run audit summary")
    validator.require_equal(
        dry_run_summary.get("not_a_design_decision"),
        True,
        "post-acceptance dry-run audit design-decision guard",
    )
    validator.require_equal(
        dry_run_summary.get("original_bundle_preserved"),
        True,
        "post-acceptance dry-run audit original bundle preservation",
    )
    validator.require_equal(
        dry_run_summary.get("original_design_decision_exists"),
        False,
        "post-acceptance dry-run audit original design decision state",
    )
    validator.require_equal(
        dry_run_summary.get("original_post_acceptance_finalization_report_exists"),
        False,
        "post-acceptance dry-run audit original finalization report state",
    )
    validator.require_equal(
        dry_run_summary.get("temporary_finalization_status"),
        "accepted_finalized",
        "post-acceptance dry-run audit temporary finalization status",
    )
    validator.require_equal(
        dry_run_summary.get("temporary_style_contract_application_status"),
        "applied",
        "post-acceptance dry-run audit temporary contract application status",
    )
    validator.require_equal(
        dry_run_summary.get("temporary_goal_ready_for_completion"),
        True,
        "post-acceptance dry-run audit temporary goal state",
    )
    validator.require_equal(
        dry_run_summary.get("temporary_completion_claim_allowed"),
        True,
        "post-acceptance dry-run audit temporary completion claim state",
    )
    validator.require_equal(
        dry_run_summary.get("completion_blocker"),
        "user_design_confirmation",
        "post-acceptance dry-run audit original completion blocker",
    )
    validator.notes.append("post-acceptance dry-run audit: temporary closure passed; original bundle preserved")

    expected_state = expected_design_decision_state(bundle)
    review_index_text = validator.read_text(bundle / "review_index.html")
    for token in [
        f'data-decision-state="{expected_state}"',
        f"<strong>Decision state</strong><span><code>{expected_state}</code></span>",
    ]:
        if token not in review_index_text:
            validator.fail(
                "review_index.html missing decision state text: "
                f"{expected_state}"
            )

    review_index = validator.read_json(bundle / "review_index_audit.json")
    validator.require_true(review_index.get("summary", {}).get("passed"), "review_index_audit summary")
    validator.require_equal(review_index.get("summary", {}).get("loaded_image_count"), 4, "review_index_audit loaded image count")
    validator.require_equal(
        review_index.get("summary", {}).get("decision_state"),
        expected_state,
        "review_index_audit canonical decision state",
    )
    required_links = review_index.get("checks", {}).get("required_links_present", {}).get("required_links", [])
    if "design_decision_sheet.png" not in required_links:
        validator.fail("review_index_audit required links missing design_decision_sheet.png")
    image_sources = [item.get("src") for item in review_index.get("image_details", [])]
    if "design_decision_sheet.png" not in image_sources:
        validator.fail("review_index_audit image details missing design_decision_sheet.png")
    validator.require_true(
        review_index.get("checks", {}).get("nature_ppt_handoff_visible", {}).get("passed"),
        "review_index_audit Nature/PPT handoff",
    )
    decision_state_visible = review_index.get("checks", {}).get("canonical_decision_state_visible")
    if not isinstance(decision_state_visible, dict):
        validator.fail("review_index_audit missing check: canonical_decision_state_visible")
    else:
        validator.require_true(
            decision_state_visible.get("passed"),
            "review_index_audit canonical decision state",
        )
        validator.require_equal(
            decision_state_visible.get("expected_state"),
            expected_state,
            "review_index_audit canonical decision state expected value",
        )
    status_visible = review_index.get("checks", {}).get("design_decision_sheet_status_visible")
    if not isinstance(status_visible, dict):
        validator.fail("review_index_audit missing check: design_decision_sheet_status_visible")
    else:
        validator.require_true(
            status_visible.get("passed"),
            "review_index_audit design decision sheet status",
        )
        status_snippets = status_visible.get("required_snippets") or []
        for token in [
            "Design decision sheet status",
            'data-status-badge="READY"',
            'data-status-badge="WAIT"',
            'data-status-badge="PENDING"',
            'data-status-badge="BLOCKED"',
            "user_design_confirmation",
            "ready=false",
        ]:
            if token not in status_snippets:
                validator.fail(
                    "review_index_audit design_decision_sheet_status_visible "
                    f"required snippets missing token: {token}"
                )

    browser = validator.read_json(bundle / "review_index_browser_audit.json")
    browser_summary = browser.get("summary", {})
    validator.require_true(browser_summary.get("passed"), "browser review-index audit")
    validator.require_true(
        browser_summary.get("nature_ppt_handoff_visible"),
        "browser Nature/PPT handoff",
    )
    validator.require_true(
        browser_summary.get("design_decision_sheet_status_visible"),
        "browser design decision sheet status",
    )
    validator.require_equal(
        browser_summary.get("decision_state"),
        expected_state,
        "browser canonical decision state",
    )
    validator.require_true(
        browser_summary.get("decision_state_visible"),
        "browser canonical decision state visibility",
    )
    browser_decision_state = browser.get("canonical_decision_state")
    if not isinstance(browser_decision_state, dict):
        validator.fail("review_index_browser_audit missing section: canonical_decision_state")
    else:
        validator.require_equal(
            browser_decision_state.get("expected"),
            expected_state,
            "browser canonical decision state expected value",
        )
        validator.require_true(
            browser_decision_state.get("visible"),
            "browser canonical decision state visible",
        )
    validate_browser_decision_state_summary(bundle, browser_summary, validator)
    validator.require_equal(browser_summary.get("visible_required_image_count"), 4, "browser required image count")
    browser_status = browser.get("design_decision_sheet_status")
    if not isinstance(browser_status, dict):
        validator.fail("review_index_browser_audit missing section: design_decision_sheet_status")
    else:
        if browser_status.get("missing_text_snippets") != []:
            validator.fail(
                "review_index_browser_audit design_decision_sheet_status has missing text snippets: "
                f"{browser_status.get('missing_text_snippets')!r}"
            )
        required_badges = browser_status.get("required_badges") or []
        for badge in ["READY", "WAIT", "PENDING", "BLOCKED"]:
            if badge not in required_badges:
                validator.fail(
                    "review_index_browser_audit design_decision_sheet_status "
                    f"required_badges missing token: {badge}"
                )
            badge_detail = (browser_status.get("badges") or {}).get(badge)
            if not isinstance(badge_detail, dict) or badge_detail.get("visible") is not True:
                validator.fail(
                    "review_index_browser_audit design_decision_sheet_status "
                    f"badge not visible: {badge}"
                )

    evidence = validator.read_json(bundle / "confirmation_evidence.json")
    sheet_text = validator.read_text(bundle / "design_decision_sheet.md")
    matrix_text = validator.read_text(bundle / "visual_acceptance_revision_matrix.md")
    if f"- Decision state: `{expected_state}`" not in sheet_text:
        validator.fail(
            "design_decision_sheet.md missing decision state text: "
            f"{expected_state}"
        )
    if f"| Decision state | `{expected_state}` |" not in matrix_text:
        validator.fail(
            "visual_acceptance_revision_matrix.md missing decision state row: "
            f"{expected_state}"
        )
    validator.require_equal(
        evidence.get("decision_state"),
        expected_state,
        "confirmation evidence decision state",
    )
    validator.require_equal(
        evidence.get("human_review_gate", {}).get("decision_state"),
        expected_state,
        "confirmation human review gate decision state",
    )
    validator.require_true(
        evidence.get("artifacts", {}).get("design_decision_sheet_image", {}).get("exists"),
        "packet design decision sheet image artifact",
    )
    nature_ppt = evidence.get("nature_ppt_review", {})
    validator.require_equal(nature_ppt.get("nature_reference"), "nature-portfolio-playbook", "packet Nature reference")
    validator.require_equal(
        nature_ppt.get("ppt_layout_policy"),
        "self-correct-editable-ppt-structure-do-not-copy-nature-layout",
        "packet PPT layout policy",
    )

    manifest = validator.read_json(bundle / "artifact_hash_manifest.json")
    manifest_summary = manifest.get("summary", {})
    validator.require_equal(
        manifest_summary.get("artifact_count"),
        16,
        "artifact hash manifest artifact count",
    )
    validator.require_equal(
        manifest_summary.get("hashed_artifact_count"),
        16,
        "artifact hash manifest hashed artifact count",
    )
    validator.require_equal(
        manifest_summary.get("missing_artifact_count"),
        0,
        "artifact hash manifest missing artifact count",
    )
    validator.require_true(
        manifest_summary.get("core_artifacts_complete"),
        "artifact hash manifest core artifacts complete",
    )
    sheet_manifest_record = manifest.get("artifacts", {}).get("design_decision_sheet_image")
    if not isinstance(sheet_manifest_record, dict):
        validator.fail("artifact_hash_manifest.json missing artifact: design_decision_sheet_image")
    else:
        validator.require_equal(
            sheet_manifest_record.get("filename"),
            "design_decision_sheet.png",
            "artifact hash manifest design_decision_sheet_image filename",
        )
        validator.require_true(
            sheet_manifest_record.get("exists"),
            "artifact hash manifest design_decision_sheet_image exists",
        )
        if len(sheet_manifest_record.get("sha256") or "") != 64:
            validator.fail("artifact_hash_manifest.json design_decision_sheet_image missing SHA-256 hash")

    style_report = validator.read_json(bundle / "style_contract_application_report.json")
    validator.require_equal(
        style_report.get("status"),
        "blocked_plan_not_ready",
        "pre-acceptance style contract application status",
    )
    validator.require_equal(
        style_report.get("blockers"),
        ["user_design_confirmation"],
        "pre-acceptance style contract blockers",
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Quick validation for the scientific-figure-stylist skill.")
    parser.add_argument("--skill-path", type=Path, default=DEFAULT_SKILL)
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    validator = Validator()
    skill = args.skill_path.resolve()
    bundle = args.bundle.resolve()

    validate_frontmatter(skill, validator)
    validate_metadata(skill, validator)
    validate_docs(skill, validator)
    validate_scripts(skill, validator)
    validate_bundle(bundle, validator)

    if validator.failures:
        print("Skill validation failed:")
        for failure in validator.failures:
            print(f"- {failure}")
        return 1

    print("Skill is valid!")
    print("skill-local validator: scientific-figure-stylist/scripts/quick_validate.py")
    print(f"skill: {skill}")
    print(f"bundle: {bundle}")
    for note in validator.notes:
        print(note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
