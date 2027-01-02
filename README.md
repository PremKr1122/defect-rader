# Defect Radar
Finds product defects early from customer reviews.

## Features
- Detects negative reviews (TF-IDF + logistic regression)
- Groups complaints by issue (sentence embeddings + KMeans)
- Alerts on quarterly complaint spikes
- CSV upload, product selection and human correction (MySQL)

## Results
On reviews from 20 held-out products: recall 0.94 and precision 0.77 for negative reviews.
Labels come from star ratings (1-2 negative, 4-5 positive).

## Run locally
1. Download Appliances.jsonl (Amazon Reviews 2023, McAuley Lab) into `data/`.
2. `pip install -r backend/requirements.txt`
3. Create the `defect_radar` database, run `backend/app/databases/init.sql`, copy `.env.example` to `.env`.
4. `python make-sample.py`
5. `python -m ml.src.components.data_cleaning`
6. `python -m ml.src.components.sentiment_model`
7. `python -m ml.src.components.issue_clustering`
8. `uvicorn backend.app.main:app --reload`

Tests: `python -m pytest backend/tests`

## Limitations
- Six clusters are fixed per product, and labels are keywords.
- Some alerts rest on only a few complaints.
- Corrections update the dashboard but do not retrain the models.
- No login. Add one before exposing uploads or corrections publicly.
- Photo damage detection is a training script only, not part of the app.
