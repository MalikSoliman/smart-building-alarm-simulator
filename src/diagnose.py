import argparse
import yaml
from pathlib import Path
from datetime import datetime


def load_config(config_path: str = "config/system.yaml") -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def basic_config_checks(cfg: dict) -> list[str]:
    issues = []

    building = cfg.get("building", {})
    if not building.get("name"):
        issues.append("Missing building.name in config")
    if not building.get("location"):
        issues.append("Missing building.location in config")

    devices = cfg.get("devices", [])
    if not devices:
        issues.append("No devices defined in config")

    ids = [d.get("id") for d in devices]
    if any(i is None for i in ids):
        issues.append("One or more devices missing an id")
    if len(ids) != len(set(ids)):
        issues.append("Duplicate device ids found")

    types = [d.get("type") for d in devices]
    required_types = {"smoke_detector", "heat_detector", "control_panel"}
    missing = required_types - set(types)
    if missing:
        issues.append(f"Missing required device type(s): {', '.join(sorted(missing))}")

    thresholds = cfg.get("thresholds", {})
    if "smoke_ppm_alarm" not in thresholds:
        issues.append("Missing thresholds.smoke_ppm_alarm")
    if "heat_celsius_alarm" not in thresholds:
        issues.append("Missing thresholds.heat_celsius_alarm")

    logging_cfg = cfg.get("logging", {})
    if not logging_cfg.get("output"):
        issues.append("Missing logging.output (log file path)")
    if not logging_cfg.get("level"):
        issues.append("Missing logging.level")

    return issues


def read_alarm_lines(log_path: str) -> list[str]:
    p = Path(log_path)
    if not p.exists():
        return []

    alarm_lines = []
    with p.open("r") as f:
        for line in f:
            if "ALARM:" in line or "CRITICAL:" in line:
                alarm_lines.append(line.strip())
    return alarm_lines


def parse_args():
    p = argparse.ArgumentParser(description="Smart Building Diagnostics Tool")
    p.add_argument(
        "--report",
        type=str,
        default=None,
        help="Write diagnostics output to a report file (e.g., reports/diagnostics.txt)",
    )
    p.add_argument(
        "--tail",
        type=int,
        default=10,
        help="How many recent alarm/critical lines to display (default: 10)",
    )
    return p.parse_args()


def format_report(cfg: dict, issues: list[str], alarm_lines: list[str], tail_n: int) -> str:
    building = cfg.get("building", {})
    log_path = cfg.get("logging", {}).get("output", "logs/system.log")

    lines = []
    lines.append("=== DIAGNOSTICS REPORT ===")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"Building: {building.get('name', 'Unknown')} ({building.get('location', 'Unknown')})")
    lines.append("")

    if issues:
        lines.append("Config Checks: FAILED")
        for i in issues:
            lines.append(f"  - {i}")
    else:
        lines.append("Config Checks: PASSED")

    lines.append("")
    lines.append("Log Review:")
    if not Path(log_path).exists():
        lines.append(f"  - Log file not found: {log_path}")
    else:
        lines.append(f"  - Alarm/Critical events found: {len(alarm_lines)}")
        if alarm_lines:
            lines.append(f"  - Recent alarm lines (up to last {min(tail_n, len(alarm_lines))}):")
            for a in alarm_lines[-tail_n:]:
                lines.append(f"    • {a}")

    cp = next((d for d in cfg.get("devices", []) if d.get("type") == "control_panel"), None)
    if cp:
        lines.append("")
        lines.append("Control Panel Status (from config):")
        lines.append(f"  - {cp.get('id')} status={cp.get('status')} location={cp.get('location')}")

    lines.append("")
    lines.append("Next step: run simulator, then re-run diagnose to verify new events.")
    lines.append("")
    return "\n".join(lines)


def main():
    args = parse_args()
    cfg = load_config()

    issues = basic_config_checks(cfg)
    log_path = cfg.get("logging", {}).get("output", "logs/system.log")
    alarm_lines = read_alarm_lines(log_path)

    report_text = format_report(cfg, issues, alarm_lines, tail_n=args.tail)

    print(report_text)

    if args.report:
        out_path = Path(args.report)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report_text, encoding="utf-8")
        print(f"[OK] Wrote report to: {out_path}")


if __name__ == "__main__":
    main()
