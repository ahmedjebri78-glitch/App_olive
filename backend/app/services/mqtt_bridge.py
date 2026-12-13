"""Optional MQTT client bridge for future production ESP32 / LoRaWAN ground stations."""

from __future__ import annotations

import json
import logging
from typing import Optional

from app.config import get_settings
from app.database import SessionLocal
from app.schemas.api_schemas import SensorMeasurementPayload
from app.services.sensor_service import SensorService

logger = logging.getLogger("oliveshield.mqtt")


class MqttSensorBridge:
    """Subscribes to ESP32 telemetry topics when MQTT_ENABLED=true."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Optional[object] = None

    def start(self) -> None:
        if not self.settings.mqtt_enabled:
            logger.info("MQTT bridge disabled (MQTT_ENABLED=false); using HTTP + Simulator.")
            return
        try:
            import paho.mqtt.client as mqtt  # type: ignore
        except ImportError:
            logger.warning("MQTT_ENABLED=true but paho-mqtt is not installed.")
            return

        client = mqtt.Client()

        def on_connect(cli, userdata, flags, rc):
            topic = f"{self.settings.mqtt_topic_prefix}/#"
            cli.subscribe(topic)
            logger.info("MQTT connected (rc=%s), subscribed to %s", rc, topic)

        def on_message(cli, userdata, msg):
            try:
                data = json.loads(msg.payload.decode("utf-8"))
                payload = SensorMeasurementPayload.model_validate(data)
                with SessionLocal() as db:
                    SensorService().ingest_measurement(db, payload, is_simulated=False, scenario_name="mqtt_live")
            except Exception as exc:
                logger.warning("Failed to ingest MQTT packet: %s", exc)

        client.on_connect = on_connect
        client.on_message = on_message
        client.connect_async(self.settings.mqtt_broker_host, self.settings.mqtt_broker_port, 60)
        client.loop_start()
        self._client = client

    def stop(self) -> None:
        if self._client is not None:
            try:
                self._client.loop_stop()  # type: ignore[attr-defined]
                self._client.disconnect()  # type: ignore[attr-defined]
            except Exception:
                pass
            self._client = None
