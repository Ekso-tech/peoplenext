# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
	context.no_cache = 1
	context.show_sidebar = False
	training_event = frappe.form_dict.get("training_event")
	
	if not training_event:
		# If no training event is provided, show list of training events
		context.show_event_list = True
		context.training_events = frappe.get_all(
			"Training Event",
			fields=["name", "training_topic", "training_date", "training_to_date", "trainer_name", "venue", "status"],
			order_by="training_date desc",
			limit=50
		)
		return
	
	# Get training event details
	event = frappe.get_doc("Training Event", training_event)
	context.training_event = training_event
	context.event_details = {
		"name": event.name,
		"training_topic": event.training_topic,
		"training_date": frappe.utils.getdate(event.training_date) if event.training_date else None,
		"training_to_date": frappe.utils.getdate(event.training_to_date) if event.training_to_date else None,
		"trainer_name": event.trainer_name,
		"venue": event.venue,
		"total_participants": len(event.participants)
	}
	
	# Get all participants
	context.participants = []
	for participant in event.participants:
		context.participants.append({
			"employee": participant.employee,
			"employee_name": participant.employee_name,
			"department": participant.department
		})
	
	# Get all training dates
	from_date = frappe.utils.getdate(event.training_date)
	to_date = frappe.utils.getdate(event.training_to_date) if event.training_to_date else from_date
	
	dates = []
	current_date = from_date
	while current_date <= to_date:
		dates.append(current_date.strftime("%Y-%m-%d"))
		current_date = frappe.utils.add_days(current_date, 1)
	
	context.training_dates = dates
	
	# Get attendance data grouped by date
	attendance_by_date = {}
	
	for date in dates:
		attendance_records = frappe.get_all(
			"Training Attendance",
			filters={
				"training_event": training_event,
				"training_date": date
			},
			fields=[
				"employee", "employee_name", "department",
				"attendance_status", "check_in_time", "check_out_time",
				"actual_hours_attended", "attendance_remarks"
			],
			order_by="employee_name"
		)
		
		# Create a map for quick lookup
		attendance_map = {}
		for record in attendance_records:
			attendance_map[record.employee] = record
		
		attendance_by_date[date] = {
			"records": attendance_map,
			"summary": {
				"total": len(attendance_records),
				"present": sum([1 for r in attendance_records if r.attendance_status == "Present"]),
				"absent": sum([1 for r in attendance_records if r.attendance_status == "Absent"]),
				"not_marked": sum([1 for r in attendance_records if r.attendance_status == "Not Marked"]),
				"partially_present": sum([1 for r in attendance_records if r.attendance_status == "Partially Present"]),
				"late": sum([1 for r in attendance_records if r.attendance_status == "Late"])
			}
		}
	
	context.attendance_by_date = attendance_by_date

