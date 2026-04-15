# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions = ["rw.company = %(company)s", "rw.docstatus = 1"]
	if filters.get("branch"):
		conditions.append("rw.branch = %(branch)s")
	if filters.get("from_date"):
		conditions.append("rw.posting_date >= %(from_date)s")
	if filters.get("to_date"):
		conditions.append("rw.posting_date <= %(to_date)s")

	allowed = get_allowed_branches(company=filters.company)
	if allowed is not None:
		if not allowed:
			return _columns(), []
		filters.allowed_branches = tuple(allowed)
		conditions.append("rw.branch in %(allowed_branches)s")

	data = frappe.db.sql(
		f"""
		SELECT
			rw.branch,
			rw.work_order,
			COUNT(*) AS rework_count,
			SUM(rw.qty) AS total_rework_qty,
			SUM(rw.rework_cost) AS total_rework_cost
		FROM `tabManufacturing Rework Order` rw
		WHERE {' AND '.join(conditions)}
		GROUP BY rw.branch, rw.work_order
		ORDER BY total_rework_cost DESC
		""",
		filters,
		as_dict=True,
	)
	return _columns(), data


def _columns():
	return [
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 130},
		{"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
		{"label": _("Rework Count"), "fieldname": "rework_count", "fieldtype": "Int", "width": 100},
		{"label": _("Rework Qty"), "fieldname": "total_rework_qty", "fieldtype": "Float", "width": 100},
		{"label": _("Rework Cost"), "fieldname": "total_rework_cost", "fieldtype": "Currency", "width": 130},
	]

