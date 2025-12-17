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
			"width": 200
		},
		{
			"fieldname": "food_item",
			"label": _("Food Item"),
			"fieldtype": "Link",
			"options": "Food Item",
			"width": 150
		},
		{
			"fieldname": "food_item_name",
			"label": _("Food Item Name"),
			"fieldtype": "Data",
			"width": 250
		},
		{
			"fieldname": "meal_type",
			"label": _("Meal Type"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "type",
			"label": _("Type"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "total_quantity",
			"label": _("Total Quantity"),
			"fieldtype": "Int",
			"width": 120
		},
		{
			"fieldname": "total_orders",
			"label": _("Total Orders"),
			"fieldtype": "Int",
			"width": 120
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	# Query to get summary grouped by canteen and food item
	query = """
		SELECT
			efo.canteen,
			canteen.canteen_name,
			fi.name as food_item,
			fi.food_item_name,
			fi.meal_type,
			fi.type,
			SUM(fod.quantity) as total_quantity,
			COUNT(DISTINCT efo.name) as total_orders
		FROM
			`tabEmployee Food Order` efo
		INNER JOIN
			`tabFood Order Detail` fod ON fod.parent = efo.name
		INNER JOIN
			`tabFood Item` fi ON fod.food = fi.name
		LEFT JOIN
			`tabCanteen` canteen ON efo.canteen = canteen.name
		WHERE
			efo.docstatus != 2
			{conditions}
		GROUP BY
			efo.canteen, canteen.canteen_name, fi.name, fi.food_item_name, fi.meal_type, fi.type
		ORDER BY
			canteen.canteen_name, fi.food_item_name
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
	
	if filters.get("meal_type"):
		conditions.append("fi.meal_type = %(meal_type)s")
	
	return " AND " + " AND ".join(conditions) if conditions else ""

