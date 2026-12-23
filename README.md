# Why do hotel bookings get cancelled?

Exploratory data analysis of 119,390 bookings from a city hotel and a resort hotel (arrivals July 2015 to August
2017): data quality audit, cleaning, six charts, and a list of what to settle before building a cancellation model.

The full analysis, with outputs, is in [`hotel_bookings_eda.ipynb`](hotel_bookings_eda.ipynb).

## Findings

All figures are associations, not causes. "Cancelled" includes no-shows. Unless stated, all rows are kept.

1. **The base rate depends on what counts as a booking.** After cleaning, 37.1% of 119,210 rows are cancelled. The
   file has no booking ID and many rows are identical; keeping one of each gives 27.5% of 87,230.
2. **Longer lead time goes with more cancellation, but not everywhere equally.** City hotel: 12% within a week, 71%
   beyond a year. Resort: 7% and 47%. In Online TA the pattern survives removing repeated rows; in Groups it shrinks
   from 17-80% to 14-45%. Among bookings without a deposit, the rate falls from 40% (181-365 days) to 21% (over a year).
3. **"Non Refund" bookings cancel 99% of the time, which needs explaining before use.** 97% are Groups or Offline
   TA/TO, their median lead time is 183 days against 57, and they are only 1,038 distinct rows out of 14,587. The rate
   is still 95% among the distinct rows. The data does not say why.
4. **Price within the same month is a weak signal.** Cancelled bookings were dearer in 18 of 26 months at the resort
   and in only 7 of 26 at the city hotel.
5. **Several columns leak the outcome or may do.** Not one of 7,409 bookings asking for parking was cancelled, and
   reassigned rooms cancel at 5% against 42%. Both look like values written at arrival.

![Cancellation rate by lead time and hotel](figures/01_lead_time_by_hotel.png)

![Cancellation rate by market segment, with and without repeated rows](figures/03_market_segment.png)

![Columns whose values probably depend on the outcome](figures/06_leakage_suspects.png)

## Quick start

Needs Python 3.12. The data is included, so no download or account is needed after installing.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
jupyter nbconvert --to notebook --execute --inplace hotel_bookings_eda.ipynb
```

The last command re-runs the notebook and rewrites the charts. To explore interactively, run `jupyter lab`.

## How it works

* `src/cleaning.py`: one function per decision. Each returns a new frame and a log of rows and cells changed.

  | Problem | Decision |
  | --- | --- |
  | `agent`, `company` are `NULL` | means "none": a category, never an imputed number |
  | 4 missing `children` | 0 |
  | 488 missing `country` | `Unknown` |
  | `meal` = `Undefined` | same as `SC` (data dictionary) |
  | 180 rows with zero guests | dropped |
  | ADR of -6.38 and 5400 | price blanked, row kept |
  | identical rows | kept; results compared without them |

* `src/stats.py`: Wilson confidence intervals, cancellation-rate tables, lead-time bands.
* The notebook lists which columns are usable at booking time, which need confirmation, and which leak.

## Limitations

* Two hotels, one country, 2015-2017. No claim that any of this transfers.
* No booking ID and no change history, so duplicates and the timing of values cannot be settled from the file.
* Which columns are safe at booking time is a judgement from their meaning; the hotel should confirm it.
* Confidence intervals assume independent rows and are too narrow for block bookings. No significance tests.
* Months are not equally covered: July and August appear in three years, the rest in two.
* No model is built; that is deliberately the next step.

## Structure

```
hotel_bookings_eda.ipynb   analysis with saved outputs
src/                       cleaning steps and statistics helpers
tests/                     pytest, on hand-made frames and on the real file
data/                      compressed CSV, source, licence, data dictionary
figures/                   charts written by the notebook
```

## Data and licence

Hotel booking demand by Antonio, de Almeida and Nunes (2019), *Data in Brief* 22, article under CC BY 4.0; details in
[`data/README.md`](data/README.md). The code is under the MIT licence.
