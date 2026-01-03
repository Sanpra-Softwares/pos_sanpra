from __future__ import annotations

import frappe
from frappe.utils import now


def on_pos_submit(doc, method=None):
	bag_names = [d.weighed_bag for d in doc.items if d.weighed_bag]
	if not bag_names:
		return

	for bag_name in bag_names:
		status = frappe.db.get_value("Weighed Bag", bag_name, "status")
		if status and status != "Available":
			frappe.throw(f"Weighed Bag {bag_name} is already used.")

		frappe.db.set_value(
			"Weighed Bag",
			bag_name,
			{
				"status": "Used",
				"used_in_pos_invoice": doc.name,
				"used_on": now(),
			},
		)


def on_pos_cancel(doc, method=None):
	bag_names = [d.weighed_bag for d in doc.items if d.weighed_bag]
	if not bag_names:
		return

	for bag_name in bag_names:
		used_in = frappe.db.get_value("Weighed Bag", bag_name, "used_in_pos_invoice")
		if used_in != doc.name:
			continue

		frappe.db.set_value(
			"Weighed Bag",
			bag_name,
			{
				"status": "Available",
				"used_in_pos_invoice": None,
				"used_on": None,
			},
		)
