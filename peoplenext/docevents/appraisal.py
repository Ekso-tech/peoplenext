import frappe
from frappe.core.doctype.user_permission.user_permission import insert_user_perm

def before_save(self, method):
	if not self.custom_l1_approval or not self.custom_l2_approval:
		employee_doc = frappe.get_doc("Employee", self.employee)
		if not self.custom_l1_approval and employee_doc.appraisal_approver:
			self.custom_l1_approval = employee_doc.appraisal_approver
			insert_user_perm(user=self.custom_l1_approval, doctype=self.doctype, docname=self.name)
		if not self.custom_l2_approval and employee_doc.department:
			department_doc = frappe.get_cached_doc("Department", employee_doc.department)
			self.custom_l2_approval = department_doc.appraisal_approver
			if self.custom_l2_approval:
				insert_user_perm(user=self.custom_l2_approval, doctype=self.doctype, docname=self.name)