# Data

`raw/hotels.csv.gz`: Hotel booking demand, 119,390 rows and 32 columns, one row per booking for a city hotel and a
resort hotel (arrivals July 2015 to August 2017). Gzip of the CSV, otherwise unchanged.

## Source and licence

* Article: Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief*, 22.
  https://www.sciencedirect.com/science/article/pii/S2352340918315191 (article licence: CC BY 4.0).
* This copy: the TidyTuesday repository,
  https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11
* Also on Kaggle as `jessemostipak/hotel-booking-demand`.

## Data dictionary

Short form of the dictionary published with the TidyTuesday copy.

| Column | Meaning |
| --- | --- |
| `hotel` | Resort Hotel or City Hotel |
| `is_canceled` | 1 if cancelled or no-show |
| `lead_time` | days between entering the booking and arrival |
| `arrival_date_year`, `_month`, `_week_number`, `_day_of_month` | arrival date |
| `stays_in_weekend_nights`, `stays_in_week_nights` | nights booked |
| `adults`, `children`, `babies` | guests |
| `meal` | BB, HB, FB, SC; `Undefined` also means no meal package |
| `country` | guest's country, ISO 3166 alpha-3 |
| `market_segment`, `distribution_channel` | how the booking was made; TA = travel agent, TO = tour operator |
| `is_repeated_guest` | 1 if a returning guest |
| `previous_cancellations`, `previous_bookings_not_canceled` | the customer's history before this booking |
| `reserved_room_type`, `assigned_room_type` | anonymised room codes |
| `booking_changes` | amendments made until check-in or cancellation |
| `deposit_type` | No Deposit, Non Refund (full stay cost), Refundable (part of it) |
| `agent`, `company` | anonymised IDs; `NULL` means none |
| `days_in_waiting_list` | days waited before confirmation |
| `customer_type` | Transient, Transient-Party, Contract, Group |
| `adr` | average daily rate: lodging transactions divided by nights (currency not stated in the dictionary) |
| `required_car_parking_spaces`, `total_of_special_requests` | requests made by the customer |
| `reservation_status`, `reservation_status_date` | final status and when it was set |
