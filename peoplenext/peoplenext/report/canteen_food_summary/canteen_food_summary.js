frappe.query_reports["Canteen Food Summary"] = {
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
			"fieldname": "meal_type",
			"label": __("Meal Type"),
			"fieldtype": "Select",
			"options": "\nVeg\nNon-Veg"
		}
	]
};

