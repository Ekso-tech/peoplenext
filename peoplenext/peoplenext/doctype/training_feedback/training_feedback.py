# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, getdate


class TrainingFeedback(Document):
	def validate(self):
		if self.overall_rating and self.feedback_status == "Pending":
			self.feedback_status = "Submitted"
			self.submitted_date = frappe.utils.today()
	
	def on_submit(self):
		"""Update training event with feedback data"""
		self.update_training_event_feedback()
	
	def update_training_event_feedback(self):
		"""Update feedback count and average rating in training event"""
		training_event = frappe.get_doc("Training Event", self.training_event)
		
		# Update participant feedback status
		for participant in training_event.participants:
			if participant.employee == self.employee:
				participant.feedback_submitted = 1
				break
		
		# Calculate average rating
		feedbacks = frappe.get_all(
			"Training Feedback",
			filters={"training_event": self.training_event, "feedback_status": "Submitted"},
			fields=["overall_rating"]
		)
		
		if feedbacks:
			total_rating = sum([f.overall_rating for f in feedbacks if f.overall_rating])
			training_event.feedback_count = len(feedbacks)
			training_event.average_rating = total_rating / len(feedbacks) if feedbacks else 0
		
		training_event.save(ignore_permissions=True)


@frappe.whitelist()
def send_feedback_reminders():
	"""Send reminders to employees who haven't submitted feedback"""
	# Get training events completed more than 2 days ago
	cutoff_date = add_days(frappe.utils.today(), -2)
	
	completed_events = frappe.get_all(
		"Training Event",
		filters={
			"status": "Completed",
			"training_date": ["<=", cutoff_date]
		},
		fields=["name", "training_topic", "training_date"]
	)
	
	reminder_count = 0
	
	for event in completed_events:
		# Get participants who haven't submitted feedback
		participants = frappe.db.sql("""
			SELECT 
				tee.employee, 
				tee.employee_name,
				e.prefered_email
			FROM `tabTraining Event Employee` tee
			LEFT JOIN `tabEmployee` e ON tee.employee = e.name
			WHERE 
				tee.parent = %s
				AND tee.attendance_status = 'Present'
				AND tee.feedback_submitted = 0
		""", event.name, as_dict=True)
		
		for participant in participants:
			# Check if feedback record exists
			existing_feedback = frappe.db.exists("Training Feedback", {
				"training_event": event.name,
				"employee": participant.employee,
				"feedback_status": "Pending"
			})
			
			if existing_feedback:
				feedback_doc = frappe.get_doc("Training Feedback", existing_feedback)
			else:
				# Create feedback record
				feedback_doc = frappe.get_doc({
					"doctype": "Training Feedback",
					"training_event": event.name,
					"employee": participant.employee,
					"feedback_status": "Pending"
				})
				feedback_doc.insert(ignore_permissions=True)
			
			# Send reminder email
			if participant.prefered_email:
				try:
					frappe.sendmail(
						recipients=[participant.prefered_email],
						subject=f"Reminder: Training Feedback Pending - {event.training_topic}",
						message=get_feedback_reminder_message(event, participant),
						reference_doctype="Training Feedback",
						reference_name=feedback_doc.name
					)
					
					feedback_doc.reminder_sent = 1
					feedback_doc.last_reminder_date = frappe.utils.today()
					feedback_doc.save(ignore_permissions=True)
					
					reminder_count += 1
				except Exception as e:
					frappe.log_error(f"Failed to send feedback reminder to {participant.employee}: {str(e)}")
	
	return {"reminders_sent": reminder_count}


