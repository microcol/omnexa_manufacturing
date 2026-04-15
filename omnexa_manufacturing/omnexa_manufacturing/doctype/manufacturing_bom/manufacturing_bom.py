# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ManufacturingBOM(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_item_profile()
		self._validate_rows()
		self._set_costs()
		self._validate_unique_code_per_company()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_item_profile(self):
		item = frappe.db.get_value(
			"Item",
			self.item,
			["company", "product_type", "can_be_manufactured", "requires_dynamic_composition"],
			as_dict=True,
		)
		if not item:
			frappe.throw(_("Item does not exist."), title=_("Item"))
		if item.company != self.company:
			frappe.throw(_("Item must belong to the same company."), title=_("Item"))
		if item.product_type == "Service":
			frappe.throw(_("Service cannot be the output item of BOM."), title=_("BOM"))
		if not item.can_be_manufactured and item.product_type not in ("Traditional Product", "Kit"):
			frappe.throw(_("Only manufacturable items can have BOM."), title=_("BOM"))
		if item.requires_dynamic_composition and not self.items:
			frappe.throw(_("Dynamic item requires at least one BOM component."), title=_("BOM"))

	def _validate_rows(self):
		if not self.items:
			frappe.throw(_("At least one BOM component is required."), title=_("BOM"))
		seen = set()
		for row in self.items:
			if flt(row.qty) <= 0:
				frappe.throw(_("Row {0}: Qty must be greater than zero.").format(row.idx), title=_("BOM"))
			if row.item == self.item:
				frappe.throw(_("Row {0}: Output item cannot be a component of itself.").format(row.idx), title=_("BOM"))
			key = (row.item, row.component_type)
			if key in seen:
				frappe.throw(_("Row {0}: Duplicate component item and type.").format(row.idx), title=_("BOM"))
			seen.add(key)

	def _set_costs(self):
		material_cost = 0.0
		for row in self.items:
			qty_with_scrap = flt(row.qty) * (1 + flt(row.scrap_factor_percent) / 100.0)
			row.amount = flt(qty_with_scrap * flt(row.unit_cost), 2)
			material_cost += flt(row.amount)
		self.material_cost = flt(material_cost, 2)
		self.total_estimated_cost = flt(
			flt(self.material_cost) + flt(self.labor_cost) + flt(self.machine_cost) + flt(self.overhead_cost), 2
		)

	def _validate_unique_code_per_company(self):
		existing = frappe.db.get_value(
			"Manufacturing BOM",
			{"company": self.company, "bom_code": self.bom_code},
			"name",
		)
		if existing and existing != self.name:
			frappe.throw(_("BOM Code must be unique per company."), title=_("Duplicate"))

