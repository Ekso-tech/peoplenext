# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class JobOfferAcceptance(Document):
	def validate(self):
		if not self.status:
			return
		if not self.otp:
			frappe.throw("Please enter the OTP shared to your mail")
		else:
			self.validate_otp()
			
	def on_update(self):
		if self.has_value_changed("status") and self.status:
			job_offer = frappe.get_doc("Job Offer", self.job_offer)
			job_offer.status = self.status
			job_offer.save(True)
			job_offer.add_comment("Comment", "Accepted by User via Job Acceptance Form")

	def validate_otp(self):
		otp = frappe.db.get_value("OTP Request", {"ref_doctype": "Job Offer", "ref_docname": self.job_offer})
		if otp and str(otp) != str(self.otp):
			frappe.throw("Invalid OTP")