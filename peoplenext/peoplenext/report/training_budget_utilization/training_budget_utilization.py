# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	chart = get_chart_data(data)
	summary = get_summary(data)
	return columns, data, None, chart, summary


def get_columns():
	return [
		{
			"fieldname": "training_budget",
			"label": _("Budget ID"),
			"fieldtype": "Link",
			"options": "Training Budget",
			"width": 120
		},
		{
			"fieldname": "fiscal_year",
			"label": _("Fiscal Year"),
			"fieldtype": "Link",
			"options": "Fiscal Year",
			"width": 100
		},
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 120
		},
		{
			"fieldname": "budget_period",
			"label": _("Period"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "from_date",
			"label": _("From Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "to_date",
			"label": _("To Date"),
			"fieldtype": "Date",
			"width": 100
		},
		{
			"fieldname": "total_estimated_budget",
			"label": _("Estimated Budget"),
			"fieldtype": "Currency",
			"width": 150
		},
		{
			"fieldname": "total_actual_spent",
			"label": _("Actual Spent"),
			"fieldtype": "Currency",
			"width": 150
		},
		{
			"fieldname": "total_variance",
			"label": _("Variance"),
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"fieldname": "budget_utilization_percentage",
			"label": _("Utilization %"),
			"fieldtype": "Percent",
			"width": 120
		},
		{
			"fieldname": "remaining_budget",
			"label": _("Remaining Budget"),
			"fieldtype": "Currency",
			"width": 150
		},
		{
			"fieldname": "status",
			"label": _("Status"),
			"fieldtype": "Data",
			"width": 100
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	data = frappe.db.sql(f"""
		SELECT 
			tb.name as training_budget,
			tb.fiscal_year,
			tb.department,
			tb.budget_period,
			tb.from_date,
			tb.to_date,
			tb.total_estimated_budget,
			tb.total_actual_spent,
			tb.total_variance,
			tb.budget_utilization_percentage,
			(tb.total_estimated_budget - tb.total_actual_spent) as remaining_budget,
			tb.status
		FROM `tabTraining Budget` tb
		WHERE tb.docstatus = 1
		{conditions}
		ORDER BY tb.fiscal_year DESC, tb.from_date DESC
	""", as_dict=1)
	
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("fiscal_year"):
		conditions.append(f"tb.fiscal_year = '{filters.get('fiscal_year')}'")
	
	if filters.get("department"):
		conditions.append(f"tb.department = '{filters.get('department')}'")
	
	if filters.get("from_date"):
		conditions.append(f"tb.from_date >= '{filters.get('from_date')}'")
	
	if filters.get("to_date"):
		conditions.append(f"tb.to_date <= '{filters.get('to_date')}'")
	
	if filters.get("status"):
		conditions.append(f"tb.status = '{filters.get('status')}'")
	
	return " AND " + " AND ".join(conditions) if conditions else ""


def get_chart_data(data):
	if not data:
		return None
	
	labels = [d.get("training_budget") for d in data[:10]]  # Top 10
	estimated = [flt(d.get("total_estimated_budget")) for d in data[:10]]
	actual = [flt(d.get("total_actual_spent")) for d in data[:10]]
	
	chart = {
		"data": {
			"labels": labels,
			"datasets": [
				{
					"name": "Estimated Budget",
					"values": estimated
				},
				{
					"name": "Actual Spent",
					"values": actual
				}
			]
		},
		"type": "bar",
		"colors": ["#29CD42", "#FF5733"]
	}
	
	return chart


def get_summary(data):
	if not data:
		return []
	
	total_estimated = sum([flt(d.get("total_estimated_budget")) for d in data])
	total_spent = sum([flt(d.get("total_actual_spent")) for d in data])
	total_remaining = sum([flt(d.get("remaining_budget")) for d in data])
	avg_utilization = sum([flt(d.get("budget_utilization_percentage")) for d in data]) / len(data) if data else 0
	
	over_budget_count = len([d for d in data if flt(d.get("total_variance")) > 0])
	under_budget_count = len([d for d in data if flt(d.get("total_variance")) < 0])
	
	summary = [
		{
			"value": total_estimated,
			"label": _("Total Estimated Budget"),
			"indicator": "blue",
			"datatype": "Currency"
		},
		{
			"value": total_spent,
			"label": _("Total Spent"),
			"indicator": "orange",
			"datatype": "Currency"
		},
		{
			"value": total_remaining,
			"label": _("Total Remaining"),
			"indicator": "green",
			"datatype": "Currency"
		},
		{
			"value": avg_utilization,
			"label": _("Average Utilization (%)"),
			"indicator": "blue",
			"datatype": "Percent"
		},
		{
			"value": over_budget_count,
			"label": _("Over Budget Count"),
			"indicator": "red",
			"datatype": "Int"
		},
		{
			"value": under_budget_count,
			"label": _("Under Budget Count"),
			"indicator": "green",
			"datatype": "Int"
		}
	]
	
	return summary

