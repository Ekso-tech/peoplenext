# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import now_datetime, getdate, add_days, get_first_day, get_last_day
from datetime import datetime, timedelta


@frappe.whitelist()
def request_token_booking(employee, coupon_type, start_date, end_date):
	"""Request token booking for a date range"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to request token booking."))
	
	# Validate employee
	if not frappe.db.exists("Employee", employee):
		frappe.throw(_("Invalid employee"))
	
	# Create token booking request
	booking = frappe.get_doc({
		"doctype": "Coupon Token Booking",
		"employee": employee,
		"coupon_type": coupon_type,
		"start_date": start_date,
		"end_date": end_date,
		"status": "Pending"
	})
	
	try:
		booking.insert(ignore_permissions=True)
		frappe.db.commit()
		
		return {
			"success": True,
			"message": _("Token booking request created successfully!"),
			"booking_name": booking.name
		}
	except Exception as e:
		frappe.log_error(f"Error creating token booking: {str(e)}", "Token Booking Request")
		frappe.throw(_("Error creating token booking: {0}").format(str(e)))


@frappe.whitelist()
def issue_token_booking(booking_name):
	"""Issue tokens for a booking request (Admin function)"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to issue tokens."))
	
	# Check if user has admin permissions
	if "System Manager" not in frappe.get_roles() and "Canteen Admin" not in frappe.get_roles():
		frappe.throw(_("You do not have permission to issue tokens."))
	
	try:
		booking = frappe.get_doc("Coupon Token Booking", booking_name)
		
		if booking.status != "Pending":
			frappe.throw(_("Token booking is not in Pending status"))
		
		# Issue tokens
		tokens_created = booking.issue_tokens()
		frappe.db.commit()
		
		return {
			"success": True,
			"message": _("Tokens issued successfully!"),
			"token_number": booking.token_number,
			"tokens_count": len(tokens_created),
			"tokens": tokens_created
		}
	except Exception as e:
		frappe.log_error(f"Error issuing tokens: {str(e)}", "Token Issuance")
		frappe.throw(_("Error issuing tokens: {0}").format(str(e)))


@frappe.whitelist()
def redeem_token_by_code(token_code):
	"""Redeem a token by token code"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to redeem token."))
	
	# Find token
	token = frappe.db.get_value(
		"Coupon Token",
		{"token_code": token_code, "status": "Issued"},
		"name"
	)
	
	if not token:
		frappe.throw(_("Invalid or already redeemed token code."))
	
	try:
		token_doc = frappe.get_doc("Coupon Token", token)
		result = token_doc.redeem()
		frappe.db.commit()
		
		return result
	except Exception as e:
		frappe.log_error(f"Error redeeming token: {str(e)}", "Token Redemption")
		frappe.throw(_("Error redeeming token: {0}").format(str(e)))


@frappe.whitelist()
def redeem_token_by_number(token_number, token_date=None):
	"""Redeem a token by token number and date"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to redeem token."))
	
	if not token_date:
		token_date = getdate()
	
	# Find token
	token = frappe.db.get_value(
		"Coupon Token",
		{
			"token_number": token_number,
			"token_date": token_date,
			"status": "Issued"
		},
		"name"
	)
	
	if not token:
		frappe.throw(_("Invalid token number or date, or token already redeemed."))
	
	try:
		token_doc = frappe.get_doc("Coupon Token", token)
		result = token_doc.redeem()
		frappe.db.commit()
		
		return result
	except Exception as e:
		frappe.log_error(f"Error redeeming token: {str(e)}", "Token Redemption")
		frappe.throw(_("Error redeeming token: {0}").format(str(e)))


@frappe.whitelist()
def get_pending_token_bookings():
	"""Get all pending token booking requests (Admin function)"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to view token bookings."))
	
	# Check if user has admin permissions
	if "System Manager" not in frappe.get_roles() and "Canteen Admin" not in frappe.get_roles():
		frappe.throw(_("You do not have permission to view token bookings."))
	
	bookings = frappe.get_all(
		"Coupon Token Booking",
		filters={"status": "Pending"},
		fields=["name", "employee", "employee_name", "department", "company", 
				"coupon_type", "start_date", "end_date", "request_date", "request_time"],
		order_by="request_date desc, request_time desc"
	)
	
	return {
		"success": True,
		"bookings": bookings
	}


@frappe.whitelist()
def get_my_token_bookings():
	"""Get all token bookings for the current user"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to view your token bookings."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		return {"bookings": []}
	
	bookings = frappe.get_all(
		"Coupon Token Booking",
		filters={"employee": employee},
		fields=["name", "coupon_type", "start_date", "end_date", "status", 
				"token_number", "tokens_issued", "request_date"],
		order_by="request_date desc"
	)
	
	# Get token details for each booking
	for booking in bookings:
		if booking.token_number:
			tokens = frappe.get_all(
				"Coupon Token",
				filters={"token_booking": booking.name},
				fields=["name", "token_code", "token_date", "status"],
				order_by="token_date"
			)
			booking["tokens"] = tokens
	
	return {
		"success": True,
		"bookings": bookings
	}


