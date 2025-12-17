# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime


class TrainingAttendance(Document):
	def validate(self):
		self.validate_uniqueness()
		self.calculate_actual_hours()
		self.set_duration_from_event()
	
	def validate_uniqueness(self):
		"""Ensure unique combination of training_event, employee, and training_date"""
		if self.training_event and self.employee and self.training_date:
			existing = frappe.db.exists("Training Attendance", {
				"training_event": self.training_event,
				"employee": self.employee,
				"training_date": self.training_date,
				"name": ["!=", self.name]
			})
			
			if existing:
				frappe.throw(_("Attendance already exists for {0} on {1} for training event {2}").format(
					self.employee_name or self.employee,
					frappe.utils.formatdate(self.training_date),
					self.training_event
				))
	
	def set_duration_from_event(self):
		"""Set duration from training event if not set (daily duration only)"""
		if self.training_event and not self.duration_hours:
			event = frappe.get_doc("Training Event", self.training_event)
			# Calculate daily duration (not total duration)
			if event.training_time_from and event.training_time_to:
				from_time = get_datetime(f"{self.training_date} {event.training_time_from}")
				to_time = get_datetime(f"{self.training_date} {event.training_time_to}")
				daily_duration = (to_time - from_time).total_seconds() / 3600
				self.duration_hours = daily_duration
	
	def calculate_actual_hours(self):
		"""Calculate actual hours attended from check-in and check-out time"""
		if self.check_in_time and self.check_out_time:
			check_in = get_datetime(f"{self.training_date} {self.check_in_time}")
			check_out = get_datetime(f"{self.training_date} {self.check_out_time}")
			actual_hours = (check_out - check_in).total_seconds() / 3600
			self.actual_hours_attended = actual_hours
		elif self.attendance_status == "Present":
			# If check-in/out times not provided but marked present, allocate full duration
			self.actual_hours_attended = self.duration_hours
		elif self.attendance_status == "Absent":
			self.actual_hours_attended = 0
	
	def on_update_after_submit(self):
		"""Update training hours allocated"""
		if self.attendance_status == "Present" and not self.training_hours_allocated:
			self.training_hours_allocated = self.actual_hours_attended or self.duration_hours


@frappe.whitelist()
def mark_bulk_attendance(training_event, attendance_date, attendance_data):
	"""Mark attendance for multiple employees at once for a specific date
	
	Args:
		training_event: Training Event ID
		attendance_date: Date for which attendance is being marked
		attendance_data: List of dicts with employee and attendance_status
	"""
	import json
	if isinstance(attendance_data, str):
		attendance_data = json.loads(attendance_data)
	
	if not attendance_date:
		frappe.throw(_("Attendance date is required"))
	
	event = frappe.get_doc("Training Event", training_event)
	created_count = 0
	updated_count = 0
	
	for data in attendance_data:
		employee = data.get("employee")
		status = data.get("attendance_status", "Present")
		
		if not employee:
			continue
		
		# Check if attendance record exists for this date
		existing = frappe.db.exists("Training Attendance", {
			"training_event": training_event,
			"employee": employee,
			"training_date": attendance_date
		})
		
		if existing:
			doc = frappe.get_doc("Training Attendance", existing)
			doc.attendance_status = status
			doc.check_in_time = data.get("check_in_time")
			doc.check_out_time = data.get("check_out_time")
			doc.attendance_remarks = data.get("remarks")
			doc.marked_by = frappe.session.user
			doc.marked_date = frappe.utils.today()
			doc.save()
			updated_count += 1
		else:
			# Create new attendance record
			employee_doc = frappe.get_doc("Employee", employee)
			doc = frappe.get_doc({
				"doctype": "Training Attendance",
				"training_event": training_event,
				"training_topic": event.training_topic,
				"training_date": attendance_date,
				"employee": employee,
				"employee_name": employee_doc.employee_name,
				"department": employee_doc.department,
				"designation": employee_doc.designation,
				"attendance_status": status,
				"check_in_time": data.get("check_in_time"),
				"check_out_time": data.get("check_out_time"),
				"attendance_remarks": data.get("remarks"),
				"marked_by": frappe.session.user,
				"marked_date": frappe.utils.today()
			})
			doc.insert()
			created_count += 1
	
	message = _("Attendance marked successfully: {0} created, {1} updated").format(created_count, updated_count)
	frappe.msgprint(message)
	return {"created": created_count, "updated": updated_count}


@frappe.whitelist()
def get_attendance_by_date(training_event, attendance_date):
	"""Get attendance records for a specific date"""
	attendance_records = frappe.get_all(
		"Training Attendance",
		filters={
			"training_event": training_event,
			"training_date": attendance_date
		},
		fields=[
			"name", "employee", "employee_name", "department",
			"attendance_status", "check_in_time", "check_out_time",
			"actual_hours_attended", "attendance_remarks"
		],
		order_by="employee_name"
	)
	
	return attendance_records


@frappe.whitelist()
def get_training_dates(training_event):
	"""Get all dates for a training event (from training_date to training_to_date)"""
	event = frappe.get_doc("Training Event", training_event)
	
	from_date = frappe.utils.getdate(event.training_date)
	to_date = frappe.utils.getdate(event.training_to_date) if event.training_to_date else from_date
	
	dates = []
	current_date = from_date
	while current_date <= to_date:
		dates.append({
			"date": frappe.utils.formatdate(current_date),
			"date_obj": current_date.strftime("%Y-%m-%d")
		})
		current_date = frappe.utils.add_days(current_date, 1)
	
	return dates


@frappe.whitelist()
def get_training_attendance_summary(filters=None):
	"""Get training attendance summary for reports"""
	filters = filters or {}
	
	query = """
		SELECT 
			ta.training_event,
			ta.training_topic,
			ta.training_date,
			ta.employee,
			ta.employee_name,
			ta.department,
			ta.attendance_status,
			ta.duration_hours,
			ta.actual_hours_attended
		FROM `tabTraining Attendance` ta
		WHERE 1=1
	"""
	
	conditions = []
	values = {}
	
	if filters.get("training_event"):
		conditions.append("ta.training_event = %(training_event)s")
		values["training_event"] = filters.get("training_event")
	
	if filters.get("employee"):
		conditions.append("ta.employee = %(employee)s")
		values["employee"] = filters.get("employee")
	
	if filters.get("from_date"):
		conditions.append("ta.training_date >= %(from_date)s")
		values["from_date"] = filters.get("from_date")
	
	if filters.get("to_date"):
		conditions.append("ta.training_date <= %(to_date)s")
		values["to_date"] = filters.get("to_date")
	
	if conditions:
		query += " AND " + " AND ".join(conditions)
	
	query += " ORDER BY ta.training_date DESC"
	
	data = frappe.db.sql(query, values, as_dict=True)
	return data

