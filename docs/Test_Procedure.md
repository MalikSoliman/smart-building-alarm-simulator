# Test Procedure

## Objective
Verify alarm behavior and system dependency handling using repeatable scenarios.

This procedure mirrors how applications and field engineers validate systems during commissioning or troubleshooting.

---

## Preconditions
- Configuration file exists at `config/system.yaml`
- Python dependencies installed
- Logs directory present

---

## Test Scenarios
1. Normal operation (no alarms expected)
2. Smoke alarm triggered
3. Heat alarm triggered
4. Control panel offline condition

---

## Test Execution Steps

1. Run simulator with a clean log:
```bash
python3 src/simulator.py --clear-log --mode TEST --scenario all
