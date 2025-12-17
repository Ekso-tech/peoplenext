# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


@frappe.whitelist()
def get_calendar_topics(calendar_name):
	"""Get training topics from a training plan calendar"""
	if not calendar_name:
		frappe.throw(_("Training Plan Calendar is required"))
	
	try:
		calendar = frappe.get_doc("Training Plan Calendar", calendar_name)
		topics = []
		
		if calendar.training_topics:
			for item in calendar.training_topics:
				# Get topic name
				topic_name = ""
				if item.training_topic:
					try:
						topic_name = frappe.db.get_value("Training Topic", item.training_topic, "topic") or item.training_topic
					except:
						topic_name = item.training_topic
				
				topics.append({
					"name": item.name,  # Child table row name
					"training_topic": item.training_topic,
					"topic_name": topic_name,
					"training_category": item.training_category,
					"expected_participants": item.expected_participants,
					"duration_days": item.duration_days,
					"department": item.department,
					"trainer_type": item.trainer_type,
					"description": item.description,
					"remarks": item.remarks
				})
		
		return {
			"success": True,
			"topics": topics,
			"calendar": {
				"name": calendar.name,
				"plan_month": calendar.plan_month,
				"plan_year": calendar.plan_year,
				"from_date": calendar.from_date,
				"to_date": calendar.to_date
			}
		}
	except frappe.DoesNotExistError:
		frappe.throw(_("Training Plan Calendar not found"))
	except Exception as e:
		frappe.log_error(f"Error getting calendar topics: {str(e)}", "Training Plan Calendar API")
		frappe.throw(_("Error retrieving calendar topics"))


@frappe.whitelist()
def get_training_needs_for_calendar(calendar_name=None, month=None, year=None):
	"""Get approved training needs that match the calendar date range or month/year"""
	from frappe.utils import get_first_day, get_last_day
	from calendar import month_name
	
	try:
		# If calendar_name is provided, use it
		if calendar_name:
			calendar = frappe.get_doc("Training Plan Calendar", calendar_name)
			from_date = calendar.from_date
			to_date = calendar.to_date
		# Otherwise use month and year
		elif month and year:
			try:
				month_index = list(month_name).index(month) + 1
				if month_index:
					from_date = get_first_day(f"{year}-{month_index:02d}-01")
					to_date = get_last_day(f"{year}-{month_index:02d}-01")
				else:
					from_date = None
					to_date = None
			except:
				from_date = None
				to_date = None
		else:
			frappe.throw(_("Either Training Plan Calendar or Month/Year is required"))
		
		filters = {"status": "Approved"}
		if from_date and to_date:
			filters["need_identified_date"] = ["between", [from_date, to_date]]
		
		needs = frappe.get_all(
			"Training Need",
			filters=filters,
			fields=[
				"name", "training_topic", "training_category", 
				"department", "estimated_cost", "number_of_participants",
				"preferred_duration", "employee", "employee_name", "priority"
			],
			order_by="priority desc, training_topic"
		)
		
		return {
			"success": True,
			"needs": needs
		}
	except frappe.DoesNotExistError:
		frappe.throw(_("Training Plan Calendar not found"))
	except Exception as e:
		frappe.log_error(f"Error getting training needs: {str(e)}", "Training Plan Calendar API")
		frappe.throw(_("Error retrieving training needs"))


@frappe.whitelist()
def get_calendar_plans(month=None, year=None):
	"""Get all training plans for a calendar month/year"""
	filters = {}
	if month:
		filters["plan_month"] = month
	if year:
		filters["plan_year"] = year
	
	plans = frappe.get_all(
		"Training Plan",
		filters=filters,
		fields=["name", "training_plan_calendar", "plan_month", "plan_year", "status", "prepared_by", "prepared_date"],
		order_by="prepared_date desc"
	)
	
	return {
		"success": True,
		"plans": plans
	}


