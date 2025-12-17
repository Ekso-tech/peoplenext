# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
	"""Get context for canteen token booking page"""
	
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access this page."), frappe.PermissionError)
	
	context.no_cache = 1
	context.show_sidebar = False
	
	# Get employee info
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, ["name", "employee_name"], as_dict=True)
	context.employee = employee
	context.employee_name = employee.employee_name if employee else frappe.session.user
	context.employee_id = employee.name if employee else None

