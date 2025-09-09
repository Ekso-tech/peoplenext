import frappe
from peoplenext.constants import setup_custom_field, create_property_setter

def after_install():
	setup_custom_field()
	create_property_setter()


def before_migrate():
	setup_custom_field()

def after_migrate():
	create_property_setter()
