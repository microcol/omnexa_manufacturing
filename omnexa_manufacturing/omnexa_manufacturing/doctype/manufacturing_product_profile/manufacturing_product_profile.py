# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ManufacturingProductProfile(Document):
	def validate(self):
		self._sync_item_metadata()
		self._validate_components()
		self._validate_unique_profile_per_item()

	def _sync_item_metadata(self):
		item_meta = frappe.db.get_value(
			"Item",
			self.item,
			["company", "product_type", "requires_dynamic_composition"],
			as_dict=True,
		)
		if not item_meta:
			frappe.throw(_("Item does not exist."), title=_("Item"))
		if item_meta.company != self.company:
			frappe.throw(_("Item must belong to the same company."), title=_("Company"))

		self.product_type = item_meta.product_type
		if self.product_type in ("Raw Material", "Consumable", "Service") and self.components:
			frappe.throw(
				_("Components are allowed only for Traditional Product or Kit."),
				title=_("Product Type"),
			)
		if item_meta.requires_dynamic_composition and not self.components:
			frappe.throw(
				_("Dynamic composition is enabled on Item; at least one component is required."),
				title=_("Components"),
			)

	def _validate_components(self):
		seen = set()
		for row in self.components or []:
			if flt(row.qty) <= 0:
				frappe.throw(_("Row {0}: Qty must be greater than zero.").format(row.idx), title=_("Components"))
			if row.component_item == self.item:
				frappe.throw(_("Row {0}: Item cannot include itself as component.").format(row.idx), title=_("Components"))

			comp_type = frappe.db.get_value("Item", row.component_item, "product_type")
			if row.component_type == "Raw Material" and comp_type != "Raw Material":
				frappe.throw(_("Row {0}: Component type must match Item product type.").format(row.idx), title=_("Components"))
			if row.component_type == "Consumable" and comp_type != "Consumable":
				frappe.throw(_("Row {0}: Component type must match Item product type.").format(row.idx), title=_("Components"))
			if row.component_type == "Kit" and comp_type != "Kit":
				frappe.throw(_("Row {0}: Kit component must reference a Kit item.").format(row.idx), title=_("Components"))

			key = (row.component_item, row.component_type)
			if key in seen:
				frappe.throw(_("Row {0}: Duplicate component item/type pair.").format(row.idx), title=_("Components"))
			seen.add(key)

	def _validate_unique_profile_per_item(self):
		existing = frappe.db.get_value(
			"Manufacturing Product Profile",
			{"company": self.company, "item": self.item},
			"name",
		)
		if existing and existing != self.name:
			frappe.throw(_("A manufacturing profile already exists for this item and company."), title=_("Duplicate"))

