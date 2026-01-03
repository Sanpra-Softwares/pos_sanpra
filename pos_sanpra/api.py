from __future__ import annotations

import frappe
from frappe.utils import flt, today

from erpnext.stock.get_item_details import get_price_list_rate_for


@frappe.whitelist()
def get_weighed_bag_details(barcode, price_list=None, customer=None, pos_profile=None):
	if not barcode:
		frappe.throw("Barcode is required.")

	bag_name = frappe.db.get_value("Weighed Bag", {"barcode": barcode}, "name")
	if not bag_name and frappe.db.exists("Weighed Bag", barcode):
		bag_name = barcode

	if not bag_name:
		frappe.throw("Weighed Bag not found.")

	bag = frappe.get_doc("Weighed Bag", bag_name)

	if bag.status != "Available":
		frappe.throw(f"Weighed Bag {bag.name} is already used.")

	item_code = bag.item
	uom = bag.uom or frappe.get_cached_value("Item", item_code, "stock_uom")
	qty = flt(bag.weight)
	rate = flt(bag.rate)

	if price_list:
		args = {
			"price_list": price_list,
			"customer": customer,
			"uom": uom,
			"transaction_date": today(),
			"qty": qty,
		}
		rate = get_price_list_rate_for(args, item_code) or rate

	if not rate:
		frappe.throw("Price is not set for the item.")

	stock_uom = frappe.get_cached_value("Item", item_code, "stock_uom")

	return {
		"weighed_bag": bag.name,
		"item_code": item_code,
		"qty": qty,
		"uom": uom,
		"stock_uom": stock_uom,
		"rate": rate,
	}
