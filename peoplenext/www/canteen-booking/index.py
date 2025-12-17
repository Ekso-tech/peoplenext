# Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
	context.no_cache = 1
	
	# Initialize default values
	context.error = None
	context.employee = None
	context.employee_name = None
	context.food_items = []
	context.canteens = []  # Initialize canteens list
	context.existing_bookings = {}
	
	# DEBUG: Log that function is being called
	print("[CANTEEN DEBUG] get_context called")
	frappe.log_error("Canteen Booking - get_context called", "Canteen Booking - Function Entry")
	
	# Check if user is logged in
	if frappe.session.user == "Guest":
		context.error = _("Please login to access canteen booking.")
		return
	
	# Get employee linked to user
	try:
		employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
		if not employee:
			context.error = _("No employee record found for your user account. Please contact HR.")
			return
		
		context.employee = employee
		
		# Get employee name with proper fallbacks
		try:
			employee_doc = frappe.get_doc("Employee", employee)
			# Try to get employee_name, with multiple fallbacks
			context.employee_name = getattr(employee_doc, 'employee_name', None)
			
			# If employee_name is None, empty, or just whitespace, try fallbacks
			if not context.employee_name or (isinstance(context.employee_name, str) and context.employee_name.strip() == ""):
				# Try first_name field
				context.employee_name = getattr(employee_doc, 'first_name', None)
				if not context.employee_name or (isinstance(context.employee_name, str) and context.employee_name.strip() == ""):
					# Fallback to employee ID
					context.employee_name = employee_doc.name or employee
		except (frappe.DoesNotExistError, Exception) as e:
			# If Employee doesn't exist or any error, use employee ID as fallback
			frappe.log_error(f"Could not fetch employee name for {employee}: {str(e)}", "Canteen Booking Employee Name")
			context.employee_name = employee
		
		# Check if user is admin
		context.is_admin = "System Manager" in frappe.get_roles()
		
		# Get ALL available canteens (active only)
		try:
			# First check if Canteen doctype exists
			if not frappe.db.exists("DocType", "Canteen"):
				frappe.log_error("Canteen doctype does not exist. Please run 'bench migrate' first.", "Canteen Booking - Canteens Error")
				context.canteens = []
			else:
				# Try SQL query directly first (most reliable)
				# Handle both boolean True and integer 1 for is_active
				# Also try without WHERE clause first to see all canteens, then filter
				all_canteens_raw = frappe.db.sql("""
					SELECT name, canteen_name, address_line_1, city, state, is_active
					FROM `tabCanteen`
					ORDER BY canteen_name
				""", as_dict=True)
				
				# Filter active canteens (handle both 1 and True)
				canteens = [c for c in all_canteens_raw if c.get('is_active') in [1, True, '1']]
				
				# Remove is_active from result as it's not needed in template
				for c in canteens:
					if 'is_active' in c:
						del c['is_active']
				
				# If SQL query returns nothing, try get_all as fallback
				# Try both 1 and True for is_active
				if not canteens:
					canteens = frappe.get_all(
						"Canteen",
						filters={"is_active": ["in", [1, True]]},
						fields=["name", "canteen_name", "address_line_1", "city", "state"],
						order_by="canteen_name",
						limit_page_length=None,
						ignore_permissions=True
					)
					# If still no results, try without filter to see all canteens
					if not canteens:
						all_canteens = frappe.get_all(
							"Canteen",
							fields=["name", "canteen_name", "is_active"],
							limit_page_length=5,
							ignore_permissions=True
						)
						if all_canteens:
							frappe.log_error(
								f"DEBUG: Found {len(all_canteens)} canteens total. is_active values: {[c.get('is_active') for c in all_canteens]}",
								"Canteen Booking - All Canteens Debug"
							)
				
				# Set context.canteens - ensure it's always a list
				if canteens and len(canteens) > 0:
					context.canteens = list(canteens)  # Convert to list to ensure it's iterable
					# Log success - use print for immediate visibility in console
					print(f"[CANTEEN DEBUG] Found {len(canteens)} active canteens. Setting context.canteens")
					frappe.log_error(
						f"SUCCESS: Found {len(canteens)} active canteens. First: {canteens[0].get('canteen_name') if canteens else 'None'}. "
						f"Context.canteens type: {type(context.canteens)}, length: {len(context.canteens) if context.canteens else 0}",
						"Canteen Booking - Canteens Loaded"
					)
				else:
					# Debug: Check what's in the database
					all_canteens_check = frappe.db.sql("""
						SELECT name, canteen_name, is_active
						FROM `tabCanteen`
						LIMIT 10
					""", as_dict=True)
					if all_canteens_check:
						active_check = [c for c in all_canteens_check if c.get('is_active') in [1, True, '1']]
						frappe.log_error(
							f"DEBUG: Total canteens in DB: {len(all_canteens_check)}, Active (1/True): {len(active_check)}. "
							f"Sample is_active values: {[str(c.get('is_active')) + ' (' + str(type(c.get('is_active')).__name__) + ')' for c in all_canteens_check[:3]]}",
							"Canteen Booking - Canteens Query Debug"
						)
					# Always ensure context.canteens is a list, even if empty
					context.canteens = []
		except Exception as e:
			import traceback
			error_msg = f"Error fetching canteens: {str(e)}\n{traceback.format_exc()}"
			print(f"[CANTEEN DEBUG] ERROR: {error_msg}")
			frappe.log_error(error_msg, "Canteen Booking - Canteens Error")
			context.canteens = []
		
		# Final check - log what we're setting
		print(f"[CANTEEN DEBUG] FINAL: context.canteens length = {len(context.canteens) if context.canteens else 0}")
		if context.canteens:
			print(f"[CANTEEN DEBUG] FINAL: First canteen = {context.canteens[0].get('canteen_name') if context.canteens else 'None'}")
		frappe.log_error(
			f"FINAL: context.canteens length = {len(context.canteens) if context.canteens else 0}. "
			f"Type: {type(context.canteens)}",
			"Canteen Booking - Final Context Check"
		)
		
		# Get ALL available food items from Food Item doctype
		# Using get_all without filters to get all food items
		try:
			food_items = frappe.get_all(
				"Food Item",
				fields=["name", "food_item_name", "type", "meal_type", "description"],
				order_by="food_item_name",
				limit_page_length=None  # Get all items, no limit
			)
			context.food_items = food_items or []
			
			# Log for debugging if no food items found
			if not food_items:
				frappe.log_error(
					f"No food items found in Food Item doctype for user {frappe.session.user}",
					"Canteen Booking - No Food Items"
				)
			else:
				frappe.log_error(
					f"Found {len(food_items)} food items for canteen booking",
					"Canteen Booking - Food Items Loaded"
				)
		except Exception as e:
			frappe.log_error(f"Error fetching food items: {str(e)}", "Canteen Booking - Food Items Error")
			context.food_items = []
		
		# Get existing bookings (future dates only)
		existing_orders = frappe.get_all(
			"Employee Food Order",
			filters={
				"employee": employee,
				"date": [">=", frappe.utils.today()],
				"status": ["!=", "Not Availed"]
			},
			fields=["name", "date", "status"],
			order_by="date"
		)
		
		# Get details for each order from Employee Food Order doctype
		for order in existing_orders:
			try:
				order_doc = frappe.get_doc("Employee Food Order", order.name)
				date_str = str(order.date)
				booking_items = []  # Create list first
				
				# Get items from food_order_detail child table
				if hasattr(order_doc, 'food_order_detail') and order_doc.food_order_detail:
					for item in order_doc.food_order_detail:
						# Get food item name from Food Item doctype
						food_item_name = frappe.db.get_value("Food Item", item.food, "food_item_name") or item.food
						booking_items.append({
							"food": item.food,  # Food Item link
							"food_name": food_item_name,  # Display name
							"quantity": item.quantity,
							"type": item.type or frappe.db.get_value("Food Item", item.food, "type")
						})
				
				# Set the booking data with items list
				context.existing_bookings[date_str] = {
					"name": order.name,
					"date": order.date,
					"status": order.status,
					"canteen": order_doc.canteen if hasattr(order_doc, 'canteen') else None,
					"items": booking_items  # Use the list we created
				}
			except Exception as e:
				frappe.log_error(f"Error processing booking {order.name}: {str(e)}", "Canteen Booking - Process Booking Error")
				continue
		
	except frappe.DoesNotExistError as e:
		frappe.log_error(f"Error in canteen booking page: {str(e)}", "Canteen Booking Page Error")
		# Ensure employee_name is set even if error occurred
		if context.employee and not context.employee_name:
			context.employee_name = context.employee
		# Ensure canteens is still set if it was successfully fetched before the error
		if not hasattr(context, 'canteens') or not context.canteens:
			# Try to fetch canteens even on error
			try:
				canteens = frappe.db.sql("""
					SELECT name, canteen_name, address_line_1, city, state
					FROM `tabCanteen`
					WHERE is_active = 1 OR is_active = TRUE
					ORDER BY canteen_name
				""", as_dict=True)
				context.canteens = list(canteens) if canteens else []
			except:
				context.canteens = []
		context.error = _("An error occurred. Please contact HR department.")
	except Exception as e:
		import traceback
		frappe.log_error(f"Error in canteen booking page: {str(e)}\n{traceback.format_exc()}", "Canteen Booking Page Error")
		# Ensure employee_name is set even if error occurred
		if context.employee and not context.employee_name:
			context.employee_name = context.employee
		# Ensure canteens is still set if it was successfully fetched before the error
		if not hasattr(context, 'canteens') or not context.canteens:
			# Try to fetch canteens even on error
			try:
				canteens = frappe.db.sql("""
					SELECT name, canteen_name, address_line_1, city, state
					FROM `tabCanteen`
					WHERE is_active = 1 OR is_active = TRUE
					ORDER BY canteen_name
				""", as_dict=True)
				context.canteens = list(canteens) if canteens else []
			except:
				context.canteens = []
		context.error = _("An error occurred. Please contact HR department.")

