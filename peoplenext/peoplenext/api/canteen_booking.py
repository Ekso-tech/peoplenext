# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import now_datetime, get_datetime, get_time
from datetime import datetime, timedelta


def get_canteen_config():
	"""Get canteen configuration settings"""
	return frappe.get_single("Configuration")


def validate_booking_time_window(food_items, date):
	"""Validate non-veg booking time window (6 AM - 10 AM)"""
	config = get_canteen_config()
	start_time = getattr(config, "non_veg_booking_start_time", "06:00")
	end_time = getattr(config, "non_veg_booking_end_time", "10:00")
	
	# Check if any food item is non-veg
	has_non_veg = False
	for food_item_id in food_items:
		food_item = frappe.get_doc("Food Item", food_item_id)
		if food_item.meal_type == "Non-Veg":
			has_non_veg = True
			break
	
	if not has_non_veg:
		return True  # No validation needed for veg items
	
	# Check current time
	current_time = get_time(now_datetime())
	try:
		# Handle None values
		if not start_time:
			start_time = "06:00:00"
		if not end_time:
			end_time = "10:00:00"
		
		# Ensure times are in correct format
		if isinstance(start_time, str) and start_time.count(':') == 1:
			start_time = start_time + ":00"
		if isinstance(end_time, str) and end_time.count(':') == 1:
			end_time = end_time + ":00"
		
		start_time_obj = get_time(start_time)
		end_time_obj = get_time(end_time)
		
		# If booking for today, check time window
		if date == frappe.utils.today():
			if current_time < start_time_obj or current_time > end_time_obj:
				frappe.throw(_("Non-veg meal bookings are only allowed between {0} and {1}").format(
					start_time, end_time
				))
	except (ValueError, TypeError) as e:
		# If time parsing fails, log error but don't block booking
		frappe.log_error(f"Error parsing time window (start: '{start_time}', end: '{end_time}'): {str(e)}", "Canteen Booking - Time Window Parse Error")
	
	return True


def get_food_item_cutoff_times(food_items, is_emergency=False):
	"""Get cutoff times from food items and return the minimum cutoff time"""
	cutoff_times = []
	
	for food_item_id in food_items:
		food_item = frappe.get_doc("Food Item", food_item_id)
		if is_emergency:
			cutoff_time = food_item.emergency_cutoff_time
		else:
			cutoff_time = food_item.cutoff_time
		
		if cutoff_time:
			cutoff_times.append(cutoff_time)
	
	# Return minimum cutoff time if any found, otherwise None
	if cutoff_times:
		# Convert to time objects and find minimum
		time_objects = []
		for ct in cutoff_times:
			if ct:
				try:
					# Use get_time to ensure consistent time object handling
					time_obj = get_time(ct)
					if time_obj:
						time_objects.append(time_obj)
				except (ValueError, TypeError) as e:
					# Fallback to manual parsing if get_time fails
					if hasattr(ct, 'strftime'):
						time_objects.append(ct)
					elif isinstance(ct, str):
						try:
							if ct.count(':') == 1:
								ct = ct + ":00"
							time_objects.append(datetime.strptime(ct, "%H:%M:%S").time())
						except (ValueError, TypeError):
							continue
		
		if time_objects:
			return min(time_objects)
	
	return None


