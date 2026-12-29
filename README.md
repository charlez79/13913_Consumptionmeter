# Consumptionmeter 13913

Import [Consumptionmeter v1.0](13913_Consumptionmeter_v1.0.hslz) in Gira HomeServer Expert. Select Charlez → Consumptionmeter. Use one instance per meter.

Connect **E1** to a cumulative energy reading in Wh. Use a numeric object for each kWh output. No mode or external storage objects are required.

| Output | Current period | Local reset |
|---|---|---|
| A1 | Hour | Start of each hour |
| A2 | Day | Midnight |
| A3 | Week | Monday at midnight |
| A4 | Month | First day of month |
| A5 | Year | 1 January |

A first reading of 12,300 Wh establishes the baseline. A subsequent reading of 12,550 Wh adds 0.250 kWh to every active period. Identical readings add nothing. A lower reading becomes the new baseline. Avoid temporary zero telegrams because the next increase would be counted in full.

The entire difference belongs to the period in which the reading arrives. The internal timer checks boundaries every minute, including when the meter is silent. Closed periods are not archived. For more accurate boundaries, arrange a reading just before rollover.

Eleven remanent values retain the baseline, five Wh totals and five period identifiers. Preserve remanent data during project transfer. At first startup a positive initial value can establish the baseline. Initial zero is ignored until an input telegram arrives. After restart the first new telegram is compared with the saved baseline. Outputs are sent at initialization and when changed.

## Development

Run `python3 build.py` followed by `TZ=Europe/Brussels python3 check.py`. The tests simulate the HSL3 callbacks using the code embedded in the archive. Verify import and retention on your HomeServer.
