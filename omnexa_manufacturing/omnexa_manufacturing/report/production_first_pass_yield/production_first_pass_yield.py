# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.utils import flt
from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions = ["qc.company = %(company)s", "qc.docstatus = 1"]
	if filters.get("branch"):
		conditions.append("qc.branch = %(branch)s")
	if filters.get("from_date"):
		conditions.append("qc.posting_date >= %(from_date)s")
	if filters.get("to_date"):
		conditions.append("qc.posting_date <= %(to_date)s")

	allowed = get_allowed_branches(company=filters.company)
	if allowed is not None:
		if not allowed:
			return _columns(), []
		filters.allowed_branches = tuple(allowed)
		conditions.append("qc.branch in %(allowed_branches)s")

	rows = frappe.db.sql(
		f"""
		SELECT
			qc.work_order,
			qc.branch,
			COUNT(*) AS total_checks,
			SUM(CASE WHEN qc.result = 'Pass' THEN 1 ELSE 0 END) AS pass_checks,
			SUM(CASE WHEN qc.result IN ('Fail', 'Rework') THEN 1 ELSE 0 END) AS failed_checks
		FROM `tabManufacturing Quality Check` qc
		WHERE {' AND '.join(conditions)}
		GROUP BY qc.work_order, qc.branch
		ORDER BY qc.work_order DESC
		""",
		filters,
		as_dict=True,
	)

	data = []
	for r in rows:
		total = flt(r.total_checks)
		passed = flt(r.pass_checks)
		fpy = (passed / total * 100.0) if total else 0.0
		data.append(
			{
				"work_order": r.work_order,
				"branch": r.branch,
				"total_checks": r.total_checks,
				"pass_checks": r.pass_checks,
				"failed_checks": r.failed_checks,
				"first_pass_yield": fpy,
			}
		)

	return _columns(), data


def _columns():
	return [
		{"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 130},
		{"label": _("Total Checks"), "fieldname": "total_checks", "fieldtype": "Int", "width": 100},
		{"label": _("Pass"), "fieldname": "pass_checks", "fieldtype": "Int", "width": 80},
		{"label": _("Fail/Rework"), "fieldname": "failed_checks", "fieldtype": "Int", "width": 100},
		{"label": _("First Pass Yield %"), "fieldname": "first_pass_yield", "fieldtype": "Percent", "width": 130},
	]