def validate_cutoff_time(date, food_items=None, is_emergency=False):
	"""Validate if booking is within cutoff time from food items (strict time validation)
	
	The cutoff time means: bookings for a given date must be made before the cutoff time on that date.
	For early morning cutoffs (e.g., 03:00:00), if it's past the cutoff time today, 
	you cannot book for today anymore.
	
	Args:
		date: Booking date
		food_items: List of food item IDs
		is_emergency: Whether this is an emergency booking
		
	Returns:
		True if validation passes
		
	Raises:
		frappe.ValidationError if cutoff time has passed
	"""
	if not food_items:
		# If no food items provided, skip validation
		return True
	
	# Get minimum cutoff time from selected food items
	cutoff_time = get_food_item_cutoff_times(food_items, is_emergency)
	
	if not cutoff_time:
		# If no cutoff time found in food items, allow booking
		return True
	
	# Get current time and date
	current_datetime = now_datetime()
	current_time = current_datetime.time()
	current_date = frappe.utils.getdate(current_datetime)
	booking_date = frappe.utils.getdate(date)
	
	# Ensure cutoff_time is a proper time object for comparison
	# get_food_item_cutoff_times already returns a time object, but ensure it's comparable
	if not hasattr(cutoff_time, 'hour'):
		cutoff_time = get_time(cutoff_time)
	
	# Calculate days difference between booking date and current date
	days_diff = (booking_date - current_date).days
	
	# Only validate if booking is for today (days_diff == 0)
	# For future dates (days_diff > 0), allow booking as the cutoff hasn't passed yet for those dates
	if days_diff == 0:
		# Booking is for today - check if current time has passed the cutoff time
		# Using >= because if current time equals cutoff time, the cutoff has passed
		if current_time >= cutoff_time:
			cutoff_str = cutoff_time.strftime("%H:%M")
			booking_type = "Emergency " if is_emergency else ""
			frappe.throw(_("{0}Booking cutoff time ({1}) has passed for the selected food items. You cannot book for today anymore.").format(
				booking_type, cutoff_str
			))
	
	# Validation passed
	return True


def validate_emergency_booking(employee, date, exclude_order_name=None):
	"""Validate emergency booking limit (2 per month per employee)"""
	# Get start and end of current month
	from frappe.utils import get_first_day, get_last_day
	month_start = get_first_day(date)
	month_end = get_last_day(date)
	
	# Build filters for counting emergency bookings
	filters = {
		"employee": employee,
		"emergency_booking": 1,
		"date": ["between", [month_start, month_end]],
		"status": ["!=", "Cancelled"]
	}
	
	# Exclude current order if updating
	if exclude_order_name:
		filters["name"] = ["!=", exclude_order_name]
	
	# Count emergency bookings for this employee in current month
	emergency_count = frappe.db.count("Employee Food Order", filters)
	
	if emergency_count >= 2:
		frappe.throw(_("Emergency booking limit reached. You can only make 2 emergency bookings per month."))
	
	return True


@frappe.whitelist()
def get_emergency_booking_count(date=None):
	"""Get emergency booking count for current user for the month"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		return {
			"success": False,
			"count": 0,
			"remaining": 2,
			"limit": 2
		}
	
	# Use provided date or today
	if not date:
		date = frappe.utils.today()
	
	# Get start and end of current month
	from frappe.utils import get_first_day, get_last_day
	month_start = get_first_day(date)
	month_end = get_last_day(date)
	
	# Count emergency bookings for this employee in current month
	emergency_count = frappe.db.count("Employee Food Order", {
		"employee": employee,
		"emergency_booking": 1,
		"date": ["between", [month_start, month_end]],
		"status": ["!=", "Cancelled"]
	})
	
	return {
		"success": True,
		"count": emergency_count,
		"remaining": max(0, 2 - emergency_count),
		"limit": 2
	}


@frappe.whitelist()
def check_emergency_booking_status(date, food_items):
	"""Check if booking would be emergency based on cutoff times and return count info"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		return {
			"success": False,
			"is_emergency": False,
			"count": 0,
			"remaining": 2,
			"limit": 2
		}
	
	# Parse food_items if it's a string
	if isinstance(food_items, str):
		import json
		food_items = json.loads(food_items)
	
	if not food_items or len(food_items) == 0:
		return {
			"success": True,
			"is_emergency": False,
			"count": 0,
			"remaining": 2,
			"limit": 2
		}
	
	# Get cutoff times from food items
	normal_cutoff = get_food_item_cutoff_times(food_items, is_emergency=False)
	emergency_cutoff = get_food_item_cutoff_times(food_items, is_emergency=True)
	
	is_emergency = False
	
	# Check if booking would be emergency
	# If booking is for today and current time has passed normal cutoff
	if date == frappe.utils.today() and normal_cutoff:
		current_time = now_datetime().time()
		
		# If current time has passed normal cutoff, it's emergency
		if current_time > normal_cutoff:
			is_emergency = True
	
	# Get emergency booking count
	count_info = get_emergency_booking_count(date)
	
	return {
		"success": True,
		"is_emergency": is_emergency,
		"count": count_info.get("count", 0),
		"remaining": count_info.get("remaining", 2),
		"limit": count_info.get("limit", 2)
	}


