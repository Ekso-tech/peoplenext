import frappe
from frappe.www.printview import get_html_and_style
from peoplenext.api.print_format import validate_hash

@frappe.whitelist(allow_guest=True)
def get_job_offer(offer_id):
	doc = frappe.get_all("Job Offer Acceptance", filters={"job_offer": offer_id}, fields=["*"])
	if doc:
		doc = doc[0]
		frappe.flags.ignore_print_permissions = True
		html = get_html_and_style(doc="Job Offer", name=doc.job_offer, print_format="Job Offer")
		doc.offer_details = html.get("html")
	else:
		doc = frappe._dict()
	return doc