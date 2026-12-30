# Consumptionmeter 13913

Import [Consumptionmeter v1.3](13913_Consumptionmeter_v1.3.hslz) in Gira HomeServer Expert. Select Charlez → Consumptionmeter. Use one instance per meter.

Connect **E1** to a cumulative energy reading in Wh. Use a numeric object for each kWh output A1–A10. No mode or external storage objects are required.

| Current | Previous | Period | Local reset |
|---|---|---|---|
| A1 | A6 | Hour | Start of each hour |
| A2 | A7 | Day | Midnight |
| A3 | A8 | Week | Monday at midnight |
| A4 | A9 | Month | First day of month |
| A5 | A10 | Year | 1 January |

A first reading of 12,300 Wh establishes the baseline. One minute later a reading of 12,550 Wh adds 0.250 kWh to every active period. Identical readings add nothing.

## Meter checks

The first positive reading establishes the baseline. Zero, negative and non-finite readings are ignored. A decrease or a rise above 36 kW × elapsed hours plus 0.100 kWh per reading is held for confirmation. The time allowance is capped at 24 hours. Check the limit against the load and meter resolution before use.

A normal reading cancels the pending anomaly. A repeated suspect value does not confirm it. If two suspect readings on the same side of the saved baseline increase by a plausible amount, only their difference counts. This protects against isolated spikes but can omit energy after a genuine meter reset or prolonged outage. It does not repair previously incorrect totals.

The 16 remanent slots retain their v1.2 layout. Each instance holds its pending sample and last acceptance time in RAM. Restart discards pending samples and uses a 600-second allowance (6.1 kWh) for the first check against a saved positive baseline.

The entire difference belongs to the period in which the reading arrives. The internal timer checks boundaries every minute, including when the meter is silent. At each boundary the block copies the completed total to its previous-period output before adding new readings. The previous value stays fixed until the next boundary. It is zero before the first rollover or when a whole intervening period was missed. The first completed period may be partial. For more accurate boundaries, arrange a reading just before rollover.

Sixteen remanent values retain the baseline, five current Wh totals, five period identifiers and five previous Wh totals. The original eleven slots retain their positions. Verify retention after upgrading. Preserve remanent data during project transfer. At first startup a positive initial value can establish the baseline. Zero never replaces the baseline. After restart the first new telegram is compared with the saved baseline. Outputs are sent at initialization and when changed.

## Optional KNX polling

1. Set E2 separately per instance. Use whole seconds from 1 to 86400. Zero (default) or invalid values disable polling. Start with 60 seconds.
2. Connect A11 to an Expert output box. Assign the command **Schalten/Abfragen → Abfragen** to the same external KNX communication object used on E1. Execute on every received 1, including repeated values. Do not select write, toggle or a full KNX scan. Never wire A11 directly to E1 or to the meter address.
3. Verify a GroupValueRead followed by a GroupValueResponse with the cumulative Wh value in the group monitor. Ensure the intended meter object answers reads. A11 alone cannot query a meter. If there is no response the baseline remains unchanged. The next request follows the regular schedule.

The first request occurs one interval after startup or interval change. Meter telegrams do not restart the polling timer. The calendar timer works independently. Each responding meter typically adds one read and one reply per interval. Back up the project and remanent data before upgrading. All 16 store positions are unchanged.

## Development

Run `python3 build.py` followed by `TZ=Europe/Brussels python3 check.py`. The tests simulate the HSL3 callbacks using the code embedded in the archive. Verify import and retention on your HomeServer.