@frappe.whitelist()
def get_all_food_items():
	"""Get all food items from Food Item doctype for display"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	try:
		# Get ALL food items from Food Item doctype
		food_items = frappe.get_all(
			"Food Item",
			fields=["name", "food_item_name", "type", "meal_type", "description"],
			order_by="food_item_name",
			limit_page_length=None  # Get all items
		)
		
		return {
			"success": True,
			"food_items": food_items or [],
			"count": len(food_items) if food_items else 0
		}
	except Exception as e:
		frappe.log_error(f"Error fetching food items: {str(e)}", "Canteen Booking - Get Food Items")
		return {
			"success": False,
			"food_items": [],
			"count": 0,
			"error": str(e)
		}


@frappe.whitelist()
def get_booking_for_date(date):
	"""Get booking for a specific date for the current user"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		return {"items": []}
	
	# Check if order exists for this date
	order = frappe.db.get_value(
		"Employee Food Order",
		{"employee": employee, "date": date, "status": ["!=", "Not Availed"]},
		"name"
	)
	
	if not order:
		return {"items": []}
	
	order_doc = frappe.get_doc("Employee Food Order", order)
	items = []
	for item in order_doc.food_order_detail:
		items.append({
			"food": item.food,
			"quantity": item.quantity
		})
	
	return {
		"order_name": order,
		"items": items,
		"status": order_doc.status
	}


@frappe.whitelist()
def save_booking(date, food_items, canteen=None, emergency_booking=0, cancellation_reason=None):
	"""Save or update booking for a specific date"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		frappe.throw(_("No employee record found for your user account. Please contact HR."))
	
	# Parse food_items if it's a string
	if isinstance(food_items, str):
		import json
		food_items = json.loads(food_items)
	
	# Convert emergency_booking to boolean/int
	if isinstance(emergency_booking, str):
		emergency_booking = emergency_booking.lower() in ['true', '1', 'yes']
	emergency_booking = 1 if emergency_booking else 0
	
	# Validate canteen
	if not canteen:
		frappe.throw(_("Please select a canteen."))
	
	# Validate canteen exists and is active
	if not frappe.db.exists("Canteen", {"name": canteen, "is_active": 1}):
		frappe.throw(_("Selected canteen is invalid or inactive. Please select a valid canteen."))
	
	# Validate date (should be today or future)
	if date < frappe.utils.today():
		frappe.throw(_("You can only book meals for today or future dates."))
	
	# Validate food items
	if not food_items or len(food_items) == 0:
		frappe.throw(_("Please select at least one food item."))
	
	# Check if order already exists
	existing_order = frappe.db.get_value(
		"Employee Food Order",
		{"employee": employee, "date": date},
		"name"
	)
	
	# Validate emergency booking limit if it's an emergency booking
	if emergency_booking:
		# Exclude current order if updating
		validate_emergency_booking(employee, date, exclude_order_name=existing_order)
	
	# Validate time windows and cutoff (using food item cutoff times)
	validate_booking_time_window(food_items, date)
	validate_cutoff_time(date, food_items, is_emergency=bool(emergency_booking))
	
	if existing_order:
		# Update existing order
		order_doc = frappe.get_doc("Employee Food Order", existing_order)
		# Only allow update if status is Pending
		if order_doc.status != "Pending":
			frappe.throw(_("Cannot modify booking with status: {0}").format(order_doc.status))
		
		# Validate cutoff time for modification (using food item cutoff times)
		# Get existing food items if not changing
		existing_food_items = [item.food for item in order_doc.food_order_detail]
		validate_cutoff_time(date, food_items or existing_food_items, is_emergency=bool(order_doc.emergency_booking or emergency_booking))
	else:
		# Create new order
		order_doc = frappe.get_doc({
			"doctype": "Employee Food Order",
			"employee": employee,
			"date": date,
			"canteen": canteen,
			"status": "Pending",
			"emergency_booking": emergency_booking
		})
	
	# Set canteen and emergency_booking (for both new and existing orders)
	order_doc.canteen = canteen
	order_doc.emergency_booking = emergency_booking
	
	# Clear existing items and add new ones to food_order_detail child table
	order_doc.food_order_detail = []
	for food_item in food_items:
		# Validate food item exists in Food Item doctype
		if not frappe.db.exists("Food Item", food_item):
			frappe.log_error(f"Invalid food item: {food_item}", "Canteen Booking")
			continue
		
		# Append to food_order_detail child table (Food Order Detail doctype)
		order_doc.append("food_order_detail", {
			"food": food_item,  # Link to Food Item doctype
			"quantity": 1,
			"availed": 0  # Default to not availed
		})
	
	order_doc.save(ignore_permissions=True)
	frappe.db.commit()
	
	return {
		"success": True,
		"message": _("Booking saved successfully!"),
		"order_name": order_doc.name
	}


@frappe.whitelist()
def cancel_booking(order_name, cancellation_reason=None):
	"""Cancel a booking"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		frappe.throw(_("No employee record found for your user account. Please contact HR."))
	
	# Get the order
	try:
		order_doc = frappe.get_doc("Employee Food Order", order_name)
	except frappe.DoesNotExistError:
		frappe.throw(_("Booking not found."))
	
	# Verify ownership (unless admin)
	if order_doc.employee != employee and "System Manager" not in frappe.get_roles():
		frappe.throw(_("You can only cancel your own bookings."))
	
	# Only allow cancellation if status is Pending
	if order_doc.status not in ["Pending"]:
		frappe.throw(_("Cannot cancel booking with status: {0}").format(order_doc.status))
	
	# Check cutoff time for cancellation (using food item cutoff times)
	food_items = [item.food for item in order_doc.food_order_detail]
	validate_cutoff_time(order_doc.date, food_items, is_emergency=bool(order_doc.emergency_booking))
	
	# Update order status instead of deleting
	order_doc.status = "Cancelled"
	order_doc.cancellation_reason = cancellation_reason
	order_doc.save(ignore_permissions=True)
	
	# Check for sudden drop in attendance and trigger alert if needed
	check_sudden_drop_alert(order_doc.date)
	
	frappe.db.commit()
	
	message = _("Booking cancelled successfully!")
	if order_doc.is_late_cancellation:
		message += " " + _("Note: This is a late cancellation and may result in food waste.")
	
	return {
		"success": True,
		"message": message,
		"is_late_cancellation": order_doc.is_late_cancellation
	}


