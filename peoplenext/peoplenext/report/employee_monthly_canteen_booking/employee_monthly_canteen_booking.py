# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import get_first_day, get_last_day, getdate


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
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
			"fieldname": "emergency_booking",
			"label": _("Emergency Booking"),
			"fieldtype": "Check",
			"width": 120
		},
		{
			"fieldname": "item_wise_cost",
			"label": _("Item-wise Cost"),
			"fieldtype": "Data",
			"width": 250
		},
		{
			"fieldname": "daily_total",
			"label": _("Daily Total"),
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"fieldname": "order_name",
			"label": _("Order ID"),
			"fieldtype": "Link",
			"options": "Employee Food Order",
			"width": 150,
			"hidden": 1
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	# Get current user's employee record
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		frappe.throw(_("No employee record found for your user account. Please contact HR."))
	
	# Query to get all bookings with food items, quantities, and costs grouped by date
	query = """
		SELECT
			efo.name as order_name,
			efo.date,
			efo.canteen,
			canteen.canteen_name,
			GROUP_CONCAT(
				CONCAT(fi.food_item_name, ' - ', fod.quantity, ' - ', COALESCE(fi.type, ''))
				ORDER BY fi.food_item_name
				SEPARATOR ', '
			) as food_items,
			efo.status,
			efo.emergency_booking,
			GROUP_CONCAT(
				CONCAT(
					fi.food_item_name, 
					' (', 
					fod.quantity, 
					' x ', 
					CASE 
						WHEN fi.type = 'Subsidized' THEN COALESCE(fi.subsidized_price, 0)
						ELSE COALESCE(fi.non_subsidized_price, 0)
					END,
					' = ',
					ROUND(
						fod.quantity * CASE 
							WHEN fi.type = 'Subsidized' THEN COALESCE(fi.subsidized_price, 0)
							ELSE COALESCE(fi.non_subsidized_price, 0)
						END, 2
					),
					')'
				)
				ORDER BY fi.food_item_name
				SEPARATOR '; '
			) as item_wise_cost,
			SUM(
				fod.quantity * CASE 
					WHEN fi.type = 'Subsidized' THEN COALESCE(fi.subsidized_price, 0)
					ELSE COALESCE(fi.non_subsidized_price, 0)
				END
			) as daily_total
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
			AND efo.employee = %(employee)s
			{conditions}
		GROUP BY
			efo.date, efo.canteen, efo.status, efo.emergency_booking, efo.name, canteen.canteen_name
		ORDER BY
			efo.date
	""".format(conditions=conditions)
	
	# Add employee to filters
	filters["employee"] = employee
	
	# Execute query
	data = frappe.db.sql(query, filters, as_dict=True)
	
	# Format currency values
	for row in data:
		if row.get("daily_total"):
			row["daily_total"] = round(row["daily_total"], 2)
	
	return data


def get_conditions(filters):
	conditions = []
	
	# Get month and year from filters
	month = filters.get("month")
	year = filters.get("year")
	
	if month and year:
		# Convert month name to number
		month_map = {
			"January": 1, "February": 2, "March": 3, "April": 4,
			"May": 5, "June": 6, "July": 7, "August": 8,
			"September": 9, "October": 10, "November": 11, "December": 12
		}
		month_num = month_map.get(month, 1)
		
		# Get first and last day of the month
		from_date = get_first_day(f"{year}-{month_num:02d}-01")
		to_date = get_last_day(f"{year}-{month_num:02d}-01")
		
		conditions.append("efo.date >= %(from_date)s AND efo.date <= %(to_date)s")
		filters["from_date"] = from_date
		filters["to_date"] = to_date
	
	if filters.get("status"):
		conditions.append("efo.status = %(status)s")
	
	if filters.get("canteen"):
		conditions.append("efo.canteen = %(canteen)s")
	
	return " AND " + " AND ".join(conditions) if conditions else ""

