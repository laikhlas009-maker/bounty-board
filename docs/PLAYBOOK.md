# Playbook

## Operational Guide for Bounty Execution #1418

### Trading Risk & Position Size Calculator

To compute recommended position sizing and risk thresholds:

```bash
python3 solve.py --balance <ACCOUNT_BALANCE> --risk <RISK_PERCENTAGE> --entry <ENTRY_PRICE> --stop-loss <STOP_LOSS_PRICE>
```

Options:
- `--balance`: Total available trading account balance.
- `--risk`: Percentage of account balance risked on the trade (e.g., `1.5` for 1.5%).
- `--entry`: Planned entry price per unit.
- `--stop-loss`: Planned stop-loss price per unit.
