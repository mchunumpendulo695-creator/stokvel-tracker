# Festive-season road deaths by province

**Question:** which South African provinces had the most road deaths relative to their registered vehicles?

**Finding:** Gauteng had the most deaths (316) but the lowest rate. Eastern Cape had the highest rate, about four times Gauteng’s.

## Results: 1 December 2023 to 11 January 2024

| Province | Deaths | Registered vehicles | Deaths per 100,000 vehicles |
| :--- | ---: | ---: | ---: |
| Eastern Cape | 217 | 859,167 | 25.3 |
| Limpopo | 182 | 789,859 | 23.0 |
| Mpumalanga | 167 | 928,611 | 18.0 |
| Northern Cape | 51 | 295,367 | 17.3 |
| KwaZulu-Natal | 257 | 1,763,284 | 14.6 |
| North West | 96 | 665,967 | 14.4 |
| Free State | 89 | 648,667 | 13.7 |
| Western Cape | 177 | 2,142,628 | 8.3 |
| Gauteng | 316 | 5,039,485 | 6.3 |

`rate = deaths / registered vehicles × 100,000`

## Source

Road Traffic Management Corporation (RTMC), *State of Road Safety Report, 2023-2024 Festive*.

- Deaths: Table 2, page 21
- Registered vehicles, December 2023: Table 4, page 31

The PDF is not included in this repository.

## How it works

| File | What it does |
| :--- | :--- |
| `extract.py` | Reads deaths by province from page 21 and saves `data/fatalities.csv` |
| `vehicles.py` | Reads registered vehicles by province from page 31 |
| `analyse.py` | Calculates each province’s rate and ranks them |

## Run it

Save the report as `data/report.pdf`, then:

```
pip install -r requirements.txt
python extract.py
python analyse.py
```

## Checks

The scripts stop if the provinces do not add up to the national total. This would not catch two provinces being swapped, so compare the values with the report.

## Limits

- One festive period only, so this is not a trend or an annual rate.
- Vehicle totals include towed vehicles such as trailers.
- Vehicles are not necessarily driven in the province where they are registered.
- The rates do not show why crashes happen or which roads are dangerous.
- The scripts rely on page positions in this report and will probably not work on another.