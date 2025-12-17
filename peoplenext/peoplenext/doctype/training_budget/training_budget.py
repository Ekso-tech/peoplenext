# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class TrainingBudget(Document):
	def validate(self):
		self.validate_dates()
		self.calculate_totals()
		self.validate_approvals()
		self.calculate_variance()
	
	def validate_dates(self):
		"""Validate date range"""
		if self.from_date and self.to_date:
			if self.from_date > self.to_date:
				frappe.throw(_("From Date cannot be greater than To Date"))
	
	def calculate_totals(self):
		"""Calculate budget totals"""
		self.total_estimated_budget = sum([flt(d.estimated_amount) for d in self.budget_items])
		self.total_actual_spent = sum([flt(d.actual_amount) for d in self.budget_items])
		
		if self.total_estimated_budget > 0:
			self.budget_utilization_percentage = (self.total_actual_spent / self.total_estimated_budget) * 100
	
	def calculate_variance(self):
		"""Calculate variance for each budget item"""
		for item in self.budget_items:
			item.variance = flt(item.actual_amount) - flt(item.estimated_amount)
		
		self.total_variance = self.total_actual_spent - self.total_estimated_budget
	
	def validate_approvals(self):
		"""Validate approval workflow"""
		if self.hr_approval and not self.hr_approved_by:
			self.hr_approved_by = frappe.session.user
			self.hr_approval_date = frappe.utils.today()
		
		if self.wtd_approval and not self.wtd_approved_by:
			self.wtd_approved_by = frappe.session.user
			self.wtd_approval_date = frappe.utils.today()
		
		if self.vpca_approval and not self.vpca_approved_by:
			self.vpca_approved_by = frappe.session.user
			self.vpca_approval_date = frappe.utils.today()
	
	def on_submit(self):
		"""Actions on submit"""
		if not (self.hr_approval and self.wtd_approval and self.vpca_approval):
			frappe.throw(_("Budget must be approved by HR, WTD, and VPCA before submission"))
		
		self.status = "Approved"


@frappe.whitelist()
def approve_training_budget(docname, approval_type):
	"""Approve training budget - HR, WTD, or VPCA approval"""
	doc = frappe.get_doc("Training Budget", docname)
	
	if approval_type == "hr":
		doc.hr_approval = 1
		doc.hr_approved_by = frappe.session.user
		doc.hr_approval_date = frappe.utils.today()
		doc.status = "Pending Approval"
	elif approval_type == "wtd":
		if not doc.hr_approval:
			frappe.throw(_("HR approval is required before WTD approval"))
		doc.wtd_approval = 1
		doc.wtd_approved_by = frappe.session.user
		doc.wtd_approval_date = frappe.utils.today()
	elif approval_type == "vpca":
		if not doc.hr_approval or not doc.wtd_approval:
			frappe.throw(_("HR and WTD approvals are required before VPCA approval"))
		doc.vpca_approval = 1
		doc.vpca_approved_by = frappe.session.user
		doc.vpca_approval_date = frappe.utils.today()
		doc.status = "Approved"
	
	doc.save()
	frappe.msgprint(_("Training budget approved successfully"))
	return doc


@frappe.whitelist()
def update_actual_expenses(budget_name):
	"""Update actual expenses from training events"""
	budget = frappe.get_doc("Training Budget", budget_name)
	
	# Get all training events in the budget period
	training_events = frappe.get_all(
		"Training Event",
		filters={
			"training_date": ["between", [budget.from_date, budget.to_date]],
			"status": "Completed"
		},
		fields=["name", "total_cost", "trainer_cost", "material_cost", "travel_cost", 
		        "accommodation_cost", "food_cost", "other_cost"]
	)
	
	# Calculate actual expenses
	expense_map = {
		"Trainer Fee": 0,
		"Training Materials": 0,
		"Travel & Transportation": 0,
		"Accommodation": 0,
		"Food & Refreshments": 0,
		"Other": 0
	}
	
	for event in training_events:
		expense_map["Trainer Fee"] += flt(event.trainer_cost)
		expense_map["Training Materials"] += flt(event.material_cost)
		expense_map["Travel & Transportation"] += flt(event.travel_cost)
		expense_map["Accommodation"] += flt(event.accommodation_cost)
		expense_map["Food & Refreshments"] += flt(event.food_cost)
		expense_map["Other"] += flt(event.other_cost)
	
	# Update budget items
	for item in budget.budget_items:
		if item.expense_type in expense_map:
			item.actual_amount = expense_map[item.expense_type]
	
	budget.calculate_totals()
	budget.calculate_variance()
	budget.save()
	
	frappe.msgprint(_("Actual expenses updated successfully"))
	return budget


@frappe.whitelist()
def get_budget_utilization_report(filters=None):
	"""Get budget utilization report"""
	filters = filters or {}
	
	query = """
		SELECT 
			tb.name as budget_id,
			tb.fiscal_year,
			tb.department,
			tb.from_date,
			tb.to_date,
			tb.total_estimated_budget,
			tb.total_actual_spent,
			tb.total_variance,
			tb.budget_utilization_percentage,
			tb.status
		FROM `tabTraining Budget` tb
		WHERE tb.docstatus = 1
	"""
	
	conditions = []
	values = {}
	
	if filters.get("fiscal_year"):
		conditions.append("tb.fiscal_year = %(fiscal_year)s")
		values["fiscal_year"] = filters.get("fiscal_year")
	
	if filters.get("department"):
		conditions.append("tb.department = %(department)s")
		values["department"] = filters.get("department")
	
	if conditions:
		query += " AND " + " AND ".join(conditions)
	
	query += " ORDER BY tb.from_date DESC"
	
	data = frappe.db.sql(query, values, as_dict=True)
	return data


@frappe.whitelist()
def check_budget_availability(amount, department=None, fiscal_year=None):
	"""Check if budget is available for a training"""
	# Get active budget
	filters = {
		"status": "Approved",
		"docstatus": 1,
		"from_date": ["<=", frappe.utils.today()],
		"to_date": [">=", frappe.utils.today()]
	}
	
	if department:
		filters["department"] = department
	
	if fiscal_year:
		filters["fiscal_year"] = fiscal_year
	
	budgets = frappe.get_all(
		"Training Budget",
		filters=filters,
		fields=["name", "total_estimated_budget", "total_actual_spent"]
	)
	
	if not budgets:
		return {
			"available": False,
			"message": _("No active budget found for the specified criteria")
		}
	
	budget = budgets[0]
	available_budget = flt(budget.total_estimated_budget) - flt(budget.total_actual_spent)
	
	if available_budget >= flt(amount):
		return {
			"available": True,
			"budget_name": budget.name,
			"available_amount": available_budget,
			"message": _("Budget available")
		}
	else:
		return {
			"available": False,
			"budget_name": budget.name,
			"available_amount": available_budget,
			"message": _("Insufficient budget. Available: {0}, Required: {1}").format(available_budget, amount)
		}

