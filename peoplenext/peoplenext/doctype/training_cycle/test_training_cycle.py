# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, today


class TestTrainingCycle(FrappeTestCase):
    def setUp(self) -> None:
        self.start_date = today()
        self.end_date = add_days(self.start_date, 30)

    def test_training_flow_validations_and_aggregates(self) -> None:
        cycle = frappe.get_doc(
            {
                "doctype": "Training Cycle",
                "title": "Test Training Cycle",
                "period_start_date": self.start_date,
                "period_end_date": self.end_date,
            }
        ).insert()

        # Step 1 -> Step 2 requires training needs
        cycle.workflow_state = "Plan Preparation"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        cycle.append(
            "training_needs",
            {
                "training_topic": "Problem Solving",
                "source": "HOD",
                "priority": "High",
            },
        )
        cycle.save()

        cycle.workflow_state = "Plan Preparation"
        cycle.save()

        # Step 2 -> Step 3 requires monthly plan entries with dates
        cycle.workflow_state = "Plan Finalization"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        plan = cycle.append(
            "monthly_plan",
            {
                "session_title": "Problem Solving Workshop",
                "training_topic": "Problem Solving",
                "planned_date": add_days(self.start_date, 5),
                "planned_duration_hours": 4,
                "expected_participants": 10,
            },
        )
        cycle.save()

        cycle.workflow_state = "Plan Finalization"
        cycle.save()

        # Step 3 -> Step 4 requires trainer identification and approval
        cycle.workflow_state = "Resource & Approval"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        plan = cycle.monthly_plan[0]
        plan.trainer = "Jane Trainer"
        plan.approval_status = "Approved"
        plan.approval_date = add_days(self.start_date, 2)
        cycle.save()

        cycle.workflow_state = "Resource & Approval"
        cycle.save()

        # Step 4 -> Step 5 requires communication details and participants
        cycle.workflow_state = "Communication"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        plan = cycle.monthly_plan[0]
        cycle.communication_date = add_days(self.start_date, 3)
        participant = cycle.append(
            "participants",
            {
                "employee_name": "John Learner",
                "training_session": "Problem Solving Workshop",
                "invitation_status": "Confirmed",
            },
        )
        cycle.save()

        cycle.workflow_state = "Communication"
        cycle.save()

        # Step 5 -> Step 6 requires execution details and attendance
        cycle.workflow_state = "Execution"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        plan = cycle.monthly_plan[0]
        participant = cycle.participants[0]
        plan.status = "Conducted"
        plan.actual_date = add_days(self.start_date, 6)
        plan.actual_duration_hours = 4
        cycle.execution_completion_date = add_days(self.start_date, 6)
        cycle.execution_summary = "Training delivered successfully."
        participant.attendance_status = "Present"
        participant.attendance_date = add_days(self.start_date, 6)
        participant.attended_hours = 4
        cycle.save()

        cycle.workflow_state = "Execution"
        cycle.save()

        # Step 6 -> Step 7 requires feedback submissions
        cycle.workflow_state = "Feedback"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        participant = cycle.participants[0]
        cycle.feedback_deadline = add_days(self.start_date, 10)
        participant.feedback_status = "Submitted"
        participant.feedback_score = 4.5
        participant.feedback_comments = "Engaging session"
        cycle.save()

        cycle.workflow_state = "Feedback"
        cycle.save()

        # Step 7 -> Step 8 requires effectiveness evaluations
        cycle.workflow_state = "Effectiveness Evaluation"
        with self.assertRaises(frappe.ValidationError):
            cycle.save()
        cycle.reload()

        plan = cycle.monthly_plan[0]
        cycle.effectiveness_review_deadline = add_days(self.start_date, 90)
        cycle.append(
            "effectiveness_evaluations",
            {
                "training_session": "Problem Solving Workshop",
                "status": "Completed",
                "effectiveness_score": 4,
                "remarks": "Employee applied techniques on project",
            },
        )
        cycle.save()

        cycle.workflow_state = "Effectiveness Evaluation"
        cycle.save()

        # Step 8 -> Step 9 (MIS Generation) should succeed with computed metrics
        cycle.workflow_state = "MIS Generation"
        cycle.save()

        cycle.submit()

        cycle.reload()
        self.assertEqual(cycle.planned_sessions, 1)
        self.assertEqual(cycle.conducted_sessions, 1)
        self.assertEqual(cycle.total_participants, 1)
        self.assertAlmostEqual(cycle.total_man_hours_planned, 4.0)
        self.assertAlmostEqual(cycle.total_man_hours_actual, 4.0)
        self.assertAlmostEqual(cycle.average_feedback_score, 4.5)
        self.assertAlmostEqual(cycle.average_effectiveness_score, 4.0)
        self.assertAlmostEqual(cycle.need_fulfillment_percentage, 100.0)
        self.assertIsNotNone(cycle.mis_generated_on)

