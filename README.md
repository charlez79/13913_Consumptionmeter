# Consumptionmeter 13913

Import [Consumptionmeter v1.1](13913_Consumptionmeter_v1.1.hslz) in Gira HomeServer Expert. Select Charlez → Consumptionmeter. Use one instance per meter.

Connect **E1** to a cumulative energy reading in Wh. Use a numeric object for each kWh output. No mode or external storage objects are required.

| Current | Previous | Period | Local reset |
|---|---|---|---|
| A1 | A6 | Hour | Start of each hour |
| A2 | A7 | Day | Midnight |
| A3 | A8 | Week | Monday at midnight |
| A4 | A9 | Month | First day of month |
| A5 | A10 | Year | 1 January |

A first reading of 12,300 Wh establishes the baseline. A subsequent reading of 12,550 Wh adds 0.250 kWh to every active period. Identical readings add nothing. A lower reading becomes the new baseline. Avoid temporary zero telegrams because the next increase would be counted in full.

The entire difference belongs to the period in which the reading arrives. The internal timer checks boundaries every minute, including when the meter is silent. At each boundary the block copies the completed total to its previous-period output before adding new readings. The previous value stays fixed until the next boundary. It is zero before the first rollover or when a whole intervening period was missed. The first completed period may be partial. For more accurate boundaries, arrange a reading just before rollover.

Sixteen remanent values retain the baseline, five current Wh totals, five period identifiers and five previous Wh totals. The original eleven slots retain their positions. Verify retention after upgrading. Preserve remanent data during project transfer. At first startup a positive initial value can establish the baseline. Initial zero is ignored until an input telegram arrives. After restart the first new telegram is compared with the saved baseline. Outputs are sent at initialization and when changed.

## Development

Run `python3 build.py` followed by `TZ=Europe/Brussels python3 check.py`. The tests simulate the HSL3 callbacks using the code embedded in the archive. Verify import and retention on your HomeServer.
