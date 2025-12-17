# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate
from calendar import month_name


def get_context(context):
	"""Get context for training plan calendar view page"""
	# Set default values first
	context.no_cache = 1
	context.show_sidebar = False
	
	# Initialize default values
	today = getdate()
	default_month = month_name[today.month]
	default_year = today.year
	
	# Get month and year from request or use current month
	month = frappe.form_dict.get('month') or default_month
	year = frappe.form_dict.get('year')
	
	if not year:
		year = default_year
	else:
		try:
			year = int(year)
		except (ValueError, TypeError):
			year = default_year
	
	# Ensure month is valid
	if month not in month_name:
		month = default_month
	
	context.month = month
	context.year = year
	
	# Get month names
	try:
		context.month_names = [month_name[i] for i in range(1, 13)]
	except:
		context.month_names = ['January', 'February', 'March', 'April', 'May', 'June',
							  'July', 'August', 'September', 'October', 'November', 'December']
	
	# Get available years (current year and next 2 years)
	current_year = getdate().year
	context.available_years = list(range(current_year - 1, current_year + 3))
	
	# Check permissions
	user_roles = frappe.get_roles()
	context.can_edit = "System Manager" in user_roles or "HR Manager" in user_roles
	context.can_view = True  # All authenticated users can view
	
	# Get training plan calendar for the month/year
	try:
		calendar = frappe.db.get_value(
			"Training Plan Calendar",
			{"plan_month": month, "plan_year": year},
			["name", "status", "prepared_by", "prepared_date", "total_topics", "total_expected_participants", "total_duration_days"],
			as_dict=True
		)
		
		if calendar:
			context.calendar = calendar
			context.has_calendar = True
		else:
			context.has_calendar = False
			context.calendar = None
	except Exception as e:
		frappe.log_error(f"Error loading training plan calendar: {str(e)}", "Training Plan Calendar View")
		context.has_calendar = False
		context.calendar = None
	
	# Get training plans for this month/year
	try:
		plans = frappe.get_all(
			"Training Plan",
			filters={"plan_month": month, "plan_year": year},
			fields=["name", "status", "prepared_by", "prepared_date", "total_trainings", "total_participants"],
			order_by="prepared_date desc"
		)
		context.plans = plans
	except Exception as e:
		frappe.log_error(f"Error loading training plans: {str(e)}", "Training Plan Calendar View")
		context.plans = []
	
	# Get training plan calendar name if exists
	context.calendar_name = None
	if context.has_calendar and context.calendar:
		context.calendar_name = context.calendar.name

