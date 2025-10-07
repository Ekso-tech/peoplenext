# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class EmployeeFoodOrder(Document):
	pass

def on_doctype_update():
	frappe.db.add_index("Employee Food Order", ["employee", "date", "status"])