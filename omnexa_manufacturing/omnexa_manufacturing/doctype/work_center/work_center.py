# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class WorkCenter(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_values()
		self._validate_unique_code()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_values(self):
		if flt(self.capacity_per_hour) <= 0:
			frappe.throw(_("Capacity per hour must be greater than zero."), title=_("Work Center"))
		if flt(self.efficiency_percent) <= 0:
			frappe.throw(_("Efficiency must be greater than zero."), title=_("Work Center"))

	def _validate_unique_code(self):
		existing = frappe.db.get_value(
			"Work Center",
			{"company": self.company, "work_center_code": self.work_center_code},
			"name",
		)
		if existing and existing != self.name:
			frappe.throw(_("Work Center Code must be unique per company."), title=_("Duplicate"))