@frappe.whitelist()
def get_tokens_for_date(date=None):
	"""Get all tokens for a specific date (Admin function)"""
	if not date:
		date = getdate()
	
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to view tokens."))
	
	# Check if user has admin permissions
	if "System Manager" not in frappe.get_roles() and "Canteen Admin" not in frappe.get_roles():
		frappe.throw(_("You do not have permission to view tokens."))
	
	tokens = frappe.get_all(
		"Coupon Token",
		filters={
			"token_date": date,
			"status": ["in", ["Issued", "Redeemed"]]
		},
		fields=["name", "employee", "employee_name", "department", "company",
				"token_number", "token_code", "coupon_type", "status",
				"issued_at", "redeemed_at"],
		order_by="status, employee_name"
	)
	
	# Count statistics
	issued_count = len([t for t in tokens if t.status == "Issued"])
	redeemed_count = len([t for t in tokens if t.status == "Redeemed"])
	
	return {
		"success": True,
		"date": str(date),
		"tokens": tokens,
		"statistics": {
			"total": len(tokens),
			"issued": issued_count,
			"redeemed": redeemed_count
		}
	}


@frappe.whitelist()
def cancel_token_booking(booking_name, cancellation_reason=None):
	"""Cancel a token booking"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to cancel token booking."))
	
	try:
		booking = frappe.get_doc("Coupon Token Booking", booking_name)
		
		# Verify ownership (unless admin)
		employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
		if booking.employee != employee and "System Manager" not in frappe.get_roles() and "Canteen Admin" not in frappe.get_roles():
			frappe.throw(_("You can only cancel your own token bookings."))
		
		# Only allow cancellation if status is Pending or Issued
		if booking.status not in ["Pending", "Issued"]:
			frappe.throw(_("Cannot cancel token booking with status: {0}").format(booking.status))
		
		# Cancel booking
		booking.status = "Cancelled"
		if cancellation_reason:
			booking.verification_notes = cancellation_reason
		booking.save(ignore_permissions=True)
		
		# Cancel all associated tokens that are not yet redeemed
		if booking.token_number:
			tokens = frappe.get_all(
				"Coupon Token",
				filters={
					"token_booking": booking.name,
					"status": "Issued"
				},
				fields=["name", "token_date"]
			)
			
			cancelled_dates = []
			for token in tokens:
				token_doc = frappe.get_doc("Coupon Token", token.name)
				token_doc.status = "Cancelled"
				token_doc.save(ignore_permissions=True)
				cancelled_dates.append(token.token_date)
			
			# Check for sudden drop alerts for each date
			for date in set(cancelled_dates):
				check_sudden_drop_alert(date)
		
		frappe.db.commit()
		
		return {
			"success": True,
			"message": _("Token booking cancelled successfully!")
		}
	except Exception as e:
		frappe.log_error(f"Error cancelling token booking: {str(e)}", "Token Booking Cancellation")
		frappe.throw(_("Error cancelling token booking: {0}").format(str(e)))


@frappe.whitelist()
def get_monthly_token_consolidation(month=None, year=None):
	"""Generate monthly consolidation report for token payments"""
	if not month or not year:
		# Default to current month
		today = getdate()
		month = today.month
		year = today.year
	else:
		# Convert to integers (they come as strings from frontend)
		try:
			month = int(month)
			year = int(year)
		except (ValueError, TypeError):
			# If conversion fails, use current month
			today = getdate()
			month = today.month
			year = today.year
	
	# Get date range for the month
	start_date = get_first_day(f"{year}-{month:02d}-01")
	end_date = get_last_day(f"{year}-{month:02d}-01")
	
	# Get all tokens for the month
	tokens = frappe.get_all(
		"Coupon Token",
		filters={
			"token_date": ["between", [start_date, end_date]],
			"status": ["in", ["Issued", "Redeemed"]]
		},
		fields=["employee", "employee_name", "department", "company", 
				"coupon_type", "token_value", "token_date", "status"]
	)
	
	# Group by employee
	employee_summary = {}
	
	for token in tokens:
		emp_key = token.employee
		if emp_key not in employee_summary:
			employee_summary[emp_key] = {
				"employee": token.employee,
				"employee_name": token.employee_name,
				"department": token.department,
				"company": token.company,
				"subsidized_count": 0,
				"subsidized_amount": 0,
				"non_subsidized_count": 0,
				"non_subsidized_amount": 0,
				"total_amount": 0
			}
		
		if token.coupon_type == "Subsidized":
			employee_summary[emp_key]["subsidized_count"] += 1
			employee_summary[emp_key]["subsidized_amount"] += token.token_value or 0
		else:
			employee_summary[emp_key]["non_subsidized_count"] += 1
			employee_summary[emp_key]["non_subsidized_amount"] += token.token_value or 0
		
		employee_summary[emp_key]["total_amount"] += token.token_value or 0
	
	# Calculate totals
	total_subsidized = sum(emp["subsidized_amount"] for emp in employee_summary.values())
	total_non_subsidized = sum(emp["non_subsidized_amount"] for emp in employee_summary.values())
	total_amount = sum(emp["total_amount"] for emp in employee_summary.values())
	
	return {
		"month": month,
		"year": year,
		"start_date": str(start_date),
		"end_date": str(end_date),
		"employee_summary": list(employee_summary.values()),
		"totals": {
			"total_employees": len(employee_summary),
			"total_subsidized_amount": total_subsidized,
			"total_non_subsidized_amount": total_non_subsidized,
			"total_amount": total_amount
		}
	}


@frappe.whitelist()
def export_monthly_token_consolidation(month=None, year=None, format="CSV"):
	"""Export monthly token consolidation as CSV or PDF"""
	import csv
	from io import StringIO
	
	data = get_monthly_token_consolidation(month, year)
	
	if format.upper() == "CSV":
		# Generate CSV
		output = StringIO()
		writer = csv.writer(output)
		
		# Header
		writer.writerow([
			"Employee ID", "Employee Name", "Department", "Company",
			"Subsidized Count", "Subsidized Amount",
			"Non-Subsidized Count", "Non-Subsidized Amount",
			"Total Amount"
		])
		
		# Data rows
		for emp in data["employee_summary"]:
			writer.writerow([
				emp["employee"],
				emp["employee_name"],
				emp["department"],
				emp["company"],
				emp["subsidized_count"],
				emp["subsidized_amount"],
				emp["non_subsidized_count"],
				emp["non_subsidized_amount"],
				emp["total_amount"]
			])
		
		# Totals row
		writer.writerow([])
		writer.writerow([
			"TOTALS", "", "", "",
			"", data["totals"]["total_subsidized_amount"],
			"", data["totals"]["total_non_subsidized_amount"],
			data["totals"]["total_amount"]
		])
		
		# Get month and year from the returned data (already converted to int)
		export_month = data.get("month", month)
		export_year = data.get("year", year)
		
		return {
			"success": True,
			"csv_content": output.getvalue(),
			"filename": f"token_consolidation_{export_year}_{export_month:02d}.csv"
		}
	
	return {
		"success": False,
		"message": _("Unsupported format. Use CSV.")
	}


def check_sudden_drop_alert(date):
	"""Check for sudden drop in attendance and trigger alert"""
	config = frappe.get_single("Configuration")
	threshold = getattr(config, "sudden_drop_threshold", 30)
	
	# Count cancellations in the last hour
	one_hour_ago = now_datetime() - timedelta(hours=1)
	
	cancellations_count = frappe.db.count(
		"Coupon Token",
		filters={
			"token_date": date,
			"status": "Cancelled",
			"modified": [">=", one_hour_ago]
		}
	)
	
	if cancellations_count >= threshold:
		# Trigger alert to canteen admin
		frappe.publish_realtime(
			event="canteen_sudden_drop_alert",
			message={
				"date": str(date),
				"cancellations": cancellations_count,
				"threshold": threshold
			},
			user="Administrator"  # Send to admin users
		)
		
		# Log the alert
		frappe.log_error(
			f"Sudden drop alert: {cancellations_count} token cancellations in last hour for {date}",
			"Canteen Token Sudden Drop Alert"
		)

