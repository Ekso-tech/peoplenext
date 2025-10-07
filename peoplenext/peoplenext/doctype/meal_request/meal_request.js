// Copyright (c) 2025, Digifyme Tech solutions Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Meal Request", {
	refresh(frm) {
        frm.disable_save();
        frm.scroll_to_field("employee_id");
        // frm.toggle_enable("items", false);
	},
    employee_id: function(frm) {
		if(frm.doc.employee_id != undefined && frm.doc.employee_id != "") {
            frm.trigger('fetch_meal_details');
        }

    },
    fetch_meal_details: function(frm) {
        frm.clear_table("items");
        frm.dashboard.clear_headline();
        frm.set_value("status", "")
        if(frm.doc.employee_id != undefined && frm.doc.employee_id != "") {
            frappe.call({
                method: "fetch_employee_meal_details",
                doc: frm.doc,
                args: {
                    "employee_id": frm.doc.employee_id
                },
                freeze: true,
                callback: function(resp) {
                    if(resp && resp.message) {
                        frm.set_value("status", resp.message.status)
                        if(resp.message.items != undefined && resp.message.items.length > 1){
                            resp.message.items.forEach(d=>{
                                var item = frm.add_child("items");
                                item.item_name = d.item_name;
                                item.qty = d.qty;
                                item.availed = d.availed;
                            });
                            frm.dashboard.set_headline("Request Fetched Successfully.");
                        } else {
                            frm.dashboard.set_headline(
                                __(
                                    "No Active Request Available.",
                                ),
                            );
                        }
                    }
                    frm.refresh_field("items");
                }
            });
        }
    },
    submit_request: function(frm) {
        if (frm.doc.employee_id != undefined && frm.doc.employee_id != "" && frm.doc.items != undefined && frm.doc.items.length > 0) {
            frappe.call({
                method: "submit_meal_request",
                doc: frm.doc,
                args:{},
                freeze: true,
                callback: function(resp) {
                    if(resp && resp.message){ 
                        if(resp.message.status == "green") {
                            frm.dashboard.clear_headline()
                            frm.dashboard.set_headline("Request Updated Successfully.");
                            frm.clear_table("items");
                            frm.set_value("status", "");
                            frm.set_value("employee_id", "");
                            frm.scroll_to_field("employee_id");
                        }
                    }
                }
            })
        }
    }
});
