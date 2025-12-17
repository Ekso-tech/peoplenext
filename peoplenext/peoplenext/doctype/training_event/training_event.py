# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, get_datetime, add_months
import hashlib
import hmac


class TrainingEvent(Document):
	def validate(self):
		self.validate_dates()
		self.calculate_duration()
		self.calculate_totals()
		self.validate_approvals()
		self.calculate_costs()
	
	def validate_dates(self):
		"""Validate training dates"""
		if self.training_date and self.training_to_date:
			if self.training_date > self.training_to_date:
				frappe.throw(_("Training From Date cannot be greater than Training To Date"))
	
	def calculate_duration(self):
		"""Calculate total duration: (time difference) × (number of days between dates)"""
		if self.training_time_from and self.training_time_to and self.training_date:
			# Calculate time difference in hours for a single day
			from_time = get_datetime(f"{self.training_date} {self.training_time_from}")
			to_time = get_datetime(f"{self.training_date} {self.training_time_to}")
			daily_duration = (to_time - from_time).total_seconds() / 3600
			
			# Calculate number of days
			if self.training_to_date:
				# Multi-day training
				from_date = frappe.utils.getdate(self.training_date)
				to_date = frappe.utils.getdate(self.training_to_date)
				number_of_days = (to_date - from_date).days + 1  # +1 to include both start and end date
			else:
				# Single day training
				number_of_days = 1
			
			# Total duration = daily duration × number of days
			self.duration_hours = daily_duration * number_of_days
	
	def calculate_totals(self):
		"""Calculate participant totals from Training Attendance records"""
		self.total_participants = len(self.participants)
		
		# Get attendance totals from Training Attendance records
		if self.name:
			# Get all attendance records for this event
			attendance_records = frappe.get_all(
				"Training Attendance",
				filters={"training_event": self.name},
				fields=["employee", "attendance_status"]
			)
			
			# Count unique employees who attended
			present_employees = set()
			absent_employees = set()
			
			for record in attendance_records:
				if record.attendance_status == "Present":
					present_employees.add(record.employee)
				elif record.attendance_status == "Absent":
					absent_employees.add(record.employee)
			
			self.total_present = len(present_employees)
			self.total_absent = len(absent_employees)
		else:
			# For new records, set defaults
			self.total_present = 0
			self.total_absent = 0
		
		if self.total_participants > 0:
			self.attendance_percentage = (self.total_present / self.total_participants) * 100
	
	def calculate_costs(self):
		"""Calculate total cost"""
		self.total_cost = (
			flt(self.trainer_cost) + 
			flt(self.material_cost) + 
			flt(self.travel_cost) + 
			flt(self.accommodation_cost) + 
			flt(self.food_cost) + 
			flt(self.other_cost)
		)
	
	def validate_approvals(self):
		"""Validate approval workflow"""
		if self.hr_approval and not self.hr_approved_by:
			self.hr_approved_by = frappe.session.user
			self.hr_approval_date = frappe.utils.today()
		
		if self.wtd_approval and not self.wtd_approved_by:
			self.wtd_approved_by = frappe.session.user
			self.wtd_approval_date = frappe.utils.today()
		
		if self.vpca_approval and not self.vpca_approved_by:
			self.vpca_approved_by = frappe.session.user
			self.vpca_approval_date = frappe.utils.today()
	
	def on_submit(self):
		"""Actions on submit"""
		# Create attendance records if not exists
		self.create_attendance_records()
		
		# Update status of linked training needs to "Planned"
		self.update_training_needs_status("Planned")
		
		# Send communication to participants
		if self.status == "Scheduled":
			self.send_training_communication()
			self.status = "Communicated"
			self.save()
	
	def update_training_needs_status(self, status):
		"""Update status of all linked training needs (including consolidated)"""
		need_ids = self.get_all_linked_training_needs()
		
		for need_id in need_ids:
			try:
				need = frappe.get_doc("Training Need", need_id)
				need.status = status
				need.save(ignore_permissions=True)
			except frappe.DoesNotExistError:
				pass  # Skip if need doesn't exist
	
	def get_all_linked_training_needs(self):
		"""Get all training need IDs linked to this event (including consolidated)"""
		need_ids = []
		
		# Get consolidated needs if exists
		if self.consolidated_training_needs:
			need_ids = [n.strip() for n in self.consolidated_training_needs.split(",") if n.strip()]
		# Otherwise get primary need
		elif self.training_need:
			need_ids = [self.training_need]
		
		return need_ids
	
	def create_attendance_records(self):
		"""Create attendance records for all training dates (if not exists)"""
		# Get all dates for the training
		from_date = frappe.utils.getdate(self.training_date)
		to_date = frappe.utils.getdate(self.training_to_date) if self.training_to_date else from_date
		
		current_date = from_date
		while current_date <= to_date:
			for participant in self.participants:
				# Check if attendance record exists for this date
				if not frappe.db.exists("Training Attendance", {
					"training_event": self.name,
					"employee": participant.employee,
					"training_date": current_date
				}):
					attendance = frappe.get_doc({
						"doctype": "Training Attendance",
						"training_event": self.name,
						"training_topic": self.training_topic,
						"training_date": current_date,
						"employee": participant.employee,
						"employee_name": participant.employee_name,
						"department": participant.department,
						"attendance_status": "Not Marked",
						"marked_by": frappe.session.user,
						"marked_date": frappe.utils.today()
					})
					attendance.insert(ignore_permissions=True)
			
			current_date = frappe.utils.add_days(current_date, 1)
	
	def send_training_communication(self):
		"""Send email communication to participants"""
		for participant in self.participants:
			if participant.employee:
				employee_email = frappe.db.get_value("Employee", participant.employee, "prefered_email")
				if employee_email:
					try:
						frappe.sendmail(
							recipients=[employee_email],
							subject=f"Training Invitation: {self.training_topic}",
							message=self.get_training_invitation_message(participant),
							reference_doctype=self.doctype,
							reference_name=self.name
						)
					except Exception as e:
						frappe.log_error(f"Failed to send training invitation to {participant.employee}: {str(e)}")
	
	def get_training_invitation_message(self, participant):
		"""Get training invitation email message"""
		# Format date range
		if self.training_to_date and self.training_to_date != self.training_date:
			date_info = f"{frappe.utils.formatdate(self.training_date)} to {frappe.utils.formatdate(self.training_to_date)}"
		else:
			date_info = frappe.utils.formatdate(self.training_date)
		
		# Generate confirmation links
		confirm_link = self.get_confirmation_link(participant.employee, "Confirmed")
		decline_link = self.get_confirmation_link(participant.employee, "Declined")
		
		message = f"""
		<p>Dear {participant.employee_name},</p>
		
		<p>You have been nominated for the following training:</p>
		
		<p><strong>Training Topic:</strong> {self.training_topic}<br>
		<strong>Date:</strong> {date_info}<br>
		<strong>Time:</strong> {self.training_time_from} to {self.training_time_to}<br>
		<strong>Duration:</strong> {self.duration_hours} hours<br>
		<strong>Venue:</strong> {self.venue or 'TBD'}<br>
		{f'<strong>Online Link:</strong> <a href="{self.online_meeting_link}">{self.online_meeting_link}</a><br>' if self.online_meeting_link else ''}
		<strong>Trainer:</strong> {self.trainer_name}</p>
		
		<p><strong>Please confirm your participation by clicking one of the links below:</strong></p>
		
		<div style="text-align: center; margin: 20px 0;">
			<a href="{confirm_link}" style="background-color: #28a745; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 5px;">
				✓ Confirm Attendance
			</a>
			<a href="{decline_link}" style="background-color: #dc3545; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 5px;">
				✗ Decline
			</a>
		</div>
		
		<p><small>Or visit: <a href="{self.get_confirmation_link(participant.employee, None)}">Training Confirmation Page</a></small></p>
		
		<p>Regards,<br>
		HR Department</p>
		"""
		return message
	
	def generate_confirmation_token(self, employee):
		"""Generate a secure token for training confirmation"""
		secret = frappe.conf.get("training_confirmation_secret") or "training_confirmation_secret_key"
		message = f"{self.name}:{employee}"
		token = hmac.new(
			secret.encode('utf-8'),
			message.encode('utf-8'),
			hashlib.sha256
		).hexdigest()
		return token
	
	def get_confirmation_link(self, employee, status=None):
		"""Get confirmation link for participant"""
		from urllib.parse import quote
		token = self.generate_confirmation_token(employee)
		base_url = frappe.utils.get_url()
		# Properly URL-encode parameters to avoid double encoding issues
		link = f"{base_url}/training-confirmation?training_event={quote(str(self.name))}&employee={quote(str(employee))}&token={quote(str(token))}"
		if status:
			# For quick action links, include status to auto-confirm
			link += f"&status={quote(str(status))}"
		return link


