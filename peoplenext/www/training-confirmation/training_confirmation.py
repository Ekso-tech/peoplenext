# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import hashlib
import hmac


def get_context(context):
	context.no_cache = 1
	
	# Initialize default values to prevent undefined errors
	context.error = None
	context.training_event = None
	context.employee = None
	context.token = None
	context.employee_name = None
	context.confirmation_status = None
	context.event_details = {}
	context.date_info = None
	context.auto_confirm = None
	
	from urllib.parse import unquote
	
	training_event = frappe.form_dict.get("training_event")
	employee = frappe.form_dict.get("employee")
	token = frappe.form_dict.get("token")
	
	# Clean and decode token (in case it's URL encoded)
	if token:
		token = unquote(str(token)).strip()
	
	if not training_event or not employee or not token:
		context.error = _("Invalid confirmation link. Please contact HR department.")
		return
	
	# Verify token
	expected_token = generate_confirmation_token(training_event, employee)
	if not hmac.compare_digest(token, expected_token):
		# Log for debugging
		frappe.log_error(
			f"Token validation failed on page load for training_event={training_event}, employee={employee}. "
			f"Token length: {len(token) if token else 0}, Expected length: {len(expected_token)}",
			"Training Confirmation Page Token Validation"
		)
		context.error = _("Invalid or expired confirmation link. Please contact HR department.")
		return
	
	# Get training event details
	try:
		event = frappe.get_doc("Training Event", training_event)
		context.training_event = training_event
		context.employee = employee
		context.token = token
		
		# Get participant confirmation status first (participant has employee_name)
		participant = None
		for p in event.participants:
			if p.employee == employee:
				participant = p
				break
		
		if not participant:
			context.error = _("You are not registered as a participant for this training event.")
			return
		
		# Get employee name from participant record first, then fallback to Employee doctype
		# The participant.employee_name might be None or empty if fetch_from didn't work
		context.employee_name = getattr(participant, 'employee_name', None)
		
		# If employee_name is None, empty, or just whitespace, try fallbacks
		if not context.employee_name or (isinstance(context.employee_name, str) and context.employee_name.strip() == ""):
			# Fallback: try to get from Employee doctype
			try:
				employee_doc = frappe.get_doc("Employee", employee)
				context.employee_name = employee_doc.employee_name or employee_doc.name or employee
			except (frappe.DoesNotExistError, Exception) as e:
				# If Employee doesn't exist or any error, use employee ID as fallback
				frappe.log_error(f"Could not fetch employee name for {employee}: {str(e)}", "Training Confirmation Employee Name")
				context.employee_name = employee
		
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

