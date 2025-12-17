# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from collections import defaultdict


def get_context(context):
	context.no_cache = 1
	context.show_sidebar = False
	
	# Get filter parameters
	status_filter = frappe.form_dict.get("status")
	category_filter = frappe.form_dict.get("category")
	priority_filter = frappe.form_dict.get("priority")
	
	# Build filters
	filters = {}
	if status_filter:
		filters["status"] = status_filter
	if category_filter:
		filters["training_category"] = category_filter
	if priority_filter:
		filters["priority"] = priority_filter
	
	# Get all training needs
	training_needs = frappe.get_all(
		"Training Need",
		filters=filters,
		fields=[
			"name", "employee", "employee_name", "department", "designation",
			"training_topic", "training_description", "training_category",
			"training_type", "priority", "status", "estimated_cost",
			"preferred_duration", "preferred_timeframe", "need_identified_date",
			"identified_by", "identification_source", "justification",
			"skills_to_develop", "hod_approval", "hr_approval",
			"hod_approved_by", "hr_approved_by", "hod_approval_date", "hr_approval_date"
		],
		order_by="training_category, priority desc, need_identified_date desc"
	)
	
	# Group training needs by category and format currency
	needs_by_category = defaultdict(list)
	
	for need in training_needs:
		category = need.training_category or "Uncategorized"
		# Format estimated cost
		if need.estimated_cost:
			need.estimated_cost_formatted = frappe.utils.fmt_money(need.estimated_cost)
		else:
			need.estimated_cost_formatted = "-"
		needs_by_category[category].append(need)
	
	# Calculate statistics per category
	category_stats = {}
	for category, needs in needs_by_category.items():
		total = len(needs)
		pending = sum([1 for n in needs if n.status == "Pending"])
		approved = sum([1 for n in needs if n.status == "Approved"])
		planned = sum([1 for n in needs if n.status == "Planned"])
		completed = sum([1 for n in needs if n.status == "Completed"])
		rejected = sum([1 for n in needs if n.status == "Rejected"])
		
		# Priority breakdown
		urgent = sum([1 for n in needs if n.priority == "Urgent"])
		high = sum([1 for n in needs if n.priority == "High"])
		medium = sum([1 for n in needs if n.priority == "Medium"])
		low = sum([1 for n in needs if n.priority == "Low"])
		
		# Total estimated cost
		total_cost = sum([float(n.estimated_cost or 0) for n in needs])
		
		category_stats[category] = {
			"total": total,
			"pending": pending,
			"approved": approved,
			"planned": planned,
			"completed": completed,
			"rejected": rejected,
			"urgent": urgent,
			"high": high,
			"medium": medium,
			"low": low,
			"total_cost": total_cost,
			"total_cost_formatted": frappe.utils.fmt_money(total_cost) if total_cost > 0 else "0.00"
		}
	
	context.needs_by_category = dict(needs_by_category)
	context.category_stats = category_stats
	context.total_needs = len(training_needs)
	
	# Get unique values for filters
	context.categories = sorted([cat for cat in needs_by_category.keys() if cat])
	context.statuses = frappe.get_all(
		"Training Need",
		fields=["distinct status as status"],
		filters={"status": ["!=", ""]},
		order_by="status"
	)
	context.priorities = ["Urgent", "High", "Medium", "Low"]
	
	# Current filters
	context.current_status = status_filter
	context.current_category = category_filter
	context.current_priority = priority_filter

