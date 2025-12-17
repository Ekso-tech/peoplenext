# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate
from calendar import month_name


def get_context(context):
	"""Get context for training calendar view page"""
	# Set default values
	context.no_cache = 1
	context.show_sidebar = False
	
	# Get year from request or use current year
	year = frappe.form_dict.get('year')
	if not year:
		year = getdate().year
	else:
		try:
			year = int(year)
		except (ValueError, TypeError):
			year = getdate().year
	
	context.year = year
	
	# Get month names
	try:
		context.month_names = [month_name[i] for i in range(1, 13)]
	except:
		context.month_names = ['January', 'February', 'March', 'April', 'May', 'June', 
		                      'July', 'August', 'September', 'October', 'November', 'December']
	
	# Get available years (current year and next 2 years)
	current_year = getdate().year
	context.available_years = list(range(current_year, current_year + 3))
	
	# Check permissions
	user_roles = frappe.get_roles()
	context.can_edit = "System Manager" in user_roles or "HR Manager" in user_roles
	context.can_view = True  # All authenticated users can view
	
	# Try to get calendar data
	try:
		calendar = frappe.db.get_value(
			"Training Calendar",
			{"year": year},
			["name", "status", "prepared_by", "prepared_date", "total_trainings", "total_participants", "total_duration_days"],
			as_dict=True
		)
		
		if calendar:
			context.calendar = calendar
			context.has_calendar = True
		else:
			context.has_calendar = False
			context.calendar = None
	except Exception as e:
		frappe.log_error(f"Error loading training calendar: {str(e)}", "Training Calendar View")
		context.has_calendar = False
		context.calendar = None

