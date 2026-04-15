# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions = ["se.company = %(company)s", "se.docstatus = 1"]
	if filters.get("branch"):
		conditions.append("se.branch = %(branch)s")
	if filters.get("scrap_type"):
		conditions.append("se.scrap_type = %(scrap_type)s")
	if filters.get("from_date"):
		conditions.append("se.posting_date >= %(from_date)s")
	if filters.get("to_date"):
		conditions.append("se.posting_date <= %(to_date)s")

	allowed = get_allowed_branches(company=filters.company)
	if allowed is not None:
		if not allowed:
			return _columns(), []
		filters.allowed_branches = tuple(allowed)
		conditions.append("se.branch in %(allowed_branches)s")

	data = frappe.db.sql(
		f"""
		SELECT
			se.branch,
			se.scrap_type,
			se.accounting_treatment,
			COUNT(*) AS entries_count,
			SUM(se.qty) AS total_qty,
			SUM(se.scrap_value) AS total_scrap_value
		FROM `tabWork Order Scrap Entry` se
		WHERE {' AND '.join(conditions)}
		GROUP BY se.branch, se.scrap_type, se.accounting_treatment
		ORDER BY total_scrap_value DESC
		""",
		filters,
		as_dict=True,
	)

	return _columns(), data


def _columns():
	return [
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 140},
		{"label": _("Scrap Type"), "fieldname": "scrap_type", "fieldtype": "Data", "width": 120},
		{"label": _("Accounting Treatment"), "fieldname": "accounting_treatment", "fieldtype": "Data", "width": 190},
		{"label": _("Entries"), "fieldname": "entries_count", "fieldtype": "Int", "width": 90},
		{"label": _("Total Qty"), "fieldname": "total_qty", "fieldtype": "Float", "width": 100},
		{"label": _("Total Scrap Value"), "fieldname": "total_scrap_value", "fieldtype": "Currency", "width": 140},
	]

