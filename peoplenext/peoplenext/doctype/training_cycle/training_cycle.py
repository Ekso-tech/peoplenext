# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Optional

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, nowdate


TRAINING_FLOW_SEQUENCE = [
    "Need Identification",
    "Plan Preparation",
    "Plan Finalization",
    "Resource & Approval",
    "Communication",
    "Execution",
    "Feedback",
    "Effectiveness Evaluation",
    "MIS Generation",
]


class TrainingCycle(Document):
    """Implements the nine-step training management process."""

    def validate(self) -> None:
        self._ensure_period_validity()
        self._populate_participant_metadata()
        self._update_plan_participant_counts()
        self._update_aggregates()

        if not self.is_new():
            self._validate_flow_requirements()

    def before_submit(self) -> None:
        """Ensure that submission can only happen after MIS generation is completed."""

        target_state = self._get_target_state()
        if target_state != "MIS Generation":
            frappe.throw(
                _("Please complete the MIS Generation step before submitting the Training Cycle."),
                title=_("Training Workflow Incomplete"),
            )

        self._ensure_effectiveness_evaluated(final_check=True)
        if not self.mis_generated_on:
            self.mis_generated_on = nowdate()

        self._update_aggregates(force=True)

    # ---------------------------------------------------------------------
    # Validation helpers
    # ---------------------------------------------------------------------

    def _ensure_period_validity(self) -> None:
        if self.period_start_date and self.period_end_date:
            if self.period_end_date < self.period_start_date:
                frappe.throw(_("Period End Date cannot be earlier than Period Start Date."))

    def _populate_participant_metadata(self) -> None:
        participant_employee_cache: Dict[str, Dict[str, Optional[str]]] = {}

        has_single_session = len(self.monthly_plan or []) == 1
        default_session_title: Optional[str] = None
        if has_single_session:
            default_session_title = (self.monthly_plan[0].session_title or "").strip() or None

        for participant in self.participants or []:
            if default_session_title and not (participant.training_session or "").strip():
                participant.training_session = default_session_title

            employee = participant.employee
            if not employee:
                continue

            if employee not in participant_employee_cache:
                participant_employee_cache[employee] = frappe.db.get_value(  # type: ignore[assignment]
                    "Employee",
                    employee,
                    ["employee_name", "department"],
                    as_dict=True,
                ) or {"employee_name": None, "department": None}

            cache = participant_employee_cache[employee]
            if cache.get("employee_name") and not participant.employee_name:
                participant.employee_name = cache["employee_name"]
            if cache.get("department") and not participant.department:
                participant.department = cache["department"]

    def _get_participants_by_session(self) -> Dict[str, List[Document]]:
        sessions: Dict[str, List[Document]] = defaultdict(list)
        for participant in self.participants or []:
            session_key = (participant.training_session or "").strip()
            if not session_key:
                continue
            sessions[session_key].append(participant)
        return sessions

    def _update_plan_participant_counts(self) -> None:
        session_participants = self._get_participants_by_session()

        for plan_item in self.monthly_plan or []:
            session_title = (plan_item.session_title or "").strip()
            participants = session_participants.get(session_title, [])
            plan_item.actual_participants = len(
                [
                    participant
                    for participant in participants
                    if participant.attendance_status in {"Present", "Absent", "On Leave"}
                ]
            )

            if plan_item.status == "Conducted" and not plan_item.actual_date:
                plan_item.actual_date = plan_item.planned_date

            if plan_item.status == "Conducted" and not plan_item.actual_duration_hours:
                plan_item.actual_duration_hours = plan_item.planned_duration_hours

    def _update_aggregates(self, force: bool = False) -> None:
        session_participants = self._get_participants_by_session()

        self.planned_sessions = len(self.monthly_plan or [])
        self.conducted_sessions = sum(1 for item in self.monthly_plan or [] if item.status == "Conducted")
        self.total_participants = len(self.participants or [])

        planned_hours = 0.0
        for plan_item in self.monthly_plan or []:
            duration = flt(plan_item.planned_duration_hours, 2)
            headcount = plan_item.expected_participants or len(
                session_participants.get((plan_item.session_title or "").strip(), [])
            )
            planned_hours += duration * max(headcount, 0)

        self.total_man_hours_planned = flt(planned_hours, 2)
        self.total_man_hours_actual = flt(
            sum(
                flt(participant.attended_hours, 2)
                for participant in self.participants or []
                if participant.attendance_status == "Present"
            ),
            2,
        )

        feedback_scores = [
            flt(participant.feedback_score, 2)
            for participant in self.participants or []
            if participant.feedback_status == "Submitted" and participant.feedback_score is not None
        ]
        self.average_feedback_score = flt(
            sum(feedback_scores) / len(feedback_scores),
            2,
        ) if feedback_scores else 0.0

        effectiveness_scores = [
            flt(evaluation.effectiveness_score, 2)
            for evaluation in self.effectiveness_evaluations or []
            if evaluation.status == "Completed" and evaluation.effectiveness_score is not None
        ]
        self.average_effectiveness_score = flt(
            sum(effectiveness_scores) / len(effectiveness_scores),
            2,
        ) if effectiveness_scores else 0.0

        total_needs = len(self.training_needs or [])
        addressed_needs = {
            (plan.need_reference or plan.training_topic or plan.session_title or "").strip()
            for plan in self.monthly_plan or []
            if plan.status != "Cancelled"
        }
        addressed_needs.discard("")
        self.need_fulfillment_percentage = flt(
            (len(addressed_needs) / total_needs) * 100,
            2,
        ) if total_needs else 0.0

        if force and self.workflow_state == "MIS Generation" and not self.mis_generated_on:
            self.mis_generated_on = nowdate()

    def _validate_flow_requirements(self) -> None:
        target_state = self._get_target_state()
        previous_state = self._get_previous_state() or TRAINING_FLOW_SEQUENCE[0]

        if target_state == previous_state:
            return

        validators = {
            "Plan Preparation": self._ensure_training_needs_present,
            "Plan Finalization": self._ensure_plan_items_present,
            "Resource & Approval": self._ensure_resources_approved,
            "Communication": self._ensure_participant_communication,
            "Execution": self._ensure_execution_marked,
            "Feedback": self._ensure_feedback_completed,
            "Effectiveness Evaluation": self._ensure_effectiveness_evaluated,
            "MIS Generation": self._ensure_mis_ready,
        }

        validator = validators.get(target_state)
        if validator:
            validator()

        if target_state == "MIS Generation" and not self.mis_generated_on:
            self.mis_generated_on = nowdate()

    def _ensure_training_needs_present(self) -> None:
        if not self.training_needs:
            frappe.throw(
                _("Please document at least one training need before moving to Plan Preparation."),
                title=_("Training Needs Missing"),
            )

    def _ensure_plan_items_present(self) -> None:
        if not self.monthly_plan:
            frappe.throw(
                _("Add at least one monthly training plan item before plan finalization."),
                title=_("Training Plan Missing"),
            )

        missing_dates = [
            plan.session_title or _("Unnamed Session")
            for plan in self.monthly_plan
            if not plan.planned_date
        ]
        if missing_dates:
            frappe.throw(
                _(
                    "Provide planned dates for the following sessions before finalizing the plan: {0}."
                ).format(", ".join(missing_dates)),
                title=_("Plan Dates Required"),
            )

    def _ensure_resources_approved(self) -> None:
        pending_resources = [
            plan.session_title or _("Unnamed Session")
            for plan in self.monthly_plan or []
            if plan.approval_status != "Approved" or not plan.trainer
        ]

        if pending_resources:
            frappe.throw(
                _(
                    "Resource identification and approval are pending for sessions: {0}."
                ).format(", ".join(pending_resources)),
                title=_("Training Resources Pending"),
            )

    def _ensure_participant_communication(self) -> None:
        if not self.communication_date:
            frappe.throw(
                _("Set the communication date before moving to the Communication step."),
                title=_("Communication Date Missing"),
            )

        if not self.participants:
            frappe.throw(
                _("Add at least one participant before completing the communication step."),
                title=_("Participants Not Added"),
            )

        confirmed = [
            participant
            for participant in self.participants
            if participant.invitation_status in {"Confirmed", "Invited"}
        ]
        if not confirmed:
            frappe.throw(
                _("Ensure at least one participant has been invited or confirmed."),
                title=_("Participant Invitations Pending"),
            )

    def _ensure_execution_marked(self) -> None:
        conducted_sessions = [plan for plan in self.monthly_plan or [] if plan.status == "Conducted"]
        if not conducted_sessions:
            frappe.throw(
                _("Mark at least one session as Conducted before moving to Execution."),
                title=_("Execution Pending"),
            )

        missing_details = [
            plan.session_title or _("Unnamed Session")
            for plan in conducted_sessions
            if not plan.actual_date or not plan.actual_duration_hours
        ]
        if missing_details:
            frappe.throw(
                _(
                    "Provide actual date and duration for conducted sessions: {0}."
                ).format(", ".join(missing_details)),
                title=_("Execution Details Incomplete"),
            )

    def _ensure_feedback_completed(self) -> None:
        if not self.feedback_deadline:
            frappe.throw(
                _("Set a feedback deadline before completing the feedback step."),
                title=_("Feedback Deadline Missing"),
            )

        pending_feedback = [
            participant.employee_name or participant.employee or _("Participant")
            for participant in self.participants or []
            if participant.attendance_status == "Present" and participant.feedback_status != "Submitted"
        ]

        if pending_feedback:
            frappe.throw(
                _(
                    "Feedback is pending for the following participants: {0}."
                ).format(", ".join(pending_feedback)),
                title=_("Feedback Pending"),
            )

    def _ensure_effectiveness_evaluated(self, *, final_check: bool = False) -> None:
        if not self.effectiveness_review_deadline:
            frappe.throw(
                _("Set the effectiveness review deadline before progressing."),
                title=_("Effectiveness Review Deadline Missing"),
            )

        if not self.effectiveness_evaluations:
            frappe.throw(
                _("Add at least one effectiveness evaluation entry."),
                title=_("Effectiveness Evaluations Missing"),
            )

        incomplete = [
            evaluation.participant or _("Participant")
            for evaluation in self.effectiveness_evaluations
            if evaluation.status != "Completed"
        ]

        if incomplete:
            frappe.throw(
                _(
                    "Effectiveness evaluations are pending for: {0}."
                ).format(", ".join(incomplete)),
                title=_("Effectiveness Pending"),
            )

        if final_check:
            missing_scores = [
                evaluation.participant or _("Participant")
                for evaluation in self.effectiveness_evaluations
                if evaluation.effectiveness_score in (None, "")
            ]
            if missing_scores:
                frappe.throw(
                    _(
                        "Provide effectiveness scores for: {0}."
                    ).format(", ".join(missing_scores)),
                    title=_("Effectiveness Scores Missing"),
                )

    def _ensure_mis_ready(self) -> None:
        self._ensure_effectiveness_evaluated()
        if self.total_man_hours_actual == 0 and any(
            participant.attendance_status == "Present" for participant in self.participants or []
        ):
            frappe.throw(
                _("Actual man hours cannot be zero when attendance has been marked."),
                title=_("MIS Metrics Incomplete"),
            )

    def _get_target_state(self) -> str:
        return self.workflow_state or TRAINING_FLOW_SEQUENCE[0]

    def _get_previous_state(self) -> Optional[str]:
        if self.is_new():
            return None
        try:
            return self.get_db_value("workflow_state")  # type: ignore[return-value]
        except Exception:
            return None

