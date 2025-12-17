// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Training Budget", {
	refresh(frm) {
		// Add custom buttons
		if (frm.doc.docstatus === 0) {
			// Draft status buttons
			if (!frm.doc.hr_approval) {
				frm.add_custom_button(__("Approve (HR)"), function() {
					approve_budget(frm, "hr");
				}, __("Approvals"));
			}
			
			if (frm.doc.hr_approval && !frm.doc.wtd_approval) {
				frm.add_custom_button(__("Approve (WTD)"), function() {
					approve_budget(frm, "wtd");
				}, __("Approvals"));
			}
			
			if (frm.doc.hr_approval && frm.doc.wtd_approval && !frm.doc.vpca_approval) {
				frm.add_custom_button(__("Approve (VPCA)"), function() {
					approve_budget(frm, "vpca");
				}, __("Approvals"));
			}
		}
		
		if (frm.doc.docstatus === 1 && frm.doc.status === "Approved") {
			frm.add_custom_button(__("Update Actual Expenses"), function() {
				update_actual_expenses(frm);
			});
		}
		
		// Set color indicators
		frm.set_indicator_formatter('status', function(doc) {
			let indicator = 'orange';
			if (doc.status === 'Approved' || doc.status === 'Active') {
				indicator = 'green';
			} else if (doc.status === 'Closed') {
				indicator = 'blue';
			}
			return indicator;
		});
		
		// Add budget utilization indicator
		if (frm.doc.budget_utilization_percentage) {
			let color = 'green';
			if (frm.doc.budget_utilization_percentage > 90) {
				color = 'red';
			} else if (frm.doc.budget_utilization_percentage > 75) {
				color = 'orange';
			}
			frm.dashboard.add_indicator(__('Budget Utilization: {0}%', [frm.doc.budget_utilization_percentage.toFixed(2)]), color);
		}
	},
	
	onload(frm) {
		if (frm.is_new()) {
			frm.set_value("prepared_by", frappe.session.user);
			frm.set_value("prepared_date", frappe.datetime.get_today());
		}
	}
});

frappe.ui.form.on("Training Budget Item", {
	estimated_amount(frm, cdt, cdn) {
		calculate_totals(frm);
	},
	
	actual_amount(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		row.variance = flt(row.actual_amount) - flt(row.estimated_amount);
		frm.refresh_field("budget_items");
		calculate_totals(frm);
	},
	
	budget_items_remove(frm) {
		calculate_totals(frm);
	}
});

function calculate_totals(frm) {
	let total_estimated = 0;
	let total_actual = 0;
	
	frm.doc.budget_items.forEach(function(item) {
		total_estimated += flt(item.estimated_amount);
		total_actual += flt(item.actual_amount);
	});
	
	frm.set_value("total_estimated_budget", total_estimated);
	frm.set_value("total_actual_spent", total_actual);
	frm.set_value("total_variance", total_actual - total_estimated);
	
	if (total_estimated > 0) {
		frm.set_value("budget_utilization_percentage", (total_actual / total_estimated) * 100);
	}
}

function approve_budget(frm, approval_type) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_budget.training_budget.approve_training_budget",
		args: {
			docname: frm.doc.name,
			approval_type: approval_type
		},
		callback: function(r) {
			frm.reload_doc();
		}
	});
}

function update_actual_expenses(frm) {
	frappe.call({
		method: "peoplenext.peoplenext.doctype.training_budget.training_budget.update_actual_expenses",
		args: {
			budget_name: frm.doc.name
		},
		callback: function(r) {
			frm.reload_doc();
		}
	});
}

