import frappe

def do_nothing(*_, **__):
    return

print("Importing monkey patches")
import peoplenext.monkey_patches.frappe.boot
import peoplenext.monkey_patches.frappe.desk.doctype.dashboard.dashboard