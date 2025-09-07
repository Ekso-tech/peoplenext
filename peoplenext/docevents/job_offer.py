import frappe
from frappe.www.printview import get_html_and_style
from frappe.twofactor import get_otpsecret_for_
import pyotp


def on_update(doc, method):
	if doc.status == "Awaiting Response":
		job_offer_acceptance = frappe.db.get_value("Job Offer Acceptance", {"job_offer": doc.name})
		if not job_offer_acceptance:
			html = get_html_and_style(doc="Job Offer", name=doc.job_offer, print_format="Job Offer")
			frappe.get_doc({
				"doctype": "Job Offer Acceptance",
				"job_offer": doc.name,
				"status": "Awaiting Response",
				"offer_details": html.get("html")
			}).insert(True)
		else:
			doc = frappe.get_doc("Job Offer Acceptance", job_offer_acceptance)
			html = get_html_and_style(doc="Job Offer", name=doc.job_offer, print_format="Job Offer")
			doc.offer_details = html.get("html")
			doc.save(True)
		token = generate_otp(doc)
		frappe.sendmail(
			recipients=doc.email,
			subject="OTP for Job Offer",
			message=f"Your OTP for Job Offer is {token}",
		)

def generate_otp(doc):
	if not frappe.db.get_value("OTP Request", {"ref_doctype": doc.doctype, "ref_docname": doc.name}):
		otp_secret = get_otpsecret_for_(doc.name)
		token = int(pyotp.TOTP(otp_secret).now())		
		while len(str(token)) != 6:
			token = int(pyotp.TOTP(otp_secret).now())
		return token
	return None