@frappe.whitelist()
def approve_training_event(docname, approval_type):
	"""Approve training event - HR, WTD, or VPCA approval"""
	doc = frappe.get_doc("Training Event", docname)
	
	if approval_type == "hr":
		doc.hr_approval = 1
		doc.hr_approved_by = frappe.session.user
		doc.hr_approval_date = frappe.utils.today()
	elif approval_type == "wtd":
		if not doc.hr_approval:
			frappe.throw(_("HR approval is required before WTD approval"))
		doc.wtd_approval = 1
		doc.wtd_approved_by = frappe.session.user
		doc.wtd_approval_date = frappe.utils.today()
	elif approval_type == "vpca":
		if not doc.hr_approval or not doc.wtd_approval:
			frappe.throw(_("HR and WTD approvals are required before VPCA approval"))
		doc.vpca_approval = 1
		doc.vpca_approved_by = frappe.session.user
		doc.vpca_approval_date = frappe.utils.today()
	
	doc.save()
	frappe.msgprint(_("Training event approved successfully"))
	return doc


@frappe.whitelist()
def get_attendance_summary_by_date(docname):
	"""Get attendance summary grouped by date"""
	doc = frappe.get_doc("Training Event", docname)
	
	# Get all dates
	from_date = frappe.utils.getdate(doc.training_date)
	to_date = frappe.utils.getdate(doc.training_to_date) if doc.training_to_date else from_date
	
	summary = []
	current_date = from_date
	
	while current_date <= to_date:
		# Get attendance for this date
		attendance_records = frappe.get_all(
			"Training Attendance",
			filters={
				"training_event": doc.name,
				"training_date": current_date
			},
			fields=["employee", "attendance_status"]
		)
		
		present = sum([1 for r in attendance_records if r.attendance_status == "Present"])
		absent = sum([1 for r in attendance_records if r.attendance_status == "Absent"])
		not_marked = sum([1 for r in attendance_records if r.attendance_status == "Not Marked"])
		total = len(attendance_records)
		
		summary.append({
			"date": frappe.utils.formatdate(current_date),
			"date_obj": current_date.strftime("%Y-%m-%d"),
			"total": total,
			"present": present,
			"absent": absent,
			"not_marked": not_marked,
			"attendance_percentage": (present / total * 100) if total > 0 else 0
		})
		
		current_date = frappe.utils.add_days(current_date, 1)
	
	return summary


