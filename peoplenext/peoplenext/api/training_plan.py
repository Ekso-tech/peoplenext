# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import json
from frappe.utils import getdate, get_first_day, get_last_day
from calendar import month_name


@frappe.whitelist()
def create_plan_from_topic(calendar_name, topic_id, selected_needs, training_date, training_to_date=None, training_time_from=None, training_time_to=None, venue=None, trainer_name=None, batch_number=None):
	"""Create a training plan item from topic and selected needs"""
	if not calendar_name:
		frappe.throw(_("Training Plan Calendar is required"))
	if not topic_id:
		frappe.throw(_("Training Topic is required"))
	if not selected_needs:
		frappe.throw(_("Please select at least one training need"))
	if not training_date:
		frappe.throw(_("Training Date is required"))
	
	# Parse selected needs
	if isinstance(selected_needs, str):
		selected_needs = json.loads(selected_needs) if selected_needs.startswith('[') else selected_needs.split(',')
	
	# Get calendar and topic details
	calendar = frappe.get_doc("Training Plan Calendar", calendar_name)
	topic_item = None
	for item in calendar.training_topics:
		if item.training_topic == topic_id or item.name == topic_id:
			topic_item = item
			break
	
	if not topic_item:
		frappe.throw(_("Topic not found in calendar"))
	
	# Get employee IDs from selected needs
	employee_ids = []
	need_list = selected_needs if isinstance(selected_needs, list) else [n.strip() for n in selected_needs.split(",") if n.strip()]
	
	for need_id in need_list:
		need = frappe.get_doc("Training Need", need_id)
		if need.employee:
			employee_ids.append(need.employee)
	
	return {
		"success": True,
		"calendar_topic": topic_item.name,
		"training_topic": topic_item.training_topic,
		"training_category": topic_item.training_category,
		"department": topic_item.department,
		"duration_hours": (topic_item.duration_days or 0) * 8,
		"selected_training_needs": ",".join(need_list),
		"selected_employees": json.dumps(employee_ids),
		"expected_participants": len(employee_ids),
		"training_date": training_date,
		"training_to_date": training_to_date or training_date,
		"training_time_from": training_time_from,
		"training_time_to": training_time_to,
		"venue": venue,
		"trainer_name": trainer_name,
		"batch_number": batch_number
	}


@frappe.whitelist()
def create_training_plan_from_dashboard(plan_month, plan_year, training_topic, training_needs, 
										training_date=None, training_to_date=None, training_time_from=None, 
										training_time_to=None, duration_hours=None, batch_number=None,
										trainer_name=None, trainer_type=None, department=None, venue=None,
										training_category=None):
	"""Create a training plan from the dashboard with all details"""
	try:
		# Validate required fields
		if not plan_month or not plan_year:
			frappe.throw(_("Plan Month and Plan Year are required"))
		if not training_topic:
			frappe.throw(_("Training Topic is required"))
		if not training_needs or (isinstance(training_needs, list) and len(training_needs) == 0):
			frappe.throw(_("Please select at least one training need"))
		
		# Parse training needs
		if isinstance(training_needs, str):
			if training_needs.startswith('['):
				training_needs = json.loads(training_needs)
			else:
				training_needs = [n.strip() for n in training_needs.split(",") if n.strip()]
		
		# Create training plan
		plan = frappe.get_doc({
			"doctype": "Training Plan",
			"plan_month": plan_month,
			"plan_year": plan_year,
			"training_topic": training_topic,
			"training_category": training_category,
			"training_date": training_date,
			"training_to_date": training_to_date or training_date,
			"training_time_from": training_time_from,
			"training_time_to": training_time_to,
			"duration_hours": duration_hours,
			"batch_number": batch_number,
			"trainer_name": trainer_name,
			"trainer_type": trainer_type,
			"department": department,
			"venue": venue,
			"status": "Draft",
			"prepared_by": frappe.session.user,
			"prepared_date": getdate()
		})
		
		# Add participants from training needs
		for need_id in training_needs:
			try:
				need = frappe.get_doc("Training Need", need_id)
				if need.employee:
					plan.append("participants", {
						"training_need": need_id,
						"employee": need.employee,
						"employee_name": need.employee_name,
						"department": need.department,
						"confirmation_status": "Pending"
					})
			except frappe.DoesNotExistError:
				continue  # Skip if need doesn't exist
		
		# Save the plan
		plan.insert()
		
		return {
			"success": True,
			"plan_name": plan.name,
			"message": _("Training plan created successfully")
		}
	except Exception as e:
		frappe.log_error(f"Error creating training plan from dashboard: {str(e)}", "Training Plan API")
		return {
			"success": False,
			"error": str(e)
		}

