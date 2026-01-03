frappe.provide("pos_sanpra");

(function () {
	const prefix = "WB-";
	const method = "pos_sanpra.api.get_weighed_bag_details";
	const attach_delay_ms = 500;

	function can_attach() {
		return window.onScan && window.cur_pos && cur_pos.on_cart_update && cur_pos.item_selector;
	}

	async function handle_scan(code) {
		if (!code || !code.startsWith(prefix)) return;
		if (!can_attach()) return;

		try {
			frappe.dom.freeze();
			const frm = cur_pos.frm;
			const res = await frappe.call({
				method,
				args: {
					barcode: code,
					price_list: frm.doc.selling_price_list,
					customer: frm.doc.customer,
					pos_profile: frm.doc.pos_profile,
				},
			});

			if (!res.message) return;

			const data = res.message;
			const item = {
				item_code: data.item_code,
				batch_no: data.batch_no,
				serial_no: data.serial_no,
				rate: data.rate,
				uom: data.uom,
				stock_uom: data.stock_uom,
			};

			const item_row = await cur_pos.on_cart_update({
				field: "qty",
				value: data.qty,
				item,
			});

			if (item_row && data.weighed_bag) {
				await frappe.model.set_value(item_row.doctype, item_row.name, "weighed_bag", data.weighed_bag);
			}

			cur_pos.item_selector.set_search_value("");
			cur_pos.item_selector.barcode_scanned = false;
			frappe.utils.play_sound("submit");
		} catch (e) {
			frappe.show_alert(
				{
					message: e.message || __("Weighed bag scan failed."),
					indicator: "red",
				},
				5
			);
			frappe.utils.play_sound("error");
		} finally {
			frappe.dom.unfreeze();
		}
	}

	function attach_handler() {
		if (!can_attach()) {
			setTimeout(attach_handler, attach_delay_ms);
			return;
		}

		if (window.pos_sanpra_weighed_bag_attached) return;
		onScan.attachTo(document, { onScan: handle_scan });
		window.pos_sanpra_weighed_bag_attached = true;
	}

	function hook_pos_refresh() {
		if (!frappe.pages || !frappe.pages["point-of-sale"]) return;

		const page = frappe.pages["point-of-sale"];
		if (page.__pos_sanpra_wrapped) return;

		const original = page.refresh;
		page.refresh = function (wrapper) {
			const result = original ? original(wrapper) : undefined;
			window.pos_sanpra_weighed_bag_attached = false;
			setTimeout(attach_handler, attach_delay_ms);
			return result;
		};
		page.__pos_sanpra_wrapped = true;
	}

	frappe.after_ajax(() => {
		hook_pos_refresh();
		attach_handler();
	});
})();
