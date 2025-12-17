# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "employee",
			"label": _("Employee ID"),
			"fieldtype": "Link",
			"options": "Employee",
			"width": 120
		},
		{
			"fieldname": "employee_name",
			"label": _("Employee Name"),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 150
		},
		{
			"fieldname": "date",
			"label": _("Date"),
			"fieldtype": "Date",
			"width": 120
		},
		{
			"fieldname": "canteen",
			"label": _("Canteen"),
			"fieldtype": "Link",
			"options": "Canteen",
			"width": 150
		},
		{
			"fieldname": "canteen_name",
			"label": _("Canteen Name"),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "food_items",
			"label": _("Food Items (Item - Qty - Type)"),
			"fieldtype": "Data",
			"width": 400
		},
		{
			"fieldname": "status",
			"label": _("Status"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "order_name",
			"label": _("Order ID"),
			"fieldtype": "Link",
			"options": "Employee Food Order",
			"width": 150
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	# Query to get all bookings with food items grouped by employee and date
	query = """
		SELECT
			efo.name as order_name,
			efo.employee,
			emp.employee_name,
			emp.department,
			efo.date,
			efo.canteen,
			canteen.canteen_name,
			GROUP_CONCAT(
				CONCAT(fi.food_item_name, ' - ', fod.quantity, ' - ', COALESCE(fi.type, ''))
				ORDER BY fi.food_item_name
				SEPARATOR ', '
			) as food_items,
			efo.status
		FROM
			`tabEmployee Food Order` efo
		INNER JOIN
			`tabEmployee` emp ON efo.employee = emp.name
		LEFT JOIN
			`tabCanteen` canteen ON efo.canteen = canteen.name
		INNER JOIN
			`tabFood Order Detail` fod ON fod.parent = efo.name
		INNER JOIN
			`tabFood Item` fi ON fod.food = fi.name
		WHERE
			efo.docstatus != 2
			{conditions}
		GROUP BY
			efo.employee, efo.date, efo.canteen, efo.status, efo.name, emp.employee_name, emp.department, canteen.canteen_name
		ORDER BY
			efo.date, emp.employee_name
	""".format(conditions=conditions)
	
	# Pass filters as parameters to the SQL query
	data = frappe.db.sql(query, filters, as_dict=True)
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("date"):
		conditions.append("efo.date = %(date)s")
	
	if filters.get("canteen"):
		conditions.append("efo.canteen = %(canteen)s")
	
	if filters.get("status"):
		conditions.append("efo.status = %(status)s")
	
	if filters.get("department"):
		conditions.append("emp.department = %(department)s")
	
	return " AND " + " AND ".join(conditions) if conditions else ""

