frappe.query_reports["Employee Monthly Canteen Booking"] = {
	"filters": [
		{
			"fieldname": "month",
			"label": __("Month"),
			"fieldtype": "Select",
			"options": "\nJanuary\nFebruary\nMarch\nApril\nMay\nJune\nJuly\nAugust\nSeptember\nOctober\nNovember\nDecember",
			"default": (function() {
				var months = ["January", "February", "March", "April", "May", "June", 
					"July", "August", "September", "October", "November", "December"];
				var today = frappe.datetime.str_to_obj(frappe.datetime.get_today());
				return months[today.getMonth()];
			})(),
			"reqd": 1
		},
		{
			"fieldname": "year",
			"label": __("Year"),
			"fieldtype": "Int",
			"default": frappe.datetime.str_to_obj(frappe.datetime.get_today()).getFullYear(),
			"reqd": 1
		},
		{
			"fieldname": "status",
			"label": __("Status"),
			"fieldtype": "Select",
			"options": "\nPending\nAvailed\nCancelled\nNot Availed",
			"default": ""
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
		}
	]
};