@frappe.whitelist()
def save_booking_range(meal_plan, canteen=None):
	"""Save bookings for multiple dates (date range)"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		frappe.throw(_("No employee record found for your user account. Please contact HR."))
	
	# Validate canteen
	if not canteen:
		frappe.throw(_("Please select a canteen."))
	
	# Validate canteen exists and is active
	if not frappe.db.exists("Canteen", {"name": canteen, "is_active": 1}):
		frappe.throw(_("Selected canteen is invalid or inactive. Please select a valid canteen."))
	
	# Validate meal_plan is a dict
	if isinstance(meal_plan, str):
		import json
		meal_plan = json.loads(meal_plan)
	
	if not meal_plan or not isinstance(meal_plan, dict):
		frappe.throw(_("Invalid meal plan format."))
	
	today = frappe.utils.today()
	saved_count = 0
	updated_count = 0
	errors = []
	
	for date_str, food_items in meal_plan.items():
		try:
			# Validate date (should be today or future)
			if date_str < today:
				errors.append(_("Date {0} is in the past. Skipped.").format(date_str))
				continue
			
			# Validate time windows and cutoff (using food item cutoff times)
			try:
				validate_booking_time_window(food_items, date_str)
				validate_cutoff_time(date_str, food_items, is_emergency=False)
			except Exception as e:
				errors.append(_("Date {0}: {1}").format(date_str, str(e)))
				continue
			
			# Validate food items
			if not food_items or len(food_items) == 0:
				# If no items, delete existing order if any
				existing_order = frappe.db.get_value(
					"Employee Food Order",
					{"employee": employee, "date": date_str},
					"name"
				)
				if existing_order:
					try:
						order_doc = frappe.get_doc("Employee Food Order", existing_order)
						if order_doc.status == "Pending":
							frappe.delete_doc("Employee Food Order", existing_order, ignore_permissions=True)
					except Exception as e:
						frappe.log_error(f"Error deleting order {existing_order}: {str(e)}", "Canteen Booking")
				continue
			
			# Check if order already exists
			existing_order = frappe.db.get_value(
				"Employee Food Order",
				{"employee": employee, "date": date_str},
				"name"
			)
			
			if existing_order:
				# Update existing order
				order_doc = frappe.get_doc("Employee Food Order", existing_order)
				# Only allow update if status is Pending
				if order_doc.status != "Pending":
					errors.append(_("Cannot modify booking for {0} with status: {1}").format(date_str, order_doc.status))
					continue
				updated_count += 1
			else:
				# Create new order
				order_doc = frappe.get_doc({
					"doctype": "Employee Food Order",
					"employee": employee,
					"date": date_str,
					"canteen": canteen,
					"status": "Pending",
					"emergency_booking": 0  # Range bookings are not emergency by default
				})
				saved_count += 1
			
			# Set canteen (for both new and existing orders)
			order_doc.canteen = canteen
			
			# Clear existing items and add new ones to food_order_detail child table
			order_doc.food_order_detail = []
			for food_item in food_items:
				# Validate food item exists in Food Item doctype
				if not frappe.db.exists("Food Item", food_item):
					frappe.log_error(f"Invalid food item: {food_item}", "Canteen Booking")
					continue
				
				# Append to food_order_detail child table (Food Order Detail doctype)
				order_doc.append("food_order_detail", {
					"food": food_item,  # Link to Food Item doctype
					"quantity": 1,
					"availed": 0  # Default to not availed
				})
			
			order_doc.save(ignore_permissions=True)
			
		except Exception as e:
			error_msg = _("Error saving booking for {0}: {1}").format(date_str, str(e))
			errors.append(error_msg)
			frappe.log_error(f"Canteen booking error for date {date_str}: {str(e)}", "Canteen Booking Range")
	
	frappe.db.commit()
	
	# Build success message
	if saved_count > 0 or updated_count > 0:
		message_parts = []
		if saved_count > 0:
			message_parts.append(_("{0} new booking(s) created").format(saved_count))
		if updated_count > 0:
			message_parts.append(_("{0} booking(s) updated").format(updated_count))
		message = ", ".join(message_parts) + "."
		
		if errors:
			message += " " + _("Some errors occurred: {0}").format("; ".join(errors))
		
		return {
			"success": True,
			"message": message,
			"saved": saved_count,
			"updated": updated_count,
			"errors": errors
		}
	else:
		return {
			"success": False,
			"message": _("No bookings were saved. {0}").format("; ".join(errors) if errors else _("Please select food items.")),
			"errors": errors
		}


@frappe.whitelist()
def get_my_bookings():
	"""Get all bookings for the current user"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access canteen booking."))
	
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		return {"bookings": []}
	
	# Get all future bookings
	orders = frappe.get_all(
		"Employee Food Order",
		filters={
			"employee": employee,
			"date": [">=", frappe.utils.today()],
			"status": ["!=", "Not Availed"]
		},
		fields=["name", "date", "status"],
		order_by="date"
	)
	
	bookings = []
	for order in orders:
		order_doc = frappe.get_doc("Employee Food Order", order.name)
		items = []
		# Get items from food_order_detail child table
		for item in order_doc.food_order_detail:
			# Get food item name from Food Item doctype
			food_item_name = frappe.db.get_value("Food Item", item.food, "food_item_name") or item.food
			items.append({
				"food": item.food,  # Food Item link
				"food_name": food_item_name,  # Display name from Food Item doctype
				"quantity": item.quantity,
				"type": item.type or frappe.db.get_value("Food Item", item.food, "type")
			})
		
		bookings.append({
			"name": order.name,
			"date": str(order.date),
			"status": order.status,
			"canteen": order_doc.canteen if hasattr(order_doc, 'canteen') else None,
			"items": items
		})
	
	return {"bookings": bookings}


