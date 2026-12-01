# Chicago Taxi Fare Predictor

A course project (*tugas besar*) that cleans Chicago taxi trip data, fits a simple fare model and serves it in a Streamlit app: click a pickup and a dropoff point on a map of Chicago and get the trip distance, an estimated duration and a predicted fare.

## What is in this project

| Part | Where | What it does |
|---|---|---|
| Data preparation | `notebooks/Chicago_Taxi_Tubes.ipynb`, sections 1-5 | Merges three CSV extracts (218,920 rows), drops incomplete and duplicate rows, previews the trips table in BigQuery, and filters a larger trip table (906,064 rows) to valid trips (829,957 rows) |
| Model | same notebook, section 6 | Linear regression: `fare` from `trip_miles`, 80/20 train/test split |
| App | `app/app.py`, notebook sections 7-8 | Streamlit app with an interactive Folium map |

## The app

1. Click the map once for the **pickup** point and once for the **dropoff** point.
2. The app shows the straight-line distance in miles and a duration estimate (assuming 20 mph).
3. **Predict Fare** returns the fare predicted by the linear regression.
4. **Reset** clears the selection.

## Data

The notebook works with Chicago taxi trip records (columns such as `trip_start_timestamp`, `trip_seconds`, `trip_miles`, `fare`, `tips`, `tolls`, `extras`, `trip_total`, `payment_type`, community areas and pickup/dropoff coordinates). The data files are not included in this repository because of their size. The notebook expects:

* `chicago_taxi_data_full1.csv`, `chicago_taxi_data_full2.csv`, `chicago_taxi_data_full3.csv` (three extracts, 23 columns each)
* `taxi_df.csv` (the larger trip table used for modelling, 21 columns)

## Model

`fare = intercept + coefficient x trip_miles`, fitted with scikit-learn's `LinearRegression` on 80% of the 829,957 valid trips (`random_state=42`). The notebook prints MAE, RMSE and R² on the remaining 20% in section 6.

## Limitations

* **One feature only.** The model sees the distance and nothing else (no time of day, waiting time, tolls, tips or payment type).
* **Straight-line vs road distance.** The model is trained on the recorded trip distance, but the app feeds it the straight-line distance between the two clicked points. Road distance is longer, so the app will tend to underestimate the fare.
* **Duration is an assumption**, not a prediction: distance divided by a fixed 20 mph.
* **Heavy row loss in the first cleaning step.** Dropping every row with a missing value removes 63% of the first three extracts, mostly because the census-tract columns are often empty. That cleaned table is not used for the model; the model uses `taxi_df.csv`.
* No result tables are reported here; run section 6 of the notebook for the error metrics.

## Running it

**In Google Colab** (as in the notebook): open `notebooks/Chicago_Taxi_Tubes.ipynb`, upload the CSV files to `/content`, store your ngrok token as the Colab secret `NGROK_AUTHTOKEN`, and run the cells in order. Section 4 needs a BigQuery table of your own; replace `YOUR_GCP_PROJECT_ID` or skip that section.

**Locally** (app only):

```bash
pip install -r requirements.txt
# run the notebook once to create linear_regression_model.pkl, then put it next to app.py
streamlit run app/app.py
```

## Repository structure

```
app/
  app.py                      Streamlit app
notebooks/
  Chicago_Taxi_Tubes.ipynb    data preparation, model, app launch in Colab
requirements.txt
```

## Author

Gavi
