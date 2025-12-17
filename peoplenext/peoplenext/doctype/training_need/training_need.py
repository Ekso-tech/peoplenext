# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class TrainingNeed(Document):
	def validate(self):
		self.validate_approvals()
		self.update_status()
	
	def validate_approvals(self):
		"""Validate approval workflow"""
		if self.hod_approval and not self.hod_approved_by:
			self.hod_approved_by = frappe.session.user
			self.hod_approval_date = frappe.utils.today()
		
		if self.hr_approval and not self.hr_approved_by:
			self.hr_approved_by = frappe.session.user
			self.hr_approval_date = frappe.utils.today()
	
	def update_status(self):
		"""Update status based on approvals"""
		if self.status == "Draft":
			if self.hod_approval and self.hr_approval:
				self.status = "Approved"
			elif self.hod_approval and not self.hr_approval:
				self.status = "Pending HR Approval"
			elif not self.hod_approval:
				self.status = "Pending HOD Approval"
	
	def on_submit(self):
		"""Actions on submit"""
		if not self.hod_approval or not self.hr_approval:
			frappe.throw(_("Training need must be approved by both HOD and HR before submission"))


@frappe.whitelist()
def approve_training_need(docname, approval_type):
	"""Approve training need - HOD or HR approval"""
	doc = frappe.get_doc("Training Need", docname)
	
	if approval_type == "hod":
		doc.hod_approval = 1
		doc.hod_approved_by = frappe.session.user
		doc.hod_approval_date = frappe.utils.today()
		doc.status = "Pending HR Approval"
	elif approval_type == "hr":
		if not doc.hod_approval:
			frappe.throw(_("HOD approval is required before HR approval"))
		doc.hr_approval = 1
		doc.hr_approved_by = frappe.session.user
		doc.hr_approval_date = frappe.utils.today()
		doc.status = "Approved"
	
	doc.save()
	frappe.msgprint(_("Training need approved successfully"))
	return doc


@frappe.whitelist()
def reject_training_need(docname, reason=None):
	"""Reject training need"""
	doc = frappe.get_doc("Training Need", docname)
	doc.status = "Rejected"
	if reason:
		doc.add_comment("Comment", f"Rejected: {reason}")
	doc.save()
	frappe.msgprint(_("Training need rejected"))
	return doc


@frappe.whitelist()
def get_consolidated_needs(filters=None):
	"""Get consolidated training needs for planning"""
	filters = filters or {}
	
	needs = frappe.get_all(
		"Training Need",
		filters={
			"status": "Approved",
			**filters
		},
		fields=[
			"name", "training_topic", "employee", "employee_name", 
			"department", "priority", "training_category", 
			"preferred_timeframe", "estimated_cost", "number_of_participants"
		],
		order_by="priority desc, need_identified_date"
	)
	
	return needs