@frappe.whitelist()
def complete_training(docname):
	"""Mark training as completed"""
	doc = frappe.get_doc("Training Event", docname)
	doc.status = "Completed"
	doc.conducted_by = frappe.session.user
	doc.conducted_date = frappe.utils.today()
	doc.save()
	
	# Update status of all linked training needs to "Completed"
	doc.update_training_needs_status("Completed")
	
	# Send feedback request to participants
	send_feedback_requests(doc)
	
	# Schedule effectiveness evaluation after 3 months
	schedule_effectiveness_evaluation(doc)
	
	frappe.msgprint(_("Training marked as completed. Feedback requests sent to participants."))
	return doc


def send_feedback_requests(training_event):
	"""Send feedback request emails to participants who attended"""
	# Get all employees who were present (at least once)
	present_employees = frappe.db.sql("""
		SELECT DISTINCT employee, employee_name
		FROM `tabTraining Attendance`
		WHERE training_event = %s
		AND attendance_status = 'Present'
	""", training_event.name, as_dict=True)
	
	for emp in present_employees:
		employee_email = frappe.db.get_value("Employee", emp.employee, "prefered_email")
		if employee_email:
			try:
				frappe.sendmail(
					recipients=[employee_email],
					subject=f"Training Feedback Request: {training_event.training_topic}",
					message=get_feedback_request_message(training_event, emp),
					reference_doctype="Training Event",
					reference_name=training_event.name
				)
			except Exception as e:
				frappe.log_error(f"Failed to send feedback request to {emp.employee}: {str(e)}")


def get_feedback_request_message(training_event, participant):
	"""Get feedback request email message"""
	from urllib.parse import quote
	# Generate feedback URL with training_event and employee parameters
	feedback_url = f"{frappe.utils.get_url()}/app/training-feedback/new?training_event={quote(str(training_event.name))}&employee={quote(str(participant.employee))}"
	
	message = f"""
	<p>Dear {participant.employee_name},</p>
	
	<p>Thank you for attending the training on "{training_event.training_topic}".</p>
	
	<p>We would appreciate your feedback to help us improve future training programs.</p>
	
	<p><a href="{feedback_url}">Click here to submit your feedback</a></p>
	
	<p>Regards,<br>
	HR Department</p>
	"""
	return message


