# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class TrainingPlan(Document):
	def validate(self):
		self.validate_month_year()
		self.validate_dates()
		self.calculate_totals()
		self.validate_approvals()
	
	def validate_month_year(self):
		"""Validate that plan month and year are set"""
		if not self.plan_month:
			frappe.throw(_("Plan Month is required"))
		if not self.plan_year:
			frappe.throw(_("Plan Year is required"))
	
	def validate_dates(self):
		"""Validate date range"""
		if self.training_date and self.training_to_date:
			if self.training_date > self.training_to_date:
				frappe.throw(_("Training From Date cannot be greater than Training To Date"))
	
	def calculate_totals(self):
		"""Calculate summary totals"""
		# Count training plans (each plan is one training)
		self.total_trainings = 1
		
		# Calculate participants from participants child table
		self.total_participants = len(self.participants) if self.participants else 0
		
		# Calculate total training hours from duration_hours
		self.total_training_hours = flt(self.duration_hours or 0)
		
		# Get estimated budget from linked training needs in participants
		total_budget = 0
		if self.participants:
			need_ids = set()
			for participant in self.participants:
				if participant.training_need:
					need_ids.add(participant.training_need)
			
			for need_id in need_ids:
				try:
					need = frappe.get_doc("Training Need", need_id)
					total_budget += flt(need.estimated_cost or 0)
				except frappe.DoesNotExistError:
					pass
		self.estimated_budget = total_budget
	
	def validate_approvals(self):
		"""Validate approval workflow"""
		# If workflow state is Approved, ensure approval fields are set
		if hasattr(self, 'workflow_state') and self.workflow_state == "Approved":
			if not self.head_hr_approved_by:
				self.head_hr_approved_by = frappe.session.user
				self.head_hr_approval_date = frappe.utils.today()
			self.head_hr_approval = 1
		# If status is Approved (for backward compatibility)
		elif self.status == "Approved" and not self.head_hr_approved_by:
			self.head_hr_approved_by = frappe.session.user
			self.head_hr_approval_date = frappe.utils.today()
			self.head_hr_approval = 1
		# If workflow state is Correction Required, reset approval
		elif hasattr(self, 'workflow_state') and self.workflow_state == "Correction Required":
			self.head_hr_approval = 0
	
	def on_submit(self):
		"""Actions on submit"""
		# Check if approved via workflow or direct approval
		workflow_approved = hasattr(self, 'workflow_state') and self.workflow_state == "Approved"
		if not workflow_approved and not self.head_hr_approval:
			frappe.throw(_("Training plan must be approved by Head HR before submission"))
		
		# Update status of linked training needs from participants
		if self.participants:
			need_ids = set()
			for participant in self.participants:
				if participant.training_need:
					need_ids.add(participant.training_need)
			
			for need_id in need_ids:
				try:
					need = frappe.get_doc("Training Need", need_id)
					need.status = "Planned"
					need.save(ignore_permissions=True)
				except frappe.DoesNotExistError:
					pass  # Skip if need doesn't exist
		
		# Ensure status is set to Approved
		if workflow_approved:
			self.status = "Approved"


@frappe.whitelist()
def approve_training_plan(docname, remarks=None):
	"""Approve training plan by Head HR - Workflow action handler"""
	doc = frappe.get_doc("Training Plan", docname)
	
	# Set approval fields
	doc.head_hr_approval = 1
	doc.head_hr_approved_by = frappe.session.user
	doc.head_hr_approval_date = frappe.utils.today()
	if remarks:
		doc.head_hr_remarks = remarks
		# Add remarks as a comment
		doc.add_comment(
			comment_type="Comment",
			text=f"<b>Approval Remarks:</b><br>{remarks}"
		)
	
	# Check if workflow is active
	workflow_name = frappe.db.get_value("Workflow", {"document_type": "Training Plan", "is_active": 1}, "name")
	if workflow_name:
		# Save approval fields first
		doc.save()
		# Apply workflow action using Frappe's workflow API
		from frappe.model.workflow import apply_workflow
		try:
			apply_workflow(doc, "Approve")
			frappe.db.commit()
		except Exception as e:
			frappe.log_error(f"Error applying workflow action: {str(e)}", "Training Plan Workflow")
			# Fallback to direct status update
			doc.status = "Approved"
			doc.save()
			frappe.db.commit()
	else:
		# Fallback to direct status update if no workflow
		doc.status = "Approved"
		doc.save()
		frappe.db.commit()
	
	frappe.msgprint(_("Training plan approved successfully"))
	return doc


@frappe.whitelist()
def send_for_modification(docname, review):
	"""Send training plan back for modification by Head HR with review comments - Workflow action handler"""
	if not review or not review.strip():
		frappe.throw(_("Review/Remarks are required when sending plan for modification"))
	
	doc = frappe.get_doc("Training Plan", docname)
	
	# Set review remarks
	doc.head_hr_remarks = review
	
	# Add correction remarks as a comment
	doc.add_comment(
		comment_type="Comment",
		text=f"<b>Correction Required - Remarks:</b><br>{review}"
	)
	
	# Reset approval status
	doc.head_hr_approval = 0
	doc.head_hr_approved_by = None
	doc.head_hr_approval_date = None
	
	# Check if workflow is active
	workflow_name = frappe.db.get_value("Workflow", {"document_type": "Training Plan", "is_active": 1}, "name")
	if workflow_name:
		# Save remarks and reset approval first
		doc.save()
		# Apply workflow action using Frappe's workflow API
		from frappe.model.workflow import apply_workflow
		try:
			apply_workflow(doc, "Request Correction")
			frappe.db.commit()
		except Exception as e:
			frappe.log_error(f"Error applying workflow action: {str(e)}", "Training Plan Workflow")
			# Fallback to direct status update
			doc.status = "Correction Required"
			doc.save()
			frappe.db.commit()
	else:
		# Fallback to direct status update if no workflow
		doc.status = "Correction Required"
		doc.save()
		frappe.db.commit()
	
	frappe.msgprint(_("Training plan sent back for modification. Review comments have been saved."))
	return doc


