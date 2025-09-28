import frappe

from frappe.core.doctype.user_permission.user_permission import insert_user_perm

def on_update(self, method):
	if self.appraisal_approver and self.has_value_changed("appraisal_approver"):
		insert_user_perm(user=self.appraisal_approver, doctype=self.doctype, docname=self.name)