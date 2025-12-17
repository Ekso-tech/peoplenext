# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, getdate


class TrainingEffectiveness(Document):
	def validate(self):
		if self.manager_rating and self.evaluation_status == "Pending":
			self.evaluation_status = "Completed"
			self.evaluation_completed_date = frappe.utils.today()
			self.evaluated_by = frappe.session.user
	
	def on_submit(self):
		"""Update training event with effectiveness data"""
		self.update_training_event_effectiveness()
	
	def update_training_event_effectiveness(self):
		"""Update effectiveness status in training event participant table"""
		training_event = frappe.get_doc("Training Event", self.training_event)
		
		for participant in training_event.participants:
			if participant.employee == self.employee:
				participant.effectiveness_submitted = 1
				break
		
		training_event.save(ignore_permissions=True)


@frappe.whitelist()
def create_effectiveness_evaluations():
	"""Create effectiveness evaluation records for trainings completed 3 months ago"""
	# Get training events completed 3 months ago
	three_months_ago = add_months(frappe.utils.today(), -3)
	
	completed_events = frappe.get_all(
		"Training Event",
		filters={
			"status": "Completed",
			"training_date": three_months_ago
		},
		fields=["name", "training_topic", "training_date"]
	)
	
	created_count = 0
	
	for event in completed_events:
		# Get participants who attended
		participants = frappe.db.sql("""
			SELECT 
				tee.employee, 
				tee.employee_name,
				e.reports_to
			FROM `tabTraining Event Employee` tee
			LEFT JOIN `tabEmployee` e ON tee.employee = e.name
			WHERE 
				tee.parent = %s
				AND tee.attendance_status = 'Present'
		""", event.name, as_dict=True)
		
		for participant in participants:
			# Check if effectiveness record already exists
			existing = frappe.db.exists("Training Effectiveness", {
				"training_event": event.name,
				"employee": participant.employee
			})
			
			if not existing:
				# Create effectiveness evaluation record
				effectiveness = frappe.get_doc({
					"doctype": "Training Effectiveness",
					"training_event": event.name,
					"employee": participant.employee,
					"evaluation_date": frappe.utils.today(),
					"evaluation_status": "Pending"
				})
				effectiveness.insert(ignore_permissions=True)
				created_count += 1
	
	return {"evaluations_created": created_count}


@frappe.whitelist()
def send_effectiveness_reminders():
	"""Send reminders to managers for pending effectiveness evaluations"""
	# Get pending evaluations
	pending_evaluations = frappe.get_all(
		"Training Effectiveness",
		filters={
			"evaluation_status": ["in", ["Pending", "In Progress"]]
		},
		fields=[
			"name", "training_event", "training_topic", "employee", 
			"employee_name", "reporting_manager", "evaluation_date"
		]
	)
	
	reminder_count = 0
	
	for evaluation in pending_evaluations:
		if evaluation.reporting_manager:
			manager_email = frappe.db.get_value("Employee", evaluation.reporting_manager, "prefered_email")
			
			if manager_email:
				try:
					frappe.sendmail(
						recipients=[manager_email],
						subject=f"Reminder: Training Effectiveness Evaluation Pending - {evaluation.employee_name}",
						message=get_effectiveness_reminder_message(evaluation),
						reference_doctype="Training Effectiveness",
						reference_name=evaluation.name
					)
					
					# Update reminder status
					doc = frappe.get_doc("Training Effectiveness", evaluation.name)
					doc.reminder_sent = 1
					doc.last_reminder_date = frappe.utils.today()
					doc.save(ignore_permissions=True)
					
					reminder_count += 1
				except Exception as e:
					frappe.log_error(f"Failed to send effectiveness reminder for {evaluation.employee}: {str(e)}")
	
	return {"reminders_sent": reminder_count}


def get_effectiveness_reminder_message(evaluation):
	"""Get effectiveness reminder email message"""
	evaluation_url = frappe.utils.get_url() + f"/app/training-effectiveness/{evaluation.name}"
	
	message = f"""
	<p>Dear Manager,</p>
	
	<p>This is a reminder to complete the training effectiveness evaluation for your team member:</p>
	
	<p><strong>Employee:</strong> {evaluation.employee_name}<br>
	<strong>Training Topic:</strong> {evaluation.training_topic}<br>
	<strong>Training Event:</strong> {evaluation.training_event}<br>
	<strong>Evaluation Due Date:</strong> {frappe.utils.formatdate(evaluation.evaluation_date)}</p>
	
	<p>Please evaluate the effectiveness of the training based on the employee's performance and application of learned skills.</p>
	
	<p><a href="{evaluation_url}">Click here to complete the evaluation</a></p>
	
	<p>Regards,<br>
	HR Department</p>
	"""
	return message


