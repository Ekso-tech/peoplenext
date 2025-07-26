import frappe

def get_context(context):
    context.update({
        "has_access": True,
        "sidebar_items": [],
        "main_items": [],
    })
    roles = set(frappe.get_roles())
    if not roles.intersection(set(["System Manager", "HR Manager", "HR User", "Employee"])):
        context.update({
            "has_access": False
        })
    else:
        pass
    context.update({
        "user_name": frappe.session.user,
    })
    context.update({
        "dashboard_data": get_dashboard_data()
    })
    return context

def get_dashboard_data():
    return {
        "job_openings": 10,
        "job_referrals": 5,
        "pending_interviews": 3
    }