@frappe.whitelist()
def get_monthly_planning_data(month=None, year=None):
	"""Get comprehensive monthly planning data: training needs grouped by topic and existing plans"""
	from frappe.utils import get_first_day, get_last_day
	from calendar import month_name
	
	# Calculate date range for the month
	if month and year:
		try:
			month_list = [None] + list(month_name)[1:]  # month_name[0] is empty
			month_index = month_list.index(month) if month in month_list else None
			if month_index and month_index > 0:
				from_date = get_first_day(f"{year}-{month_index:02d}-01")
				to_date = get_last_day(f"{year}-{month_index:02d}-01")
			else:
				from_date = None
				to_date = None
		except:
			from_date = None
			to_date = None
	else:
		from_date = None
		to_date = None
	
	# Get approved training needs for this month
	filters = {"status": "Approved"}
	if from_date and to_date:
		filters["need_identified_date"] = ["between", [from_date, to_date]]
	
	needs = frappe.get_all(
		"Training Need",
		filters=filters,
		fields=[
			"name", "training_topic", "training_category", 
			"department", "estimated_cost", "number_of_participants",
			"preferred_duration", "employee", "employee_name", "priority"
		],
		order_by="priority desc, training_topic"
	)
	
	# Group needs by topic
	needs_by_topic = {}
	for need in needs:
		topic = need.training_topic
		if not topic:
			continue
			
		if topic not in needs_by_topic:
			# Get topic name
			topic_name = ""
			try:
				topic_name = frappe.db.get_value("Training Topic", topic, "topic") or topic
			except:
				topic_name = topic
			
			needs_by_topic[topic] = {
				"training_topic": topic,
				"topic_name": topic_name,
				"training_category": need.training_category,
				"employee_count": 0,
				"employees": [],
				"needs": [],
				"departments": set(),
				"total_estimated_cost": 0,
				"highest_priority": need.priority
			}
		
		needs_by_topic[topic]["employee_count"] += 1
		needs_by_topic[topic]["needs"].append(need.name)
		if need.employee:
			needs_by_topic[topic]["employees"].append({
				"employee": need.employee,
				"employee_name": need.employee_name,
				"department": need.department,
				"need_id": need.name
			})
		if need.department:
			needs_by_topic[topic]["departments"].add(need.department)
		needs_by_topic[topic]["total_estimated_cost"] += (need.estimated_cost or 0)
		
		# Keep highest priority
		if need.priority:
			priority_order = {"Urgent": 4, "High": 3, "Medium": 2, "Low": 1}
			current_priority = needs_by_topic[topic]["highest_priority"]
			if not current_priority or priority_order.get(need.priority, 0) > priority_order.get(current_priority, 0):
				needs_by_topic[topic]["highest_priority"] = need.priority
	
	# Convert sets to lists for JSON serialization
	for topic_data in needs_by_topic.values():
		topic_data["departments"] = list(topic_data["departments"])
	
	# Get existing training plans for this month/year
	plan_filters = {}
	if month:
		plan_filters["plan_month"] = month
	if year:
		plan_filters["plan_year"] = year
	
	plans = frappe.get_all(
		"Training Plan",
		filters=plan_filters,
		fields=["name", "training_topic", "status", "prepared_by", "prepared_date", "total_trainings", "total_participants", 
				"training_date", "training_to_date", "batch_number"],
		order_by="prepared_date desc"
	)
	
	# Get plan items grouped by topic
	# Also collect all training need IDs that are already linked to plans
	plans_by_topic = {}
	planned_need_ids = set()
	
	for plan in plans:
		# Use the main training_topic field (new structure)
		if plan.training_topic:
			topic = plan.training_topic
			if topic not in plans_by_topic:
				plans_by_topic[topic] = []
			
			# Get expected participants from total_participants (which comes from participants child table)
			expected_participants = plan.total_participants or 0
			
			plans_by_topic[topic].append({
				"plan_name": plan.name,
				"plan_status": plan.status,
				"training_date": plan.training_date,
				"training_to_date": plan.training_to_date,
				"expected_participants": expected_participants,
				"batch_number": plan.batch_number or None
			})
		
		# Get training need IDs from participants child table to track which needs are already planned
		try:
			plan_doc = frappe.get_doc("Training Plan", plan.name)
			if plan_doc.participants:
				for participant in plan_doc.participants:
					if participant.training_need:
						planned_need_ids.add(participant.training_need)
		except Exception as e:
			frappe.log_error(f"Error reading training plan participants {plan.name}: {str(e)}", "Training Plan Calendar API")
		
		# Also check training_schedule for backward compatibility (old plans)
		try:
			plan_doc = frappe.get_doc("Training Plan", plan.name)
			if plan_doc.training_schedule:
				for item in plan_doc.training_schedule:
					if item.training_topic and item.training_topic != plan.training_topic:
						# Only add if it's a different topic (to avoid duplicates)
						if item.training_topic not in plans_by_topic:
							plans_by_topic[item.training_topic] = []
						plans_by_topic[item.training_topic].append({
							"plan_name": plan.name,
							"plan_status": plan.status,
							"training_date": item.training_date,
							"expected_participants": item.expected_participants or 0,
							"batch_number": item.batch_number or None
						})
		except Exception as e:
			# Skip if there's an error reading the document
			frappe.log_error(f"Error reading training plan {plan.name}: {str(e)}", "Training Plan Calendar API")
			continue
	
	# Update needs_by_topic to include unplanned needs count
	for topic, topic_data in needs_by_topic.items():
		unplanned_needs = [need_id for need_id in topic_data["needs"] if need_id not in planned_need_ids]
		topic_data["unplanned_count"] = len(unplanned_needs)
		topic_data["unplanned_needs"] = unplanned_needs
	
	return {
		"success": True,
		"needs_by_topic": needs_by_topic,
		"plans_by_topic": plans_by_topic,
		"existing_plans": plans,
		"from_date": from_date,
		"to_date": to_date
	}