def schedule_effectiveness_evaluation(training_event):
	"""Schedule effectiveness evaluation after 3 months"""
	evaluation_date = add_months(training_event.training_date, 3)
	
	# This would typically create a scheduled task or notification
	# For now, we'll just log it
	frappe.log_error(
		f"Effectiveness evaluation scheduled for {evaluation_date} for training event {training_event.name}",
		"Training Effectiveness Schedule"
	)


@frappe.whitelist()
def create_effectiveness_for_event(docname):
	"""Manually create effectiveness evaluation records for a specific training event"""
	doc = frappe.get_doc("Training Event", docname)
	
	if doc.status != "Completed":
		frappe.throw(_("Training Event must be completed before creating effectiveness evaluations."))
	
	# Get participants who attended - check attendance from Training Attendance doctype
	# An employee is considered "Present" if they have at least one "Present" attendance record
	participants = frappe.db.sql("""
		SELECT DISTINCT
			tee.employee, 
			tee.employee_name,
			e.reports_to
		FROM `tabTraining Event Employee` tee
		LEFT JOIN `tabEmployee` e ON tee.employee = e.name
		INNER JOIN `tabTraining Attendance` ta ON ta.training_event = %s AND ta.employee = tee.employee
		WHERE 
			tee.parent = %s
			AND ta.attendance_status = 'Present'
	""", (doc.name, doc.name), as_dict=True)
	
	if not participants:
		frappe.throw(_("No participants with 'Present' attendance status found in Training Attendance records for this training event."))
	
	created_count = 0
	skipped_count = 0
	emails_sent = 0
	emails_failed = 0
	
	for participant in participants:
		# Check if effectiveness record already exists
		existing = frappe.db.exists("Training Effectiveness", {
			"training_event": doc.name,
			"employee": participant.employee
		})
		
		if not existing:
			# Create effectiveness evaluation record
			effectiveness = frappe.get_doc({
				"doctype": "Training Effectiveness",
				"training_event": doc.name,
				"employee": participant.employee,
				"evaluation_date": frappe.utils.today(),
				"evaluation_status": "Pending"
			})
			effectiveness.insert(ignore_permissions=True)
			# Reload to get fetch_from fields like reporting_manager
			effectiveness.reload()
			created_count += 1
			
			# Send email to reporting manager
			# Use reporting_manager from effectiveness doc (auto-populated from employee.reports_to)
			# or fallback to participant.reports_to from query
			reporting_manager = effectiveness.reporting_manager or participant.reports_to
			
			if reporting_manager:
				try:
					# Get reporting manager details
					manager = frappe.get_doc("Employee", reporting_manager)
					manager_email = manager.prefered_email or manager.personal_email
					
					if manager_email:
						# Get training topic for email
						training_topic = doc.training_topic or doc.name
						
						# Create email message
						evaluation_url = frappe.utils.get_url() + f"/app/training-effectiveness/{effectiveness.name}"
						
						subject = _("Training Effectiveness Evaluation Required - {0}").format(participant.employee_name)
						message = get_effectiveness_email_message(
							participant.employee_name,
							training_topic,
							doc.name,
							doc.training_date,
							evaluation_url
						)
						
						# Send email
						frappe.sendmail(
							recipients=[manager_email],
							subject=subject,
							message=message,
							reference_doctype="Training Effectiveness",
							reference_name=effectiveness.name
						)
						emails_sent += 1
					else:
						frappe.log_error(
							f"No email found for reporting manager {reporting_manager} of employee {participant.employee}",
							"Training Effectiveness - Email Error"
						)
						emails_failed += 1
				except Exception as e:
					frappe.log_error(
						f"Failed to send effectiveness email for {participant.employee} (Manager: {reporting_manager}): {str(e)}",
						"Training Effectiveness - Email Error"
					)
					emails_failed += 1
		else:
			skipped_count += 1
	
	message = _("Effectiveness evaluations created: {0}").format(created_count)
	if skipped_count > 0:
		message += _(". Skipped: {0} (already exist)").format(skipped_count)
	if emails_sent > 0:
		message += _(". Emails sent to managers: {0}").format(emails_sent)
	if emails_failed > 0:
		message += _(". Email failures: {0}").format(emails_failed)
	
	frappe.msgprint(message)
	
	return {
		"evaluations_created": created_count,
		"evaluations_skipped": skipped_count,
		"emails_sent": emails_sent,
		"emails_failed": emails_failed,
		"total_participants": len(participants)
	}


