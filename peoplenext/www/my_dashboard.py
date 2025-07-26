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
    return [{
        "title": "Job Openings",
        "count": 10,
        "description": "Active job positions available",
        "image": "fas fa-briefcase",
        "link": "",
        "class": "job-openings"
    }, {
        "title": "Job Referrals",
        "count": 10,
        "description": "Pending referral requests",
        "image": "fas fa-user-plus",
        "link": "/app/",
        "class": "job-referrals"
    }, {
        "title": "Pending Interviews",
        "count": 10,
        "description": "Scheduled interviews this week",
        "image": "fas fa-calendar-check",
        "link": "/jobs",
        "class": "pending-interviews"
    },{
        "title": "Pending Offer Acceptance",
        "count": 6,
        "description": "Offers yet to be accepted by Clients",
        "image": "fa-brands fa-web-awesome",
        "link": "/app/job-offer?status=Awaiting%20Response",
        "class": "pending-offer-acceptance"
    }]