def get_feedback_reminder_message(event, participant):
	"""Get feedback reminder email message"""
	from urllib.parse import quote
	# Generate feedback URL with training_event and employee parameters
	feedback_url = f"{frappe.utils.get_url()}/app/training-feedback/new?training_event={quote(str(event.name))}&employee={quote(str(participant.employee))}"
	
	message = f"""
	<p>Dear {participant.employee_name},</p>
	
	<p>This is a reminder to submit your feedback for the training program you attended:</p>
	
	<p><strong>Training Topic:</strong> {event.training_topic}<br>
	<strong>Date:</strong> {frappe.utils.formatdate(event.training_date)}</p>
	
	<p>Your feedback is valuable and will help us improve our training programs.</p>
	
	<p><a href="{feedback_url}">Click here to submit your feedback</a></p>
	
	<p>Regards,<br>
	HR Department</p>
	"""
	return message


@frappe.whitelist()
def escalate_pending_feedback():
	"""Escalate pending feedback to HOD after specific days"""
	# Get pending feedbacks older than 7 days
	cutoff_date = add_days(frappe.utils.today(), -7)
	
	pending_feedbacks = frappe.get_all(
		"Training Feedback",
		filters={
			"feedback_status": "Pending",
			"training_date": ["<=", cutoff_date],
			"escalated_to_hod": 0
		},
		fields=["name", "training_event", "training_topic", "employee", "employee_name", "department"]
	)
	
	escalation_count = 0
	
	for feedback in pending_feedbacks:
		# Get department HOD
		department = frappe.get_doc("Department", feedback.department) if feedback.department else None
		
		if department and department.get("leave_approvers"):
			hod_email = None
			for approver in department.leave_approvers:
				if approver.approver:
					hod_email = frappe.db.get_value("User", approver.approver, "email")
					break
			
			if hod_email:
				try:
					frappe.sendmail(
						recipients=[hod_email],
						subject=f"Escalation: Pending Training Feedback - {feedback.employee_name}",
						message=get_escalation_message(feedback),
						reference_doctype="Training Feedback",
						reference_name=feedback.name
					)
					
					# Update feedback record
					feedback_doc = frappe.get_doc("Training Feedback", feedback.name)
					feedback_doc.escalated_to_hod = 1
					feedback_doc.feedback_status = "Overdue"
					feedback_doc.save(ignore_permissions=True)
					
					escalation_count += 1
				except Exception as e:
					frappe.log_error(f"Failed to escalate feedback for {feedback.employee}: {str(e)}")
	
	return {"escalations_sent": escalation_count}


def get_escalation_message(feedback):
	"""Get escalation email message"""
	message = f"""
	<p>Dear HOD,</p>
	
	<p>This is to inform you that the following employee has not submitted training feedback:</p>
	
	<p><strong>Employee:</strong> {feedback.employee_name} ({feedback.employee})<br>
	<strong>Training Topic:</strong> {feedback.training_topic}<br>
	<strong>Training Event:</strong> {feedback.training_event}</p>
	
	<p>Please follow up with the employee to ensure timely feedback submission.</p>
	
	<p>Regards,<br>
	HR Department</p>
	"""
	return message


@frappe.whitelist()
def get_feedback_summary(training_event):
	"""Get feedback summary for a training event"""
	feedbacks = frappe.get_all(
		"Training Feedback",
		filters={"training_event": training_event, "feedback_status": "Submitted"},
		fields=[
			"overall_rating", "content_rating", "trainer_rating", 
			"materials_rating", "venue_rating", "duration_rating",
			"organization_rating", "applicability_rating",
			"will_recommend", "expectations_met"
		]
	)
	
	if not feedbacks:
		return None
	
	summary = {
		"total_feedbacks": len(feedbacks),
		"average_overall_rating": sum([f.overall_rating for f in feedbacks if f.overall_rating]) / len(feedbacks),
		"average_content_rating": sum([f.content_rating for f in feedbacks if f.content_rating]) / len([f for f in feedbacks if f.content_rating]),
		"average_trainer_rating": sum([f.trainer_rating for f in feedbacks if f.trainer_rating]) / len([f for f in feedbacks if f.trainer_rating]),
		"recommendation_percentage": (sum([1 for f in feedbacks if f.will_recommend]) / len(feedbacks)) * 100
	}
	
	return summary