def get_effectiveness_email_message(employee_name, training_topic, training_event, training_date, evaluation_url):
	"""Get email message for training effectiveness evaluation request"""
	message = f"""
	<p>Dear Manager,</p>
	
	<p>You are requested to evaluate the training effectiveness for your team member:</p>
	
	<p><strong>Employee:</strong> {employee_name}<br>
	<strong>Training Topic:</strong> {training_topic}<br>
	<strong>Training Event:</strong> {training_event}<br>
	<strong>Training Date:</strong> {frappe.utils.formatdate(training_date) if training_date else 'N/A'}<br>
	<strong>Evaluation Date:</strong> {frappe.utils.formatdate(frappe.utils.today())}</p>
	
	<p>Please evaluate the effectiveness of the training based on the employee's performance and application of learned skills since the training was completed.</p>
	
	<p><strong><a href="{evaluation_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 10px 0;">Click here to complete the evaluation</a></strong></p>
	
	<p>Or copy and paste this link into your browser:<br>
	<small>{evaluation_url}</small></p>
	
	<p>Please complete the evaluation at your earliest convenience.</p>
	
	<p>Regards,<br>
	HR Department</p>
	"""
	return message


@frappe.whitelist()
def get_pending_feedback_participants(docname):
	"""Get list of participants who haven't submitted feedback"""
	doc = frappe.get_doc("Training Event", docname)
	
	# Get employees who were present
	present_employees = frappe.db.sql("""
		SELECT DISTINCT ta.employee, ta.employee_name, ta.department
		FROM `tabTraining Attendance` ta
		LEFT JOIN `tabTraining Event Employee` tee 
			ON tee.parent = %s AND tee.employee = ta.employee
		WHERE ta.training_event = %s
		AND ta.attendance_status = 'Present'
		AND (tee.feedback_submitted = 0 OR tee.feedback_submitted IS NULL)
	""", (doc.name, doc.name), as_dict=True)
	
	return present_employees


@frappe.whitelist()
def get_consolidated_training_needs_info(docname):
	"""Get information about consolidated training needs for display"""
	doc = frappe.get_doc("Training Event", docname)
	
	if not doc.consolidated_training_needs:
		return None
	
	need_ids = doc.get_all_linked_training_needs()
	
	needs_info = []
	for need_id in need_ids:
		try:
			need = frappe.get_doc("Training Need", need_id)
			needs_info.append({
				"name": need.name,
				"employee": need.employee,
				"employee_name": need.employee_name,
				"department": need.department,
				"priority": need.priority,
				"status": need.status
			})
		except frappe.DoesNotExistError:
			pass
	
	return {
		"total_needs": len(need_ids),
		"needs": needs_info,
		"is_consolidated": True
	}


