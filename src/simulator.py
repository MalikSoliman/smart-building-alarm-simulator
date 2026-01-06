import argparse
import time
import yaml
import logging
from pathlib import Path


def load_config(config_path: str = "config/system.yaml") -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def setup_logging(log_cfg: dict, clear_log: bool = False):
    """
    Configure logging based on YAML config:
      logging:
        level: INFO
        output: logs/system.log
    """
    log_file = log_cfg.get("output", "logs/system.log")
    level_str = log_cfg.get("level", "INFO").upper()

    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    if clear_log and Path(log_file).exists():
        Path(log_file).unlink()

    level = getattr(logging, level_str, logging.INFO)

    # Avoid duplicate handlers if re-running in the same interpreter session
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()],
    )
    logging.info("Logging initialized. level=%s output=%s", level_str, log_file)


def print_system_status(cfg: dict):
    b = cfg.get("building", {})
    devices = cfg.get("devices", [])

    print("\n=== SMART BUILDING ALARM SIMULATOR ===")
    print(f"Building: {b.get('name', 'Unknown')} ({b.get('location', 'Unknown')})")
    print("Devices:")
    for d in devices:
        print(
            f"  - {d.get('id')} | {d.get('type')} | {d.get('location')} | status={d.get('status')}"
        )
    print("=====================================\n")


def get_device_by_type(cfg: dict, device_type: str) -> dict | None:
    for d in cfg.get("devices", []):
        if d.get("type") == device_type:
            return d
    return None


def check_control_panel(cfg: dict) -> bool:
    """
    If control panel is offline, log a CRITICAL dependency event.
    """
    cp = get_device_by_type(cfg, "control_panel")
    if not cp:
        logging.error("CRITICAL: No control_panel device found in configuration.")
        return False

    if cp.get("status") != "online":
        logging.error(
            "CRITICAL: Control panel %s is OFFLINE at %s",
            cp.get("id"),
            cp.get("location"),
        )
        return False

    logging.info("Control panel %s is online", cp.get("id"))
    return True


def simulate_sensor_scenario(cfg: dict, smoke_ppm: int, heat_c: int, scenario_name: str):
    thresholds = cfg.get("thresholds", {})
    smoke_alarm = thresholds.get("smoke_ppm_alarm", 150)
    heat_alarm = thresholds.get("heat_celsius_alarm", 70)

    logging.info("=== Scenario: %s ===", scenario_name)
    logging.info("Sensor readings: smoke_ppm=%s heat_c=%s", smoke_ppm, heat_c)

    alarms = []

    if smoke_ppm >= smoke_alarm:
        alarms.append(f"SMOKE ALARM (ppm={smoke_ppm} >= {smoke_alarm})")
        sd = get_device_by_type(cfg, "smoke_detector")
        if sd:
            sd["status"] = "alarm"

    if heat_c >= heat_alarm:
        alarms.append(f"HEAT ALARM (c={heat_c} >= {heat_alarm})")
        hd = get_device_by_type(cfg, "heat_detector")
        if hd:
            hd["status"] = "alarm"

    if alarms:
        for a in alarms:
            logging.error("ALARM: %s", a)
        print(f"[ALARM] {scenario_name} -> {', '.join(alarms)}")
    else:
        logging.info("No alarms triggered. System normal.")
        print(f"[OK] {scenario_name}")

    time.sleep(0.25)


def parse_args():
    p = argparse.ArgumentParser(description="Smart Building Alarm Simulator (config-driven)")
    p.add_argument(
        "--scenario",
        choices=["all", "normal", "smoke", "heat", "cp_offline"],
        default="all",
        help="Choose which scenario to run (default: all)",
    )
    p.add_argument("--smoke", type=int, default=None, help="Smoke ppm reading override")
    p.add_argument("--heat", type=int, default=None, help="Heat Celsius reading override")
    p.add_argument(
        "--mode",
        choices=["TEST", "NORMAL"],
        default="TEST",
        help="Run mode label for logs/console (default: TEST)",
    )
    p.add_argument(
        "--clear-log",
        action="store_true",
        help="Delete logs/system.log before running",
    )
    return p.parse_args()


def main():
    args = parse_args()
    cfg = load_config()

    setup_logging(cfg.get("logging", {}), clear_log=args.clear_log)
    logging.info("System running in %s mode", args.mode)

    print_system_status(cfg)
    logging.info("System boot completed for %s", cfg.get("building", {}).get("name", "Unknown"))

    # Always check dependency status first
    cp_ok = check_control_panel(cfg)
    if not cp_ok:
        print("[CRITICAL] Control panel offline — alarms may not propagate correctly")

    # Default readings (can override via CLI)
    normal_smoke = 20 if args.smoke is None else args.smoke
    normal_heat = 22 if args.heat is None else args.heat

    # Scenario execution
    if args.scenario == "cp_offline":
        cp = get_device_by_type(cfg, "control_panel")
        if cp and cp.get("status") != "online":
            logging.warning("Scenario note: control panel is configured as %s", cp.get("status"))
        print("\nNext step:\n  python3 src/diagnose.py\n")
        return

    if args.scenario in ("all", "normal"):
        simulate_sensor_scenario(cfg, smoke_ppm=20, heat_c=22, scenario_name="Normal conditions")

    if args.scenario in ("all", "smoke"):
        simulate_sensor_scenario(
            cfg,
            smoke_ppm=(180 if args.smoke is None else args.smoke),
            heat_c=22,
            scenario_name="Smoke event",
        )

    if args.scenario in ("all", "heat"):
        simulate_sensor_scenario(
            cfg,
            smoke_ppm=20,
            heat_c=(85 if args.heat is None else args.heat),
            scenario_name="Heat event",
        )

    # If CP is offline, annotate at the end too (helpful for logs)
    cp = get_device_by_type(cfg, "control_panel")
    if cp and cp.get("status") != "online":
        logging.warning("Scenario note: control panel is configured as %s", cp.get("status"))

    print("\nNext step:\n  python3 src/diagnose.py\n")


if __name__ == "__main__":
    main()
