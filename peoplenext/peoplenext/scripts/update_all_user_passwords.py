#!/usr/bin/env python3
"""
Script to update password for all users
Usage: bench execute peoplenext.peoplenext.scripts.update_all_user_passwords.update_all_passwords
"""

import frappe
from frappe.utils.password import update_password


def update_all_passwords(new_password="ntex@123", exclude_users=None):
	"""
	Update password for all users to the specified password
	
	Args:
		new_password: The new password to set (default: "ntex@123")
		exclude_users: List of user emails to exclude from password update (e.g., ["Administrator", "Guest"])
	"""
	if exclude_users is None:
		exclude_users = ["Administrator", "Guest"]
	
	# Get all enabled users
	all_users = frappe.get_all(
		"User",
		filters={"enabled": 1},
		fields=["name", "email", "user_type"],
		order_by="name"
	)
	
	success_count = 0
	error_count = 0
	skipped_count = 0
	
	print(f"Updating passwords for {len(all_users)} users...")
	print(f"Excluding users: {', '.join(exclude_users)}")
	print("-" * 60)
	
	for user in all_users:
		user_email = user.name
		
		# Skip excluded users
		if user_email in exclude_users:
			print(f"⊘ Skipped: {user_email} (excluded)")
			skipped_count += 1
			continue
		
		try:
			# Update password
			update_password(user=user_email, pwd=new_password)
			print(f"✓ Updated: {user_email}")
			success_count += 1
			
		except Exception as e:
			print(f"✗ Error updating {user_email}: {str(e)}")
			frappe.log_error(f"Error updating password for user: {user_email}", "Password Update Error")
			error_count += 1
	
	print("\n" + "=" * 60)
	print(f"Summary:")
	print(f"  Successfully updated: {success_count}")
	print(f"  Errors: {error_count}")
	print(f"  Skipped: {skipped_count}")
	print(f"  Total processed: {len(all_users)}")
	print("=" * 60)
	
	return {
		"success": success_count,
		"errors": error_count,
		"skipped": skipped_count,
		"total": len(all_users)
	}


if __name__ == "__main__":
	update_all_passwords()

