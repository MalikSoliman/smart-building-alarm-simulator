# Smart Building Alarm Simulator & Diagnostics Toolkit

A configuration-driven simulation of a smart building fire/alarm monitoring system, designed to demonstrate **applications engineering, systems integration, testing, and diagnostics workflows**.

This project focuses on **how systems are configured, tested, monitored, and diagnosed**, rather than heavy algorithmic coding.

---

## Key Capabilities
- YAML-based system configuration (building, devices, thresholds, logging)
- Alarm simulation for smoke and heat events
- System dependency detection (control panel offline)
- Time-stamped logging for alarm and critical events
- Diagnostics tool for configuration validation and log-based fault isolation
- Professional setup, test, and troubleshooting documentation

---

## Project Structure
```
src/        Simulator and diagnostics tools  
config/     System configuration (YAML)  
docs/       Setup, test procedures, troubleshooting guides  
logs/       Generated system logs  
```

---

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 src/simulator.py
python3 src/diagnose.py
```

---

## Test Scenarios Implemented

| Scenario | Description |
|-------|------------|
| Normal Conditions | All devices online, no alarms |
| Smoke Event | Smoke exceeds configured threshold |
| Heat Event | Temperature exceeds configured threshold |
| Control Panel Offline | System dependency fault detection |

All scenarios generate log evidence in `logs/system.log`.

---

## Diagnostics Workflow
1. Run the simulator to execute system scenarios
2. Review generated logs for alarm/critical events
3. Run diagnostics to validate configuration and summarize alarms

```bash
python3 src/simulator.py
python3 src/diagnose.py
```

---
[Smoke Detector] ----\
                      >---- [Control Panel] ----> logs/system.log ----> diagnose.py report
[Heat Detector]  ----/

## Why This Project
This project mirrors real-world **Applications Engineer, Systems Engineer, Integration/Test, and Field Service Engineering** responsibilities:
- configuration-driven behavior
- test execution and verification
- fault isolation
- customer-facing documentation
- system-level thinking

---

## Technologies Used
- Python
- YAML
- Structured logging
- Command-line diagnostics
