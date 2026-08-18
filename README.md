# Quickbite: Food Delivery Operations Root-Cause Analytics

A synthetic but realistic multi-table dataset modeling food delivery
operations across Dublin, Cork, and Galway, designed to support root-cause
analysis of late deliveries and their impact on customer ratings.

## Tech Stack
- Python (data generation scripts)
- Pandas, NumPy

## What it does
- Generates a relational dataset spanning customers, riders, restaurants,
  orders, and complaints (5,000 customers, 450 restaurants)
- Deliberately encodes realistic root-cause delay patterns: city-centre
  zone congestion, Friday/Saturday peak-hour rider shortages, and
  restaurant-level prep-time inaccuracy
- Built to support downstream BI/analytics work investigating what
  actually drives late deliveries and poor ratings

## Files
- `Notebooks/` — data generation scripts
- `Datasets/` — generated customers, riders, restaurants, orders, and
  complaints data

## Status
Full analysis and BI report built on top of this dataset is in progress.

## Course Context
Built for the BIBA (Business Intelligence & Business Analytics) module,
MSc Data Analytics, National College of Ireland.