import pickle
from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from geopy.distance import geodesic
from streamlit_folium import st_folium

MODEL_PATH = Path(__file__).with_name("linear_regression_model.pkl")
AVG_SPEED_MPH = 20  # assumed average speed, used only for the duration estimate

# Load the trained linear regression model (created by the notebook)
try:
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
except FileNotFoundError:
    st.error(f"Model file '{MODEL_PATH.name}' not found. Run the notebook to create it "
             "and place it in the same folder as app.py.")
    st.stop()

st.title("Chicago Taxi Fare Predictor")
st.write("Click the map to choose the pickup location first, then the dropoff location.")

# Session state: selected points, last prediction, and the last click already handled
for key in ("pickup_coords", "dropoff_coords", "prediction", "last_click"):
    st.session_state.setdefault(key, None)

# Map centered on Chicago, with a marker for each selected point
m = folium.Map(location=[41.8781, -87.6298], zoom_start=11)
if st.session_state.pickup_coords:
    folium.Marker(st.session_state.pickup_coords, popup="Pickup Location",
                  icon=folium.Icon(color="green")).add_to(m)
if st.session_state.dropoff_coords:
    folium.Marker(st.session_state.dropoff_coords, popup="Dropoff Location",
                  icon=folium.Icon(color="red")).add_to(m)

map_data = st_folium(m, height=400, width=700, key="map", returned_objects=["last_clicked"])

# Handle a new map click. st_folium keeps returning the previous click on every rerun,
# so a click is only used when it differs from the last one already handled.
click = (map_data or {}).get("last_clicked")
if click:
    coords = (click["lat"], click["lng"])
    if coords != st.session_state.last_click:
        st.session_state.last_click = coords
        if st.session_state.pickup_coords is None:
            st.session_state.pickup_coords = coords
            st.rerun()
        elif st.session_state.dropoff_coords is None:
            st.session_state.dropoff_coords = coords
            st.rerun()
        else:
            st.warning("Pickup and dropoff are already selected. Click Reset to choose new locations.")

if st.session_state.pickup_coords:
    st.write(f"Pickup Location: {st.session_state.pickup_coords}")
if st.session_state.dropoff_coords:
    st.write(f"Dropoff Location: {st.session_state.dropoff_coords}")

# Distance, duration and fare prediction
if st.session_state.pickup_coords and st.session_state.dropoff_coords:
    distance = geodesic(st.session_state.pickup_coords, st.session_state.dropoff_coords).miles
    duration = distance / AVG_SPEED_MPH * 60  # minutes
    st.write(f"Trip Distance (straight line): {distance:.2f} miles")
    st.write(f"Estimated Trip Duration: {duration:.2f} minutes (assuming {AVG_SPEED_MPH} mph)")

    if st.button("Predict Fare"):
        st.session_state.prediction = float(model.predict(pd.DataFrame({"trip_miles": [distance]}))[0])

    if st.session_state.prediction is not None:
        st.write(f"Predicted Fare: ${st.session_state.prediction:.2f}")

# Reset the selection (last_click is kept on purpose, so the old click is not reused)
if st.button("Reset"):
    st.session_state.pickup_coords = None
    st.session_state.dropoff_coords = None
    st.session_state.prediction = None
    st.rerun()
