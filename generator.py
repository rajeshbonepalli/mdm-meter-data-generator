from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
import math
import random
from typing import List, Dict, Any, Optional


@dataclass
class MeterReading:
    sp_id: str
    device_id: str
    serial_num: str
    end_date_time: str
    interval_val: float
    register_read: float
    uom: str
    head_end_status: str
    scenario_tag: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class MeterDataGenerator:
    def __init__(
        self,
        sp_id: str = "SP-8849201",
        interval_minutes: int = 15,
        uom: str = "KWH",
        tz_offset_hours: int = -7,
        seed: int = 42,
        meter_prefix: int = 1000,
    ):
        self.sp_id = sp_id
        self.interval_minutes = interval_minutes
        self.uom = uom
        self.tz = timezone(timedelta(hours=tz_offset_hours))
        self.rng = random.Random(seed)
        self.meter_prefix = meter_prefix

    def _baseline_usage(self, ts: datetime) -> float:
        """Simulates a diurnal load curve scaled to interval duration."""
        hour_fraction = ts.hour + ts.minute / 60.0
        diurnal_factor = 1.0 + 0.5 * math.sin((hour_fraction - 10) * math.pi / 12)
        hourly_kwh = max(0.2, diurnal_factor * self.rng.uniform(0.8, 1.3))
        scale = self.interval_minutes / 60.0
        return round(hourly_kwh * scale, 3)

    def generate(
        self,
        days: int = 2,
        start_time: Optional[datetime] = None,
        inject_gap: bool = True,
        inject_spike: bool = True,
        inject_duplicate: bool = True,
        inject_exchange: bool = True,
    ) -> List[MeterReading]:
        if start_time is None:
            start_time = datetime(2026, 12, 1, 0, 0, tzinfo=self.tz)

        total_steps = int((days * 24 * 60) / self.interval_minutes)
        steps_per_day = int((24 * 60) / self.interval_minutes)

        meter_old = {
            "id": f"MTR-{self.meter_prefix + 1}",
            "serial": f"SN-{self.meter_prefix + 9001}",
            "register": round(self.rng.uniform(5000.0, 25000.0), 3),
        }
        meter_new = {
            "id": f"MTR-{self.meter_prefix + 2}",
            "serial": f"SN-{self.meter_prefix + 9002}",
            "register": 0.000,
        }
        current_meter = meter_old

        gap_start = int(steps_per_day * 0.15)
        gap_end = gap_start + 3
        spike_step = int(steps_per_day * 0.58)
        dup_step = int(steps_per_day * 0.75)
        exchange_step = int(steps_per_day * 1.15) if days >= 2 else int(steps_per_day * 0.85)

        readings: List[MeterReading] = []

        for step in range(total_steps):
            ts = start_time + timedelta(minutes=self.interval_minutes * step)
            ts_str = ts.isoformat()

            # 1. GAP SCENARIO
            if inject_gap and gap_start <= step <= gap_end:
                missed_usage = self._baseline_usage(ts)
                current_meter["register"] = round(current_meter["register"] + missed_usage, 3)
                continue

            # 2. METER EXCHANGE SCENARIO
            if inject_exchange and step == exchange_step:
                readings.append(
                    MeterReading(
                        sp_id=self.sp_id,
                        device_id=current_meter["id"],
                        serial_num=current_meter["serial"],
                        end_date_time=ts_str,
                        interval_val=0.0,
                        register_read=round(current_meter["register"], 3),
                        uom=self.uom,
                        head_end_status="FINAL",
                        scenario_tag="METER_EXCHANGE_REMOVAL",
                    )
                )
                current_meter = meter_new
                readings.append(
                    MeterReading(
                        sp_id=self.sp_id,
                        device_id=current_meter["id"],
                        serial_num=current_meter["serial"],
                        end_date_time=ts_str,
                        interval_val=0.0,
                        register_read=round(current_meter["register"], 3),
                        uom=self.uom,
                        head_end_status="INITIAL",
                        scenario_tag="METER_EXCHANGE_INSTALL",
                    )
                )
                continue

            usage = self._baseline_usage(ts)
            tag = "NORMAL"

            # 3. SPIKE SCENARIO
            if inject_spike and step == spike_step:
                usage = round(usage * 45.0, 3)
                tag = "SPIKE_ANOMALY"

            current_meter["register"] = round(current_meter["register"] + usage, 3)

            record = MeterReading(
                sp_id=self.sp_id,
                device_id=current_meter["id"],
                serial_num=current_meter["serial"],
                end_date_time=ts_str,
                interval_val=usage,
                register_read=current_meter["register"],
                uom=self.uom,
                head_end_status="OK",
                scenario_tag=tag,
            )
            readings.append(record)

            # 4. DUPLICATE SCENARIO
            if inject_duplicate and step == dup_step:
                dup_record = MeterReading(
                    sp_id=record.sp_id,
                    device_id=record.device_id,
                    serial_num=record.serial_num,
                    end_date_time=record.end_date_time,
                    interval_val=record.interval_val,
                    register_read=record.register_read,
                    uom=record.uom,
                    head_end_status=record.head_end_status,
                    scenario_tag="DUPLICATE_PAYLOAD",
                )
                readings.append(dup_record)

        return readings
