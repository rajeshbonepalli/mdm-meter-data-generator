import csv
import json
from pathlib import Path
from typing import List
import xml.etree.ElementTree as ET
from xml.dom import minidom

from .generator import MeterReading


def export_csv(readings: List[MeterReading], filepath: Path) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    if not readings:
        return

    fieldnames = list(readings[0].to_dict().keys())
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in readings:
            writer.writerow(r.to_dict())


def export_json(readings: List[MeterReading], filepath: Path) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "MDM_AMI_INGEST_V1",
        "recordCount": len(readings),
        "measurements": [r.to_dict() for r in readings],
    }
    with open(filepath, mode="w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def export_oracle_imd_xml(readings: List[MeterReading], filepath: Path) -> None:
    """Exports readings grouped by Service Point & Device ID into an Oracle Utilities D1-InitialMeasurementData XML structure."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element("D1-InitialMeasurementDataBatch")

    grouped: List[List[MeterReading]] = []
    for r in readings:
        if not grouped or (grouped[-1][0].sp_id, grouped[-1][0].device_id) != (r.sp_id, r.device_id):
            grouped.append([r])
        else:
            grouped[-1].append(r)

    for block in grouped:
        first = block[0]
        imd = ET.SubElement(root, "D1-InitialMeasurementData")
        ET.SubElement(imd, "servicePointId").text = first.sp_id
        ET.SubElement(imd, "deviceIdentifier").text = first.device_id
        ET.SubElement(imd, "serialNumber").text = first.serial_num
        ET.SubElement(imd, "uom").text = first.uom

        intervals_el = ET.SubElement(imd, "intervals")
        for idx, item in enumerate(block, start=1):
            row_el = ET.SubElement(intervals_el, "interval", seq=str(idx))
            ET.SubElement(row_el, "endDateTime").text = item.end_date_time
            ET.SubElement(row_el, "quantity").text = f"{item.interval_val:.3f}"
            ET.SubElement(row_el, "registerReading").text = f"{item.register_read:.3f}"
            ET.SubElement(row_el, "conditionCode").text = item.head_end_status
            ET.SubElement(row_el, "testScenario").text = item.scenario_tag

    rough_string = ET.tostring(root, encoding="utf-8")
    pretty_xml = minidom.parseString(rough_string).toprettyxml(indent="  ")
    with open(filepath, mode="w", encoding="utf-8") as f:
        f.write(pretty_xml)
