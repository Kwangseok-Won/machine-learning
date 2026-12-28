"""Exercise full-document selection and both layers of MJCF validation."""

import unittest

from check_models import schema_for, standalone, validate
from lxml import etree

import mujoco


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = schema_for("class")

    def test_selection(self):
        self.assertTrue(standalone("<mujoco><worldbody/></mujoco>"))
        for text in (
            '<robot name="arm"><mujoco><compiler/></mujoco></robot>',
            '<xacro:macro name="arm"/>',
            "<body><joint/></body>",
            "<mujoco><worldbody>...</worldbody></mujoco>",
            '<mujoco><option timestep="{dt}"/></mujoco>',
        ):
            with self.subTest(text=text):
                self.assertFalse(standalone(text))

    def test_xsd_rejects_typos(self):
        for text in (
            '<mujoco><option timstep="0.002"/></mujoco>',
            '<mujoco><worldbody><geom type="spher"/></worldbody></mujoco>',
        ):
            with self.subTest(text=text), self.assertRaises(etree.DocumentInvalid):
                validate(self.schema, text)

    def test_native_compiler_rejects_massless_body(self):
        xml = "<mujoco><worldbody><body><joint/></body></worldbody></mujoco>"
        validate(self.schema, xml)
        with self.assertRaisesRegex(ValueError, "mass and inertia"):
            mujoco.MjModel.from_xml_string(xml)


if __name__ == "__main__":
    unittest.main()
