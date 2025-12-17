# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, getdate


def execute(filters=None):
	columns = get_columns(filters)
	data = get_data(filters)
	chart = get_chart_data(data, filters)
	return columns, data, None, chart


def get_columns(filters):
	columns = [
		{
			"fieldname": "training_event",
			"label": _("Training Event"),
			"fieldtype": "Link",
			"options": "Training Event",
			"width": 150
		},
		{
			"fieldname": "training_topic",
			"label": _("Training Topic"),
			"fieldtype": "Link",
			"options": "Training Topic",
			"width": 200
		},
		{
			"fieldname": "training_category",
			"label": _("Category"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "training_date",
			"label": _("Training Date"),
			"fieldtype": "Date",
			"width": 120
		},
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 150
		},
		{
			"fieldname": "status",
			"label": _("Status"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "total_participants",
			"label": _("Participants"),
			"fieldtype": "Int",
			"width": 100
		},
		{
			"fieldname": "trainer_cost",
			"label": _("Trainer Cost"),
			"fieldtype": "Currency",
			"width": 130
		},
		{
			"fieldname": "material_cost",
			"label": _("Material Cost"),
			"fieldtype": "Currency",
			"width": 130
		},
		{
			"fieldname": "travel_cost",
			"label": _("Travel Cost"),
			"fieldtype": "Currency",
			"width": 130
		},
		{
			"fieldname": "accommodation_cost",
			"label": _("Accommodation Cost"),
			"fieldtype": "Currency",
			"width": 150
		},
		{
			"fieldname": "food_cost",
			"label": _("Food/Refreshment Cost"),
			"fieldtype": "Currency",
			"width": 150
		},
		{
			"fieldname": "other_cost",
			"label": _("Other Cost"),
			"fieldtype": "Currency",
			"width": 130
		},
		{
			"fieldname": "total_cost",
			"label": _("Total Cost"),
			"fieldtype": "Currency",
			"width": 130
		},
		{
			"fieldname": "cost_per_participant",
			"label": _("Cost per Participant"),
			"fieldtype": "Currency",
			"width": 150
		}
	]
	
	return columns


def get_data(filters):
	conditions = get_conditions(filters)
	group_by = filters.get("group_by", "None")
	
	if group_by and group_by != "None":
		# Grouped query with aggregates
		group_by_field = get_group_by_field(group_by)
		query = f"""
			SELECT 
				{group_by_field} as group_key,
				COUNT(te.name) as event_count,
				SUM(COALESCE(te.total_participants, 0)) as total_participants,
				SUM(COALESCE(te.trainer_cost, 0)) as trainer_cost,
				SUM(COALESCE(te.material_cost, 0)) as material_cost,
				SUM(COALESCE(te.travel_cost, 0)) as travel_cost,
				SUM(COALESCE(te.accommodation_cost, 0)) as accommodation_cost,
				SUM(COALESCE(te.food_cost, 0)) as food_cost,
				SUM(COALESCE(te.other_cost, 0)) as other_cost,
				SUM(COALESCE(te.total_cost, 0)) as total_cost,
				CASE 
					WHEN SUM(COALESCE(te.total_participants, 0)) > 0 
					THEN SUM(COALESCE(te.total_cost, 0)) / SUM(COALESCE(te.total_participants, 0))
					ELSE 0 
				END as cost_per_participant
			FROM `tabTraining Event` te
			WHERE te.docstatus != 2
			{conditions}
			GROUP BY {group_by_field}
			ORDER BY total_cost DESC
		"""
		
		data = frappe.db.sql(query, as_dict=1)
		
		# Map group_key back to appropriate field names
		for row in data:
			group_key = row.get("group_key")
			if group_by == "Training Event":
				row["training_event"] = group_key
			elif group_by == "Training Topic":
				row["training_topic"] = group_key
			elif group_by == "Training Category":
				row["training_category"] = group_key
			elif group_by == "Department":
				row["department"] = group_key
			elif group_by == "Status":
				row["status"] = group_key
			
			# Set other fields to empty for grouped rows
			if group_by != "Training Event":
				row["training_event"] = ""
			if group_by != "Training Topic":
				row["training_topic"] = ""
			if group_by != "Training Category":
				row["training_category"] = ""
			if group_by != "Department":
				row["department"] = ""
			if group_by != "Status":
				row["status"] = ""
			
			row["training_date"] = None
	else:
		# Non-grouped query - show individual events
		query = f"""
			SELECT 
				te.name as training_event,
				te.training_topic,
				te.training_category,
				te.training_date,
				te.department,
				te.status,
				te.total_participants,
				COALESCE(te.trainer_cost, 0) as trainer_cost,
				COALESCE(te.material_cost, 0) as material_cost,
				COALESCE(te.travel_cost, 0) as travel_cost,
				COALESCE(te.accommodation_cost, 0) as accommodation_cost,
				COALESCE(te.food_cost, 0) as food_cost,
				COALESCE(te.other_cost, 0) as other_cost,
				COALESCE(te.total_cost, 0) as total_cost,
				CASE 
					WHEN te.total_participants > 0 
					THEN COALESCE(te.total_cost, 0) / te.total_participants 
					ELSE 0 
				END as cost_per_participant
			FROM `tabTraining Event` te
			WHERE te.docstatus != 2
			{conditions}
			ORDER BY te.training_date DESC, te.name DESC
		"""
		
		data = frappe.db.sql(query, as_dict=1)
	
	return data


def get_conditions(filters):
	conditions = []
	
	if filters.get("from_date"):
		conditions.append(f"te.training_date >= '{filters.get('from_date')}'")
	
	if filters.get("to_date"):
		conditions.append(f"te.training_date <= '{filters.get('to_date')}'")
	
	if filters.get("training_event"):
		conditions.append(f"te.name = '{filters.get('training_event')}'")
	
	if filters.get("training_topic"):
		conditions.append(f"te.training_topic = '{filters.get('training_topic')}'")
	
	if filters.get("training_category"):
		conditions.append(f"te.training_category = '{filters.get('training_category')}'")
	
	if filters.get("department"):
		conditions.append(f"te.department = '{filters.get('department')}'")
	
	if filters.get("status"):
		conditions.append(f"te.status = '{filters.get('status')}'")
	
	return " AND " + " AND ".join(conditions) if conditions else ""


def get_group_by_field(group_by):
	"""Get the SQL field name for grouping"""
	group_by_map = {
		"Training Event": "te.name",
		"Training Topic": "te.training_topic",
		"Training Category": "te.training_category",
		"Department": "te.department",
		"Status": "te.status"
	}
	
	return group_by_map.get(group_by, "te.name")


def get_chart_data(data, filters):
	if not data:
		return None
	
	# Prepare chart based on group_by
	group_by = filters.get("group_by", "None")
	
	if group_by == "Training Category":
		labels = [d.get("training_category") or "N/A" for d in data[:10]]
		values = [flt(d.get("total_cost", 0)) for d in data[:10]]
		chart_type = "pie"
	elif group_by == "Department":
		labels = [d.get("department") or "N/A" for d in data[:10]]
		values = [flt(d.get("total_cost", 0)) for d in data[:10]]
		chart_type = "bar"
	elif group_by == "Status":
		labels = [d.get("status") or "N/A" for d in data[:10]]
		values = [flt(d.get("total_cost", 0)) for d in data[:10]]
		chart_type = "bar"
	elif group_by == "Training Topic":
		labels = [d.get("training_topic")[:30] or "N/A" for d in data[:10]]
		values = [flt(d.get("total_cost", 0)) for d in data[:10]]
		chart_type = "bar"
	else:
		# Default: show top 10 training events by cost
		chart_data_sorted = sorted(data, key=lambda x: flt(x.get("total_cost", 0)), reverse=True)
		labels = [d.get("training_topic")[:30] or d.get("training_event") for d in chart_data_sorted[:10]]
		values = [flt(d.get("total_cost", 0)) for d in chart_data_sorted[:10]]
		chart_type = "bar"
	
	chart = {
		"data": {
			"labels": labels,
			"datasets": [
				{
					"name": "Total Cost",
					"values": values
				}
			]
		},
		"type": chart_type,
		"colors": ["#667eea", "#764ba2", "#f093fb", "#4facfe", "#00f2fe"]
	}
	
	return chart