@frappe.whitelist()
def escalate_pending_evaluations():
	"""Escalate overdue effectiveness evaluations"""
	# Get overdue evaluations (pending for more than 7 days after evaluation date)
	overdue_evaluations = frappe.db.sql("""
		SELECT 
			name, training_event, training_topic, employee, 
			employee_name, reporting_manager, evaluation_date
		FROM `tabTraining Effectiveness`
		WHERE 
			evaluation_status IN ('Pending', 'In Progress')
			AND evaluation_date < DATE_SUB(CURDATE(), INTERVAL 7 DAY)
			AND escalated = 0
	""", as_dict=True)
	
	escalation_count = 0
	
	for evaluation in overdue_evaluations:
		# Escalate to HR
		hr_users = frappe.get_all("User", filters={"role": "HR Manager"}, fields=["email"])
		
		for hr_user in hr_users:
			if hr_user.email:
				try:
					frappe.sendmail(
						recipients=[hr_user.email],
						subject=f"Escalation: Overdue Training Effectiveness Evaluation - {evaluation.employee_name}",
						message=get_effectiveness_escalation_message(evaluation),
						reference_doctype="Training Effectiveness",
						reference_name=evaluation.name
					)
				except Exception as e:
					frappe.log_error(f"Failed to escalate evaluation for {evaluation.employee}: {str(e)}")
		
		# Update evaluation status
		doc = frappe.get_doc("Training Effectiveness", evaluation.name)
		doc.escalated = 1
		doc.escalation_date = frappe.utils.today()
		doc.evaluation_status = "Overdue"
		doc.save(ignore_permissions=True)
		
		escalation_count += 1
	
	return {"escalations_sent": escalation_count}


def get_effectiveness_escalation_message(evaluation):
	"""Get effectiveness escalation email message"""
	evaluation_url = frappe.utils.get_url() + f"/app/training-effectiveness/{evaluation.name}"
	
	message = f"""
	<p>Dear HR Manager,</p>
	
	<p>The following training effectiveness evaluation is overdue:</p>
	
	<p><strong>Employee:</strong> {evaluation.employee_name}<br>
	<strong>Training Topic:</strong> {evaluation.training_topic}<br>
	<strong>Training Event:</strong> {evaluation.training_event}<br>
	<strong>Evaluation Due Date:</strong> {frappe.utils.formatdate(evaluation.evaluation_date)}<br>
	<strong>Manager:</strong> {evaluation.reporting_manager}</p>
	
	<p>Please follow up to ensure timely completion of the effectiveness evaluation.</p>
	
	<p><a href="{evaluation_url}">View Evaluation</a></p>
	
	<p>Regards,<br>
	Training Management System</p>
	"""
	return message


@frappe.whitelist()
def get_effectiveness_summary(training_event):
	"""Get effectiveness summary for a training event"""
	evaluations = frappe.get_all(
		"Training Effectiveness",
		filters={"training_event": training_event, "evaluation_status": "Completed"},
		fields=[
			"knowledge_retention", "skills_application", "performance_improvement",
			"behavioral_change", "impact_on_work", "productivity_increase",
			"quality_improvement", "confidence_level", "manager_rating"
		]
	)
	
	if not evaluations:
		return None
	
	summary = {
		"total_evaluations": len(evaluations),
		"average_knowledge_retention": sum([e.knowledge_retention for e in evaluations if e.knowledge_retention]) / len([e for e in evaluations if e.knowledge_retention]),
		"average_skills_application": sum([e.skills_application for e in evaluations if e.skills_application]) / len([e for e in evaluations if e.skills_application]),
		"average_performance_improvement": sum([e.performance_improvement for e in evaluations if e.performance_improvement]) / len([e for e in evaluations if e.performance_improvement]),
		"average_manager_rating": sum([e.manager_rating for e in evaluations if e.manager_rating]) / len([e for e in evaluations if e.manager_rating])
	}
	
	return summary

