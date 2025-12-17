# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate, get_first_day, get_last_day
from calendar import month_name


@frappe.whitelist()
def get_training_calendar(year=None):
	"""Get training calendar for a specific year"""
	if not year:
		year = getdate().year
	else:
		try:
			year = int(year)
		except (ValueError, TypeError):
			year = getdate().year
	
	# Check if calendar exists
	calendar = frappe.db.get_value(
		"Training Calendar",
		{"year": year},
		["name", "status", "prepared_by", "prepared_date", "total_trainings", "total_participants", "total_duration_days"],
		as_dict=True
	)
	
	if not calendar:
		return {
			"success": False,
			"message": _("Training calendar for year {0} not found").format(year),
			"year": year
		}
	
	# Get monthly schedule
	calendar_doc = frappe.get_doc("Training Calendar", calendar.name)
	monthly_data = {}
	
	# Initialize all months
	for i in range(1, 13):
		month_name_str = month_name[i]
		monthly_data[month_name_str] = {
			"month_number": i,
			"trainings": []
		}
	
	# Populate with actual data
	if calendar_doc.monthly_schedule:
		for item in calendar_doc.monthly_schedule:
			month = item.month
			if month in monthly_data:
				# Get topic name from Training Topic doctype
				topic_name = ""
				if item.training_topic:
					try:
						topic_name = frappe.db.get_value("Training Topic", item.training_topic, "topic") or item.training_topic
					except:
						topic_name = item.training_topic
				
				# Get department name
				department_name = ""
				if item.department:
					try:
						department_name = frappe.db.get_value("Department", item.department, "department_name") or item.department
					except:
						department_name = item.department
				
				monthly_data[month]["trainings"].append({
					"topic": item.training_topic,
					"topic_name": topic_name,
					"category": item.training_category,
					"expected_participants": item.expected_participants,
					"duration_days": item.duration_days,
					"description": item.description,
					"department": item.department,
					"department_name": department_name,
					"trainer_type": item.trainer_type,
					"remarks": item.remarks
				})
	
	return {
		"success": True,
		"calendar": calendar,
		"monthly_data": monthly_data,
		"year": year
	}


@frappe.whitelist()
def create_or_update_calendar(year, monthly_schedule):
	"""Create or update training calendar"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to manage training calendar."))
	
	# Check permissions
	if "System Manager" not in frappe.get_roles() and "HR Manager" not in frappe.get_roles():
		frappe.throw(_("You do not have permission to manage training calendar."))
	
	try:
		year = int(year)
	except (ValueError, TypeError):
		frappe.throw(_("Invalid year"))
	
	# Check if calendar exists
	existing_calendar = frappe.db.get_value("Training Calendar", {"year": year}, "name")
	
	if existing_calendar:
		calendar = frappe.get_doc("Training Calendar", existing_calendar)
	else:
		calendar = frappe.get_doc({
			"doctype": "Training Calendar",
			"year": year,
			"status": "Draft"
		})
	
	# Clear existing schedule
	calendar.monthly_schedule = []
	
	# Add new schedule items
	if isinstance(monthly_schedule, str):
		import json
		monthly_schedule = json.loads(monthly_schedule)
	
	for item in monthly_schedule:
		calendar.append("monthly_schedule", {
			"month": item.get("month"),
			"training_topic": item.get("training_topic"),
			"training_category": item.get("training_category"),
			"expected_participants": item.get("expected_participants", 0),
			"duration_days": item.get("duration_days", 0),
			"description": item.get("description"),
			"department": item.get("department"),
			"trainer_type": item.get("trainer_type"),
			"remarks": item.get("remarks")
		})
	
	calendar.save(ignore_permissions=True)
	frappe.db.commit()
	
	return {
		"success": True,
		"message": _("Training calendar saved successfully"),
		"calendar_name": calendar.name
	}


@frappe.whitelist()
def add_training_calendar_item(year, month, training_topic, training_category=None, 
							   expected_participants=None, duration_days=None, 
							   description=None, department=None, trainer_type=None, remarks=None):
	"""Add a single training calendar item to an existing calendar"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to manage training calendar."))
	
	# Check permissions
	if "System Manager" not in frappe.get_roles() and "HR Manager" not in frappe.get_roles():
		frappe.throw(_("You do not have permission to manage training calendar."))
	
	try:
		year = int(year)
	except (ValueError, TypeError):
		frappe.throw(_("Invalid year"))
	
	# Check if calendar exists
	existing_calendar = frappe.db.get_value("Training Calendar", {"year": year}, "name")
	
	if existing_calendar:
		calendar = frappe.get_doc("Training Calendar", existing_calendar)
	else:
		# Create new calendar if it doesn't exist
		calendar = frappe.get_doc({
			"doctype": "Training Calendar",
			"year": year,
			"status": "Draft"
		})
		calendar.insert(ignore_permissions=True)
	
	# Convert numeric fields to integers (they might come as strings from form)
	try:
		expected_participants_int = int(expected_participants) if expected_participants else 0
	except (ValueError, TypeError):
		expected_participants_int = 0
	
	try:
		duration_days_int = int(duration_days) if duration_days else 0
	except (ValueError, TypeError):
		duration_days_int = 0
	
	# Add new item to monthly schedule
	calendar.append("monthly_schedule", {
		"month": month,
		"training_topic": training_topic,
		"training_category": training_category,
		"expected_participants": expected_participants_int,
		"duration_days": duration_days_int,
		"description": description,
		"department": department,
		"trainer_type": trainer_type,
		"remarks": remarks
	})
	
	calendar.save(ignore_permissions=True)
	frappe.db.commit()
	
	return {
		"success": True,
		"message": _("Training calendar item added successfully"),
		"calendar_name": calendar.name
	}


@frappe.whitelist()
def get_calendar_list():
	"""Get list of all training calendars"""
	calendars = frappe.get_all(
		"Training Calendar",
		fields=["name", "year", "status", "prepared_by", "prepared_date", "total_trainings", "total_participants"],
		order_by="year desc"
	)
	
	return {
		"success": True,
		"calendars": calendars
	}

