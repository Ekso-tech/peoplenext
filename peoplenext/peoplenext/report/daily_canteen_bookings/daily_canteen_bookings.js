frappe.query_reports["Daily Canteen Bookings"] = {
	"filters": [
		{
			"fieldname": "date",
			"label": __("Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.get_today(),
			"reqd": 1
		},
		{
			"fieldname": "canteen",
			"label": __("Canteen"),
			"fieldtype": "Link",
			"options": "Canteen",
			"get_query": function() {
				return {
					"filters": {
						"is_active": 1
					}
				};
			}
		},
		{
			"fieldname": "status",
			"label": __("Status"),
			"fieldtype": "Select",
			"options": "\nPending\nAvailed\nCancelled\nNot Availed",
			"default": "Pending"
		},
		{
			"fieldname": "department",
			"label": __("Department"),
			"fieldtype": "Link",
			"options": "Department"
		}
	]
};

