# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import hashlib
import hmac


def get_context(context):
	context.no_cache = 1
	
	training_event = frappe.form_dict.get("training_event")
	employee = frappe.form_dict.get("employee")
	token = frappe.form_dict.get("token")
	
	if not training_event or not employee or not token:
		context.error = _("Invalid confirmation link. Please contact HR department.")
		return
	
	# Verify token
	expected_token = generate_confirmation_token(training_event, employee)
	if not hmac.compare_digest(token, expected_token):
		context.error = _("Invalid or expired confirmation link. Please contact HR department.")
		return
	
	# Get training event details
	try:
		event = frappe.get_doc("Training Event", training_event)
		context.training_event = training_event
		context.employee = employee
		context.token = token
		
		# Get employee details
		employee_doc = frappe.get_doc("Employee", employee)
		context.employee_name = employee_doc.employee_name
		
		# Get participant confirmation status
		participant = None
		for p in event.participants:
			if p.employee == employee:
				participant = p
				break
		
		if not participant:
			context.error = _("You are not registered as a participant for this training event.")
			return
		
		context.confirmation_status = participant.confirmation_status
		context.event_details = {
			"name": event.name,
			"training_topic": event.training_topic,
			"training_date": event.training_date,
			"training_to_date": event.training_to_date,
			"training_time_from": event.training_time_from,
			"training_time_to": event.training_time_to,
			"duration_hours": event.duration_hours,
			"venue": event.venue,
			"trainer_name": event.trainer_name,
			"online_meeting_link": event.online_meeting_link
		}
		
		# Format date range
		if event.training_to_date and event.training_to_date != event.training_date:
			context.date_info = f"{frappe.utils.formatdate(event.training_date)} to {frappe.utils.formatdate(event.training_to_date)}"
		else:
			context.date_info = frappe.utils.formatdate(event.training_date)
		
		# Check if status is provided in URL (for direct confirm/decline links)
		status_from_url = frappe.form_dict.get("status")
		if status_from_url in ["Confirmed", "Declined"]:
			context.auto_confirm = status_from_url
		
	except frappe.DoesNotExistError:
		context.error = _("Training event not found.")
	except Exception as e:
		frappe.log_error(f"Error in training confirmation page: {str(e)}")
		context.error = _("An error occurred. Please contact HR department.")


def generate_confirmation_token(training_event, employee):
	"""Generate a secure token for training confirmation (same as in training_event.py)"""
	secret = frappe.conf.get("training_confirmation_secret") or "training_confirmation_secret_key"
	message = f"{training_event}:{employee}"
	token = hmac.new(
		secret.encode('utf-8'),
		message.encode('utf-8'),
		hashlib.sha256
	).hexdigest()
	return token


# The update_training_confirmation method is in training_event.py

