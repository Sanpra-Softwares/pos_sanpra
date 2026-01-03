from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today

from erpnext.stock.get_item_details import get_price_list_rate_for


class WeighedBag(Document):
	def before_insert(self):
		if not self.status:
			self.status = "Available"

	def validate(self):
		if flt(self.weight) <= 0:
			frappe.throw("Weight must be greater than zero.")

		if not self.uom and self.item:
			self.uom = frappe.get_cached_value("Item", self.item, "stock_uom")

		if self.price_list and self.item and flt(self.rate) <= 0:
			args = {
				"price_list": self.price_list,
				"uom": self.uom,
				"transaction_date": today(),
				"qty": flt(self.weight),
			}
			self.rate = get_price_list_rate_for(args, self.item) or self.rate

		self.amount = flt(self.weight) * flt(self.rate)

		if not self.barcode:
			self.barcode = self.name
