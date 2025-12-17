# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


@frappe.whitelist()
def get_pending_hr_approvals():
	"""Get count of pending HR approvals for Training Plan, Training Budget, and Training Event"""
	user_roles = frappe.get_roles()
	
	# Check if user has HR role
	if not any(role in ["HR Manager", "HR User"] for role in user_roles):
		return {
			"training_plan": 0,
			"training_budget": 0,
			"training_event": 0,
			"total": 0
		}
	
	# Training Plan - Pending Approval status and not approved by Head HR
	training_plan_count = frappe.db.count("Training Plan", {
		"status": "Pending Approval",
		"head_hr_approval": 0,
		"docstatus": 0
	})
	
	# Training Budget - Needs HR approval (not approved yet)
	training_budget_count = frappe.db.count("Training Budget", {
		"hr_approval": 0,
		"docstatus": 0
	})
	
	# Training Event - Needs HR approval (not approved yet)
	training_event_count = frappe.db.count("Training Event", {
		"hr_approval": 0,
		"docstatus": 0
	})
	
	total = training_plan_count + training_budget_count + training_event_count
	
	return {
		"training_plan": training_plan_count,
		"training_budget": training_budget_count,
		"training_event": training_event_count,
		"total": total
	}


@frappe.whitelist()
def get_pending_wtd_approvals():
	"""Get count of pending WTD approvals for Training Budget and Training Event"""
	user_roles = frappe.get_roles()
	
	# Check if user has WTD role
	if "WTD" not in user_roles:
		return {
			"training_budget": 0,
			"training_event": 0,
			"total": 0
		}
	
	# Training Budget - HR approved but WTD not approved
	training_budget_count = frappe.db.count("Training Budget", {
		"hr_approval": 1,
		"wtd_approval": 0,
		"docstatus": 0
	})
	
	# Training Event - HR approved but WTD not approved
	training_event_count = frappe.db.count("Training Event", {
		"hr_approval": 1,
		"wtd_approval": 0,
		"docstatus": 0
	})
	
	total = training_budget_count + training_event_count
	
	return {
		"training_budget": training_budget_count,
		"training_event": training_event_count,
		"total": total
	}


@frappe.whitelist()
def get_pending_vpca_approvals():
	"""Get count of pending VPCA approvals for Training Budget and Training Event"""
	user_roles = frappe.get_roles()
	
	# Check if user has VPCA role
	if "VPCA" not in user_roles:
		return {
			"training_budget": 0,
			"training_event": 0,
			"total": 0
		}
	
	# Training Budget - HR and WTD approved but VPCA not approved
	training_budget_count = frappe.db.count("Training Budget", {
		"hr_approval": 1,
		"wtd_approval": 1,
		"vpca_approval": 0,
		"docstatus": 0
	})
	
	# Training Event - HR and WTD approved but VPCA not approved
	training_event_count = frappe.db.count("Training Event", {
		"hr_approval": 1,
		"wtd_approval": 1,
		"vpca_approval": 0,
		"docstatus": 0
	})
	
	total = training_budget_count + training_event_count
	
	return {
		"training_budget": training_budget_count,
		"training_event": training_event_count,
		"total": total
	}


@frappe.whitelist()
def get_pending_approvals_for_user():
	"""Get all pending approvals for the current user based on their role"""
	user_roles = frappe.get_roles()
	
	result = {
		"total": 0,
		"breakdown": {}
	}
	
	# Check HR approvals
	if any(role in ["HR Manager", "HR User"] for role in user_roles):
		hr_approvals = get_pending_hr_approvals()
		result["breakdown"]["hr"] = hr_approvals
		result["total"] += hr_approvals.get("total", 0)
	
	# Check WTD approvals
	if "WTD" in user_roles:
		wtd_approvals = get_pending_wtd_approvals()
		result["breakdown"]["wtd"] = wtd_approvals
		result["total"] += wtd_approvals.get("total", 0)
	
	# Check VPCA approvals
	if "VPCA" in user_roles:
		vpca_approvals = get_pending_vpca_approvals()
		result["breakdown"]["vpca"] = vpca_approvals
		result["total"] += vpca_approvals.get("total", 0)
	
	return result


@frappe.whitelist()
def create_or_update_training_role_profiles():
	"""Create or update role profiles for Training module (HR, WTD, VPCA)"""
	from peoplenext.setup import create_training_role_profiles
	
	try:
		create_training_role_profiles()
		return {
			"success": True,
			"message": _("Role profiles created/updated successfully for Training HR, Training WTD, and Training VPCA.")
		}
	except Exception as e:
		frappe.log_error(f"Error creating/updating role profiles: {str(e)}", "Role Profile API Error")
		return {
			"success": False,
			"message": _("Error creating/updating role profiles: {0}").format(str(e))
		}

