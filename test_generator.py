import unittest
from pathlib import Path
import tempfile
from mdm_generator.generator import MeterDataGenerator
from mdm_generator.exporters import export_csv, export_json, export_oracle_imd_xml


class TestMeterDataGenerator(unittest.TestCase):
    def setUp(self):
        self.gen = MeterDataGenerator(sp_id="SP-TEST-01", interval_minutes=15, seed=100)
        self.readings = self.gen.generate(days=2)

    def test_contains_all_anomalies(self):
        tags = {r.scenario_tag for r in self.readings}
        self.assertIn("SPIKE_ANOMALY", tags)
        self.assertIn("DUPLICATE_PAYLOAD", tags)
        self.assertIn("METER_EXCHANGE_REMOVAL", tags)
        self.assertIn("METER_EXCHANGE_INSTALL", tags)

    def test_meter_exchange_switches_device(self):
        devices = [r.device_id for r in self.readings]
        self.assertEqual(devices[0], "MTR-1001")
        self.assertEqual(devices[-1], "MTR-1002")

    def test_gap_reduces_total_record_count(self):
        self.assertEqual(len(self.readings), 190)

    def test_exporters_write_valid_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            csv_path = tmp / "out.csv"
            json_path = tmp / "out.json"
            xml_path = tmp / "out.xml"

            export_csv(self.readings, csv_path)
            export_json(self.readings, json_path)
            export_oracle_imd_xml(self.readings, xml_path)

            self.assertTrue(csv_path.exists() and csv_path.stat().st_size > 0)
            self.assertTrue(json_path.exists() and json_path.stat().st_size > 0)
            self.assertTrue(xml_path.exists() and xml_path.stat().st_size > 0)


if __name__ == "__main__":
    unittest.main()
