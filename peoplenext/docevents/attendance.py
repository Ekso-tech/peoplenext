import frappe

def before_save(doc, method):
    doc.custom_overtime_hours = "00:00:00"
    if doc.in_time and doc.out_time and doc.shift:
        shift_doc = frappe.get_doc("Shift Type", doc.shift)
        shift_outime = frappe.utils.get_datetime(doc.attendance_date).replace(hour=frappe.utils.get_datetime(str(shift_doc.end_time)).hour, minute=frappe.utils.get_datetime(str(shift_doc.end_time)).minute, second=frappe.utils.get_datetime(str(shift_doc.end_time)).second, microsecond=0)
        if shift_doc.start_time > shift_doc.end_time:
            shift_outime = frappe.utils.add_to_date(doc.attendance_date, days=1).replace(hour=frappe.utils.get_datetime(str(shift_doc.end_time)).hour, minute=frappe.utils.get_datetime(str(shift_doc.end_time)).minute, second=frappe.utils.get_datetime(str(shift_doc.end_time)).second, microsecond=0)
        if doc.out_time > shift_outime:
            diff = doc.out_time - shift_outime
            if diff.total_seconds() > 30 * 60:
                print(f"Overtime: {str(diff)}")
                doc.custom_overtime_hours = str(diff)