@frappe.whitelist(allow_guest=True)
def update_training_confirmation(training_event=None, employee=None, token=None, status=None):
	"""Update training confirmation status via secure link"""
	import hashlib
	import hmac
	from urllib.parse import unquote
	
	# Get parameters from form_dict if not provided (for direct API calls)
	if not training_event:
		training_event = frappe.form_dict.get("training_event")
	if not employee:
		employee = frappe.form_dict.get("employee")
	if not token:
		token = frappe.form_dict.get("token")
	if not status:
		status = frappe.form_dict.get("status")
	
	# Validate required parameters
	if not training_event or not employee:
		frappe.throw(_("Missing required parameters: training_event and employee are required."))
	
	if not status:
		frappe.throw(_("Missing required parameter: status is required."))
	
	# Decode training_event and employee parameters (they might be URL-encoded)
	# Handle '3D' which is URL-encoded '=' 
	training_event = str(training_event).strip()
	employee = str(employee).strip()
	
	# Remove leading '3D' if present (this happens when '=' at start gets encoded)
	if training_event.startswith('3D'):
		training_event = training_event[2:]
	if employee.startswith('3D'):
		employee = employee[2:]
	
	# Replace remaining '3D' with '=' (handles '=' encoded as '3D' in the middle)
	training_event = training_event.replace('3D', '=')
	employee = employee.replace('3D', '=')
	
	# Decode URL-encoded parameters
	for attempt in range(3):
		try:
			decoded_event = unquote(training_event)
			if decoded_event == training_event:
				break
			training_event = decoded_event
		except Exception:
			break
	
	for attempt in range(3):
		try:
			decoded_emp = unquote(employee)
			if decoded_emp == employee:
				break
			employee = decoded_emp
		except Exception:
			break
	
	training_event = training_event.strip()
	employee = employee.strip()
	
	# Fix malformed event names (e.g., TE-20=25-0041 should be TE-2025-0041)
	# This happens when '=' gets incorrectly placed during URL encoding/decoding
	if '=' in training_event and training_event.startswith('TE-'):
		# Try to fix pattern like TE-20=25-0041 -> TE-2025-0041
		import re
		match = re.match(r'TE-(\d{2})=(\d{2})-(\d+)', training_event)
		if match:
			year_part1, year_part2, seq = match.groups()
			training_event = f"TE-{year_part1}{year_part2}-{seq}"
	
	# Clean and decode token (in case it's URL encoded)
	if token:
		# Handle multiple levels of URL encoding
		token = str(token).strip()
		# Remove any HTML entities or extra whitespace
		token = token.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
		# Remove leading '3D' if present (URL-encoded '=' at start)
		# Tokens are hex strings (64 chars), they shouldn't start with '='
		if token.startswith('3D'):
			token = token[2:]
		# Replace remaining '3D' with '=' (3D is URL-encoded '=')
		# But tokens are hex, so '3D' in middle shouldn't exist - this is just safety
		token = token.replace('3D', '=')
		# Remove any leading '=' that might have been added (tokens are pure hex)
		if token.startswith('='):
			token = token[1:]
		# Try to decode multiple times in case of double encoding
		for attempt in range(5):  # Increased iterations for deeply encoded tokens
			try:
				decoded = unquote(token)
				if decoded == token:
					break
				token = decoded
			except Exception:
				break
		token = token.strip()
		# Extract only hex characters (0-9, a-f, A-F) - remove ALL other characters
		# This handles '=', '3D', spaces, newlines, etc.
		import re
		hex_chars = re.findall(r'[0-9a-fA-F]', token)
		token = ''.join(hex_chars)
		
		# Validate token is hex string of correct length (64 chars for SHA256)
		if len(token) != 64:
			# If token is longer, take first 64 chars
			if len(token) > 64:
				token = token[:64]
				frappe.log_error(
					f"Token was too long, truncated to 64. Original had {len(hex_chars)} hex chars",
					"Training Confirmation Token Length"
				)
			elif len(token) < 64:
				frappe.log_error(
					f"Token too short: got {len(token)}, expected 64. Extracted hex: {token[:30]}...",
					"Training Confirmation Token Length"
				)
				frappe.throw(_("Invalid token format. Please use the link provided in your email."))
	else:
		frappe.throw(_("Missing confirmation token. Please use the link provided in your email."))
	
	# Verify token
	secret = frappe.conf.get("training_confirmation_secret") or "training_confirmation_secret_key"
	message = f"{training_event}:{employee}"
	expected_token = hmac.new(
		secret.encode('utf-8'),
		message.encode('utf-8'),
		hashlib.sha256
	).hexdigest()
	
	# Compare tokens (use compare_digest for timing attack protection)
	if not hmac.compare_digest(token, expected_token):
		# Log detailed debugging information
		debug_info = (
			f"Token validation failed. Event: {training_event}, Employee: {employee}. "
			f"Token len: {len(token) if token else 0}, Expected len: {len(expected_token)}. "
			f"Token start: {token[:8] if len(token) >= 8 else token}, "
			f"Expected start: {expected_token[:8] if len(expected_token) >= 8 else expected_token}"
		)
		# Truncate if too long for error log title
		if len(debug_info) > 140:
			debug_info = debug_info[:137] + "..."
		frappe.log_error(debug_info, "Training Confirmation Token Validation")
		frappe.throw(_("Invalid or expired confirmation link. Please use the link provided in your email."))
	
	# Validate status
	if status not in ["Confirmed", "Declined"]:
		frappe.throw(_("Invalid confirmation status."))
	
	# Get training event
	event = frappe.get_doc("Training Event", training_event)
	
	# Find and update participant
	updated = False
	for participant in event.participants:
		if participant.employee == employee:
			participant.confirmation_status = status
			updated = True
			break
	
	if not updated:
		frappe.throw(_("Participant not found in training event."))
	
	event.save(ignore_permissions=True)
	
	return {
		"success": True,
		"message": _("Your confirmation has been updated successfully."),
		"status": status
	}

