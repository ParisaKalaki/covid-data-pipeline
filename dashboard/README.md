# COVID Data Pipeline Dashboard

## Overview

This project visualizes U.S. county-level COVID-19 cases for the years **2020, 2021, and 2022**.  
The dashboard is interactive and built using **Looker Studio**, with data sourced from **BigQuery** tables created by the Airflow + Spark pipeline.

---

## Data Pipeline

1. **Upload raw CSVs**: All county-level datasets for 2020–2022 are uploaded to a **Google Cloud Storage (GCS) data lake**.
2. **Transform data**: Spark processes the data, filtering by date and performing a random sampling (10%) to reduce dataset size.
3. **Upload Parquet to GCS**: The processed data is written as Parquet files partitioned by `year`.
4. **Load into BigQuery**: Parquet files are loaded into the BigQuery dataset `covid_data`.
5. **Create analytical tables**:
   - `covid_cases`: main table with all sampled records
   - `state_cases`: aggregated totals by **state and year**
   - `time_series_cases`: aggregated totals by **date and year**

---

## Dashboard Details

- **Platform**: Looker Studio
- **Data Source**: BigQuery tables:
  - `covid_cases`
  - `state_cases`
  - `time_series_cases`

### Tiles

1. **State Cases (Bar Chart)**
   - Shows total COVID cases and deaths per state.
   - Controlled by the **Year dropdown**.

2. **Time Series (Line Chart)**
   - Shows daily COVID cases and deaths over time.
   - Updates dynamically based on the **Year dropdown** selection.

---

## Filters

- **Year Dropdown**: Selecting a year updates **both the state-level bar chart and the time series chart** to show only data for that year.

---

## How to Access

- **Live Dashboard**: https://lookerstudio.google.com/reporting/97f9f07a-519b-404b-a287-03aeee95ec54

## Dashboard Behavior by Year

### 📅 Year = 2020

![Dashboard 2020](./screen-shots/2020-covid-cases.png)

- Shows COVID trends and state distribution for 2020
- Lower overall case counts compared to later years

---

### 📅 Year = 2021

![Dashboard 2021](./screen-shots/2021-covid-cases.png)

- Significant increase in total cases
- Different state distribution patterns

---

### 📅 Year = 2022

![Dashboard 2022](./screen-shots/2022-covid-cases.png)

- Continued trends with variations across states
- Time series reflects updated case dynamics

---

## Key Feature

- The **Year dropdown filter** dynamically updates:
  - 📊 Bar chart (state-level aggregation)
  - 📈 Time series chart (date-based trends)
