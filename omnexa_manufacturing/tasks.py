# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

from __future__ import annotations

import frappe
from frappe.utils import nowdate


def process_work_order_delay_alerts():
	"""Mark overdue active work orders as Delayed and add alert comments."""
	today = nowdate()
	rows = frappe.get_all(
		"Work Order",
		filters={
			"docstatus": 1,
			"status": ["in", ["Released", "In Progress"]],
			"planned_end_date": ["<", today],
		},
		fields=["name", "planned_end_date"],
	)

	for row in rows:
		doc = frappe.get_doc("Work Order", row.name)
		if doc.status != "Delayed":
			doc.db_set("status", "Delayed", update_modified=False)
		# Alert trail on the document timeline for managers/supervisors.
		doc.add_comment(
			"Comment",
			text=f"Delay Alert: Planned end date {row.planned_end_date} is overdue as of {today}.",
		)