def check_sudden_drop_alert(date):
	"""Check for sudden drop in attendance and trigger alert"""
	config = get_canteen_config()
	threshold = getattr(config, "sudden_drop_threshold", 30) or 30
	
	# Ensure threshold is a valid integer
	if threshold is None:
		threshold = 30
	
	# Count cancellations in the last hour
	one_hour_ago = now_datetime() - timedelta(hours=1)
	
	cancellations_count = frappe.db.count(
		"Employee Food Order",
		filters={
			"date": date,
			"status": "Cancelled",
			"cancelled_at": [">=", one_hour_ago]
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
			f"Sudden drop alert: {cancellations_count} cancellations in last hour for {date}",
			"Canteen Sudden Drop Alert"
		)


@frappe.whitelist()
def get_kitchen_dashboard(date=None):
	"""Get kitchen planning dashboard data"""
	if not date:
		date = frappe.utils.today()
	
	# Get all bookings for the date
	bookings = frappe.get_all(
		"Employee Food Order",
		filters={
			"date": date,
			"status": ["in", ["Pending", "Availed"]]
		},
		fields=["name", "employee", "status"]
	)
	
	# Count bookings by food item
	food_item_counts = {}
	total_bookings = 0
	non_veg_count = 0
	
	for booking in bookings:
		order_doc = frappe.get_doc("Employee Food Order", booking.name)
		for item in order_doc.food_order_detail:
			food_item = frappe.get_doc("Food Item", item.food)
			food_name = food_item.food_item_name
			
			if food_name not in food_item_counts:
				food_item_counts[food_name] = {
					"name": food_item.name,
					"food_item_name": food_item.food_item_name,
					"count": 0,
					"meal_type": food_item.meal_type,
					"type": food_item.type
				}
			
			food_item_counts[food_name]["count"] += item.quantity
			total_bookings += item.quantity
			
			if food_item.meal_type == "Non-Veg":
				non_veg_count += item.quantity
	
	# Get cancellation count
	cancellations = frappe.db.count(
		"Employee Food Order",
		filters={
			"date": date,
			"status": "Cancelled"
		}
	)
	
	# Get late cancellations
	late_cancellations = frappe.db.count(
		"Employee Food Order",
		filters={
			"date": date,
			"status": "Cancelled",
			"is_late_cancellation": 1
		}
	)
	
	return {
		"date": str(date),
		"total_bookings": total_bookings,
		"non_veg_count": non_veg_count,
		"cancellations": cancellations,
		"late_cancellations": late_cancellations,
		"food_item_counts": list(food_item_counts.values()),
		"expected_headcount": total_bookings
	}


@frappe.whitelist()
def redeem_coupon(coupon_code):
	"""Redeem a coupon by code"""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to redeem coupon."))
	
	# Find coupon
	coupon = frappe.db.get_value(
		"Canteen Coupon",
		{"coupon_code": coupon_code, "status": "Issued"},
		"name"
	)
	
	if not coupon:
		frappe.throw(_("Invalid or already redeemed coupon code."))
	
	coupon_doc = frappe.get_doc("Canteen Coupon", coupon)
	coupon_doc.redeem()
	
	frappe.db.commit()
	
	return {
		"success": True,
		"message": _("Coupon redeemed successfully!"),
		"coupon": {
			"employee": coupon_doc.employee,
			"food_item": coupon_doc.food_item,
			"coupon_type": coupon_doc.coupon_type
		}
	}


@frappe.whitelist()
def request_coupon(employee, coupon_type, food_item, date=None):
	"""Request a coupon at canteen counter"""
	if not date:
		date = frappe.utils.today()
	
	# Create coupon request
	request = frappe.get_doc({
		"doctype": "Canteen Coupon Request",
		"employee": employee,
		"coupon_type": coupon_type,
		"food_item": food_item,
		"request_date": date,
		"status": "Pending"
	})
	request.insert(ignore_permissions=True)
	
	# Auto-issue if eligible
	try:
		request.validate()
		coupon = request.issue_coupon()
		
		return {
			"success": True,
			"message": _("Coupon issued successfully!"),
			"coupon_code": coupon.coupon_code,
			"request_name": request.name
		}
	except Exception as e:
		return {
			"success": False,
			"message": str(e),
			"request_name": request.name
		}


@frappe.whitelist()
def get_monthly_consolidation(month=None, year=None):
	"""Generate monthly consolidation report for payment submission"""
	from frappe.utils import get_first_day, get_last_day, getdate
	
	if not month or not year:
		# Default to current month
		today = getdate()
		month = today.month
		year = today.year
	
	# Get date range for the month
	start_date = get_first_day(f"{year}-{month:02d}-01")
	end_date = get_last_day(f"{year}-{month:02d}-01")
	
	# Get all coupons for the month
	coupons = frappe.get_all(
		"Canteen Coupon",
		filters={
			"date": ["between", [start_date, end_date]],
			"status": ["in", ["Issued", "Redeemed"]]
		},
		fields=["employee", "employee_name", "department", "company", "coupon_type", "coupon_value", "date", "status"]
	)
	
	# Group by employee
	employee_summary = {}
	
	for coupon in coupons:
		emp_key = coupon.employee
		if emp_key not in employee_summary:
			employee_summary[emp_key] = {
				"employee": coupon.employee,
				"employee_name": coupon.employee_name,
				"department": coupon.department,
				"company": coupon.company,
				"subsidized_count": 0,
				"subsidized_amount": 0,
				"non_subsidized_count": 0,
				"non_subsidized_amount": 0,
				"total_amount": 0
			}
		
		if coupon.coupon_type == "Subsidized":
			employee_summary[emp_key]["subsidized_count"] += 1
			employee_summary[emp_key]["subsidized_amount"] += coupon.coupon_value or 0
		else:
			employee_summary[emp_key]["non_subsidized_count"] += 1
			employee_summary[emp_key]["non_subsidized_amount"] += coupon.coupon_value or 0
		
		employee_summary[emp_key]["total_amount"] += coupon.coupon_value or 0
	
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
def export_monthly_consolidation(month=None, year=None, format="CSV"):
	"""Export monthly consolidation as CSV or PDF"""
	import csv
	from io import StringIO
	from frappe.utils import get_first_day, get_last_day
	
	data = get_monthly_consolidation(month, year)
	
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
		
		return {
			"success": True,
			"csv_content": output.getvalue(),
			"filename": f"canteen_consolidation_{year}_{month:02d}.csv"
		}
	
	return {
		"success": False,
		"message": _("Unsupported format. Use CSV.")
	}


@frappe.whitelist()
def check_holiday_and_send_notifications():
	"""Check for holidays/special events and send mass notifications"""
	from frappe.utils import getdate, add_days
	
	config = get_canteen_config()
	holiday_list_name = getattr(config, "holiday_list", None)
	
	if not holiday_list_name:
		return {"message": "No holiday list configured"}
	
	# Get upcoming holidays (next 7 days)
	today = getdate()
	upcoming_dates = [add_days(today, i) for i in range(7)]
	
	holidays = frappe.get_all(
		"Holiday",
		filters={
			"parent": holiday_list_name,
			"holiday_date": ["in", [str(d) for d in upcoming_dates]]
		},
		fields=["holiday_date", "description"]
	)
	
	if holidays:
		# Send notifications to employees with bookings
		for holiday in holidays:
			holiday_date = holiday.holiday_date
			
			# Get employees with bookings on this date
			bookings = frappe.get_all(
				"Employee Food Order",
				filters={
					"date": holiday_date,
					"status": "Pending"
				},
				fields=["employee", "name"]
			)
			
			for booking in bookings:
				employee = frappe.get_doc("Employee", booking.employee)
				if employee.prefered_email:
					try:
						frappe.sendmail(
							recipients=[employee.prefered_email],
							subject=f"Reminder: Canteen Booking for {holiday_date}",
							message=f"""
							<p>Dear {employee.employee_name},</p>
							
							<p>This is a reminder that you have a canteen booking on {holiday_date}.</p>
							
							<p><strong>Note:</strong> {holiday.description or 'This is a holiday/special event day.'}</p>
							
							<p>Please confirm if you will be availing the meal or cancel your booking.</p>
							
							<p>Regards,<br>
							Canteen Management</p>
							""",
							reference_doctype="Employee Food Order",
							reference_name=booking.name
						)
					except Exception as e:
						frappe.log_error(f"Failed to send notification to {employee.name}: {str(e)}", "Canteen Notification")
		
		return {
			"success": True,
			"message": f"Notifications sent for {len(holidays)} upcoming holiday(s)",
			"holidays": holidays
		}
	
	return {"message": "No upcoming holidays found"}