@frappe.whitelist()
def get_approved_training_needs(consolidate_by_topic=False):
	"""Get approved training needs for creating training plan
	
	Args:
		consolidate_by_topic: If True, group needs by training_topic and consolidate
	"""
	filters = {"status": "Approved"}
	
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
	
	if consolidate_by_topic:
		# Group needs by training_topic
		consolidated = {}
		for need in needs:
			topic = need.training_topic
			if topic not in consolidated:
				consolidated[topic] = {
					"training_topic": topic,
					"training_category": need.training_category,
					"consolidated_needs": [need.name],
					"employee_count": 1,
					"employees": [{"employee": need.employee, "employee_name": need.employee_name}],
					"departments": [need.department] if need.department else [],
					"total_estimated_cost": flt(need.estimated_cost),
					"preferred_duration": need.preferred_duration,
					"highest_priority": need.priority
				}
			else:
				consolidated[topic]["consolidated_needs"].append(need.name)
				consolidated[topic]["employee_count"] += 1
				if need.employee:
					consolidated[topic]["employees"].append({
						"employee": need.employee,
						"employee_name": need.employee_name
					})
				if need.department and need.department not in consolidated[topic]["departments"]:
					consolidated[topic]["departments"].append(need.department)
				consolidated[topic]["total_estimated_cost"] += flt(need.estimated_cost)
				# Keep highest priority
				if need.priority and consolidated[topic]["highest_priority"]:
					priority_order = {"Urgent": 4, "High": 3, "Medium": 2, "Low": 1}
					if priority_order.get(need.priority, 0) > priority_order.get(consolidated[topic]["highest_priority"], 0):
						consolidated[topic]["highest_priority"] = need.priority
		
		# Convert to list format
		result = []
		for topic, data in consolidated.items():
			result.append({
				"name": data["consolidated_needs"][0],  # Primary need ID
				"training_topic": data["training_topic"],
				"training_category": data["training_category"],
				"department": ", ".join(data["departments"]) if data["departments"] else None,
				"estimated_cost": data["total_estimated_cost"],
				"number_of_participants": data["employee_count"],
				"preferred_duration": data["preferred_duration"],
				"priority": data["highest_priority"],
				"consolidated_needs": ",".join(data["consolidated_needs"]),  # Comma-separated IDs
				"employee_count": data["employee_count"],
				"employees": data["employees"],
				"is_consolidated": True
			})
		
		return result
	else:
		# Return individual needs
		return needs


@frappe.whitelist()
def create_training_events_from_plan(plan_name):
	"""Create training events from approved training plan"""
	plan = frappe.get_doc("Training Plan", plan_name)
	
	if plan.status != "Approved":
		frappe.throw(_("Training plan must be approved before creating training events"))
	
	# Validate required fields
	if not plan.training_topic:
		frappe.throw(_("Training Topic is required to create training event"))
	if not plan.training_date:
		frappe.throw(_("Training Date is required to create training event"))
	if not plan.participants or len(plan.participants) == 0:
		frappe.throw(_("At least one participant is required to create training event"))
	
	# Check if training event already exists for this plan
	existing = frappe.db.exists("Training Event", {
		"training_plan": plan.name
	})
	
	if existing:
		frappe.msgprint(_("Training event already exists for this plan: {0}").format(existing))
		return [existing]
	
	# Build event description/title with batch info if available
	event_title = plan.training_topic or "Training Event"
	if plan.batch_number:
		event_title = f"{event_title} - Batch {plan.batch_number}"
	
	event = frappe.get_doc({
		"doctype": "Training Event",
		"training_plan": plan.name,
		"training_topic": plan.training_topic,
		"training_category": plan.training_category,
		"training_date": plan.training_date,
		"training_to_date": plan.training_to_date or plan.training_date,
		"training_time_from": plan.training_time_from,
		"training_time_to": plan.training_time_to,
		"duration_hours": plan.duration_hours,
		"trainer_name": plan.trainer_name,
		"trainer_type": plan.trainer_type,
		"department": plan.department,
		"venue": plan.venue,
		"status": "Scheduled"
	})
	
	# Add batch number to description if available
	if plan.batch_number:
		if hasattr(event, 'description'):
			event.description = f"Batch {plan.batch_number} of {plan.training_topic}"
		elif hasattr(event, 'training_description'):
			event.training_description = f"Batch {plan.batch_number} of {plan.training_topic}"
	
	# Add participants from participants child table
	if plan.participants:
		employees_added = set()  # To avoid duplicates
		for participant in plan.participants:
			if participant.employee and participant.employee not in employees_added:
				event.append("participants", {
					"employee": participant.employee,
					"employee_name": participant.employee_name,
					"department": participant.department,
					"confirmation_status": participant.confirmation_status or "Pending"
				})
				employees_added.add(participant.employee)
	
	try:
		event.insert()
		frappe.db.commit()
		frappe.msgprint(_("Created training event: {0}").format(event.name))
		return [event.name]
	except Exception as e:
		frappe.log_error(f"Error creating training event from plan {plan_name}: {str(e)}", "Training Event Creation")
		frappe.throw(_("Error creating training event: {0}").format(str(e)))

