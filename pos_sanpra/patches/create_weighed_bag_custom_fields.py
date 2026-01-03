from __future__ import annotations

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_field


def execute():
	if not frappe.db.exists("DocType", "POS Invoice Item"):
		return

	if frappe.db.exists("Custom Field", "POS Invoice Item-weighed_bag"):
		return

	create_custom_field(
		"POS Invoice Item",
		{
			"fieldname": "weighed_bag",
			"label": "Weighed Bag",
			"fieldtype": "Link",
			"options": "Weighed Bag",
			"insert_after": "barcode",
			"read_only": 1,
			"allow_on_submit": 1,
			"no_copy": 1,
			"print_hide": 1,
		},
	)
