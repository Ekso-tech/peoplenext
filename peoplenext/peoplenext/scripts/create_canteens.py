#!/usr/bin/env python3
"""
Script to create 20 canteen records
Usage: bench execute peoplenext.peoplenext.scripts.create_canteens.create_canteens
"""

import frappe


def create_canteens():
	"""
	Create 20 canteen records with names Canteen One through Canteen Twenty
	"""
	# Number to word mapping
	number_words = {
		1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five",
		6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten",
		11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen",
		16: "Sixteen", 17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty"
	}
	
	success_count = 0
	error_count = 0
	skipped_count = 0
	
	print("Creating 20 canteen records...")
	print("-" * 60)
	
	for i in range(1, 21):
		canteen_name = f"Canteen {number_words[i]}"
		
		try:
			# Check if canteen already exists
			if frappe.db.exists("Canteen", canteen_name):
				print(f"⊘ Skipped: {canteen_name} (already exists)")
				skipped_count += 1
				continue
			
			# Create new canteen
			canteen = frappe.new_doc("Canteen")
			canteen.update({
				"canteen_name": canteen_name,
				"is_active": 1,
				"address_line_1": f"Building {i}",
				"city": "City",
				"state": "State",
				"pincode": f"60000{i:02d}",
				"country": "India",
				"contact_person": f"Manager {i}",
				"phone": f"+91-1234567{i:03d}",
				"email": f"canteen{i}@spic.dev",
				"capacity": 100 + (i * 10),  # Varying capacity from 110 to 300
				"operating_hours": "Monday-Friday: 8:00 AM - 6:00 PM",
				"description": f"Main canteen facility #{i}"
			})
			canteen.insert(ignore_permissions=True)
			
			print(f"✓ Created: {canteen_name} (Capacity: {canteen.capacity})")
			success_count += 1
			
		except Exception as e:
			print(f"✗ Error creating {canteen_name}: {str(e)}")
			frappe.log_error(f"Error creating canteen: {canteen_name}", "Canteen Creation Error")
			error_count += 1
	
	print("\n" + "=" * 60)
	print(f"Summary:")
	print(f"  Successfully created: {success_count}")
	print(f"  Errors: {error_count}")
	print(f"  Skipped: {skipped_count}")
	print(f"  Total processed: 20")
	print("=" * 60)
	
	return {
		"success": success_count,
		"errors": error_count,
		"skipped": skipped_count,
		"total": 20
	}


if __name__ == "__main__":
	create_canteens()

