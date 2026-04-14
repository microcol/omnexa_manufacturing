from frappe.tests.utils import FrappeTestCase

from omnexa_manufacturing import hooks, license_gate


class TestManufacturingLicenseSmoke(FrappeTestCase):
	def test_license_gate_is_wired(self):
		self.assertEqual(hooks.before_request, ["omnexa_manufacturing.license_gate.before_request"])
		self.assertEqual(license_gate._APP, "omnexa_manufacturing")
