# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
	"""Get context for canteen token admin page"""
	# Set default values first (always available) - do this outside try block
	import calendar
	from frappe.utils import now_datetime, today
	from datetime import datetime
	
	# Ensure context is a dict-like object
	if not hasattr(context, '__setitem__'):
		context = frappe._dict(context)
	
	# Always set these variables first, before any logic - use both dict and attr syntax
	context['no_cache'] = 1
	context['show_sidebar'] = False
	context.no_cache = 1
	context.show_sidebar = False
	
	# Set month names - ensure this always happens
	try:
		month_list = [calendar.month_name[i] for i in range(1, 13)]
	except:
		month_list = ['January', 'February', 'March', 'April', 'May', 'June', 
		              'July', 'August', 'September', 'October', 'November', 'December']
	context['month_names'] = month_list
	context.month_names = month_list
	
	# Set current date info - ensure this always happens
	try:
		now = now_datetime()
		curr_month = now.month
		curr_year = now.year
		today_str = today()
	except:
		now = datetime.now()
		curr_month = now.month
		curr_year = now.year
		today_str = now.strftime('%Y-%m-%d')
	
	context['current_month'] = curr_month
	context['current_year'] = curr_year
	context['today'] = today_str
	context.current_month = curr_month
	context.current_year = curr_year
	context.today = today_str
	
	# Set default employee info
	try:
		emp_name = frappe.session.user if hasattr(frappe, 'session') else 'User'
	except:
		emp_name = 'User'
	
	context['employee'] = None
	context['employee_name'] = emp_name
	context.employee = None
	context.employee_name = emp_name
	
	# Now do permission checks and other logic
	try:
		# Check if user has admin permissions
		if frappe.session.user == "Guest":
			context.error = _("Please login to access this page.")
			return
		
		has_permission = False
		user_roles = frappe.get_roles()
		# Allow System Manager, Administrator, or Canteen Admin roles
		if "System Manager" in user_roles or "Administrator" in user_roles or "Canteen Admin" in user_roles:
			has_permission = True
		
		if not has_permission:
			context.error = _("You do not have permission to access this page. Please contact your administrator.")
			return
		
		# Get employee info if available
		try:
			employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, ["name", "employee_name"], as_dict=True)
			context.employee = employee
			context.employee_name = employee.employee_name if employee else frappe.session.user
		except Exception as e:
			frappe.log_error(f"Error fetching employee info: {str(e)}", "Canteen Token Admin")
			context.employee = None
			context.employee_name = frappe.session.user
	except Exception as e:
		frappe.log_error(f"Error in canteen_token_admin.get_context: {str(e)}", "Canteen Token Admin")
		# Don't overwrite error if already set
		if not hasattr(context, 'error') or not context.error:
			context.error = _("An error occurred while loading the page. Please contact your administrator.")

