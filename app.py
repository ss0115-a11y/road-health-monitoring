import streamlit as st
import cv2
import tempfile
import time
import random
import math
import numpy as np
import pandas as pd
import datetime
import folium
import os
import requests
from ultralytics import YOLO
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster, HeatMap
from sklearn.cluster import DBSCAN
import streamlit.components.v1 as components

# --- PAGE CONFIG ---
st.set_page_config(page_title="Road Health Monitor v11", layout="wide")

st.title("🚧 Road Health Monitor (YOLOv11 + DBSCAN)")
st.markdown("Automated defect detection using **YOLOv11**, **DBSCAN Clustering**, and **Geospatial Mapping**.")

# --- SIDEBAR CONFIG ---
st.sidebar.header("Settings")
confidence = st.sidebar.slider("Model Confidence", 0.05, 1.0, 0.25, help="Adjust detection sensitivity.")
dbscan_eps = st.sidebar.slider("Cluster Radius (Degrees)", 0.00005, 0.00020, 0.00010, format="%.5f", help="How close defects must be to be grouped as one.")

# GPS Starting Point
start_lat = st.sidebar.number_input("Starting Latitude", value=19.2183, format="%.4f", help="Latitude where the video starts (e.g., Thane, India).")
start_lon = st.sidebar.number_input("Starting Longitude", value=72.9781, format="%.4f", help="Longitude where the video starts.")

# Vehicle Speed Normalizer
st.sidebar.markdown("---")
vehicle_speed_kmh = st.sidebar.slider(
    "Vehicle Speed (km/h)",
    min_value=5, max_value=120, value=40, step=5,
    help="Approximate speed of the recording vehicle. Used to normalize GPS simulation per frame so deduplication stays accurate across all test videos."
)

# --- MODEL LOADING ---
model_path = 'runs/detect/road_health_new_dataset/weights/best.pt'

@st.cache_resource
def load_model(path):
    if not os.path.exists(path):
        return None
    return YOLO(path)

model = load_model(model_path)

if model is None:
    st.warning(f"Training not finished yet! Model not found at: {model_path}")
    st.info("The app will run using a standard model for testing until training is done.")
    model = YOLO('yolo11n.pt')

# --- HELPER FUNCTIONS ---

def categorize_defect(cls_name):
    severe_defects = ["Pothole", "pothole", "manhole", "Manhole", "Alligator Crack", "Longitudinal Crack", "Repair"]
    if cls_name in severe_defects:
        return "Pothole"
    elif "Crack" in cls_name:
        return "Crack"
    return None

def calculate_health_score(unique_potholes, unique_cracks):
    penalty = (unique_potholes * 15) + (unique_cracks * 2)
    return max(0, 100 - penalty)

def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    return 2 * math.asin(math.sqrt(a)) * 6371000

def run_dbscan(detections, eps_degrees):
    if not detections:
        return [], 0
    df = pd.DataFrame(detections)
    db = DBSCAN(eps=eps_degrees, min_samples=1, metric='euclidean').fit(df[['lat', 'lon']].values)
    df['cluster'] = db.labels_
    unique_count = len(set(db.labels_)) - (1 if -1 in db.labels_ else 0)
    unique_defects = []
    for cluster_id in set(db.labels_):
        if cluster_id == -1:
            continue
        cluster_points = df[df['cluster'] == cluster_id]
        unique_defects.append({
            "lat": cluster_points['lat'].mean(),
            "lon": cluster_points['lon'].mean(),
            "type": cluster_points['type'].mode()[0],
            "count": len(cluster_points)
        })
    return unique_defects, unique_count

def log_defects_to_csv(defects):
    if not defects:
        return
    df = pd.DataFrame(defects)
    df['timestamp'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_path = "detection_logs.csv"
    if os.path.exists(file_path):
        df.to_csv(file_path, mode='a', header=False, index=False)
    else:
        df.to_csv(file_path, mode='w', header=True, index=False)

def get_road_snapped_route(route_points):
    """
    Calls the free OSRM routing API with sampled waypoints and returns a
    road-following path. Falls back to straight-line points on any failure.
    """
    if not route_points or len(route_points) < 2:
        return route_points

    # Sample up to 25 waypoints to stay within OSRM free-tier limits
    step = max(1, len(route_points) // 25)
    sampled = route_points[::step]
    if sampled[-1] != route_points[-1]:
        sampled.append(route_points[-1])

    # OSRM expects lon,lat order
    coords_str = ";".join([f"{p[1]},{p[0]}" for p in sampled])
    url = (
        f"http://router.project-osrm.org/route/v1/driving/{coords_str}"
        f"?overview=full&geometries=geojson"
    )

    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        if data.get('code') == 'Ok':
            road_coords = data['routes'][0]['geometry']['coordinates']
            return [[c[1], c[0]] for c in road_coords]  # flip to lat,lon for Folium
    except Exception:
        pass

    return route_points  # Fallback

def process_video(video_path, confidence, model, st_frame, st_stats, start_lat, start_lon, vehicle_speed_kmh):
    lat, lon = start_lat, start_lon
    raw_detections = []
    # Use session state for route history to persist across reruns
    if 'route_history' not in st.session_state:
        st.session_state.route_history = []
    else:
        st.session_state.route_history.clear()  # Clear previous run
    route_points = []
    unique_potholes = 0
    unique_cracks = 0
    counted_pothole_positions = []
    counted_crack_positions = []
    MIN_DIST_METERS = 25

    cap = cv2.VideoCapture(video_path)

    # --- SPEED-NORMALIZED GPS SIMULATION ---
    # Read actual FPS so a 60fps fast-drive and 24fps slow-drive both produce
    # the correct real-world meters-per-frame distance increment.
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30  # fallback if metadata missing

    # speed (km/h) -> meters/frame -> degrees/frame
    meters_per_frame = (vehicle_speed_kmh * 1000 / 3600) / fps
    degrees_per_frame = meters_per_frame / 111000  # 111000m ~ 1 degree lat
    # ----------------------------------------

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model.predict(frame, conf=confidence, device="cpu", verbose=False)
        annotated_frame = frame.copy()
        saw_pothole_this_frame = False
        saw_crack_this_frame = False

        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            cls_name = model.names[cls_id]
            category = categorize_defect(cls_name)
            if category:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                color = (0, 0, 255) if category == "Pothole" else (0, 165, 255)
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(annotated_frame, f"{category}", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                if category == "Pothole":
                    saw_pothole_this_frame = True
                elif category == "Crack":
                    saw_crack_this_frame = True

        if saw_pothole_this_frame:
            is_new = all(haversine_distance(lat, lon, p_lat, p_lon) > MIN_DIST_METERS for p_lat, p_lon in counted_pothole_positions)
            if is_new:
                unique_potholes += 1
                counted_pothole_positions.append((lat, lon))
                raw_detections.append({"lat": lat, "lon": lon, "type": "Pothole"})

        if saw_crack_this_frame:
            is_new = all(haversine_distance(lat, lon, c_lat, c_lon) > MIN_DIST_METERS for c_lat, c_lon in counted_crack_positions)
            if is_new:
                unique_cracks += 1
                counted_crack_positions.append((lat, lon))
                raw_detections.append({"lat": lat, "lon": lon, "type": "Crack"})

        st_frame.image(annotated_frame, channels="BGR")

        current_score = calculate_health_score(unique_potholes, unique_cracks)
        s_color = "green" if current_score > 80 else "red"
        st_stats.markdown(f"""
        ### 🚦 Road Score: :{s_color}[{current_score}/100]
        - 🔴 **Unique Potholes:** {unique_potholes}
        - 🟠 **Unique Cracks:** {unique_cracks}
        - 📍 **GPS:** {lat:.4f}, {lon:.4f}
        - 🚗 **{vehicle_speed_kmh} km/h** @ {fps:.0f}fps → {meters_per_frame:.2f}m/frame
        """)

        # Speed-normalized GPS step (replaces old hardcoded 0.00010)
        lat += degrees_per_frame
        lon += degrees_per_frame
        route_points.append([lat, lon])
        st.session_state.route_history.append([lat, lon])

    cap.release()
    return raw_detections, route_points

# --- MAIN APP LOGIC ---
tab1, tab2 = st.tabs(["🎥 Video Analysis", "🗺️ GIS Dashboard"])

with tab1:
    st.header("1. Upload & Analyze")
    uploaded_file = st.file_uploader("Upload Dashcam Video", type=['mp4', 'avi', 'mov'])

    if uploaded_file:
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
        tfile.write(uploaded_file.read())
        tfile.close()

        col1, col2 = st.columns([3, 1])
        with col1: st_frame = st.empty()
        with col2: st_stats = st.empty()

        if st.button("Start AI Analysis"):
            with st.spinner("Analyzing Video Stream..."):
                try:
                    raw_data, route = process_video(
                        tfile.name, confidence, model,
                        st_frame, st_stats,
                        start_lat, start_lon,
                        vehicle_speed_kmh
                    )

                    st.info("Processing complete. Running DBSCAN Clustering...")
                    pothole_data = [d for d in raw_data if d['type'] == 'Pothole']
                    crack_data   = [d for d in raw_data if d['type'] == 'Crack']

                    unique_potholes, p_count = run_dbscan(pothole_data, dbscan_eps)
                    unique_cracks,   c_count = run_dbscan(crack_data,   dbscan_eps)

                    all_unique_defects = unique_potholes + unique_cracks
                    log_defects_to_csv(all_unique_defects)

                    final_score = calculate_health_score(p_count, c_count)
                    st.session_state['unique_defects'] = all_unique_defects
                    st.session_state['route']          = route
                    st.session_state['score']          = final_score
                    st.session_state['p_count']        = p_count
                    st.session_state['c_count']        = c_count

                    st.success(f"Analysis Done! Identified {p_count} Unique Potholes and {c_count} Unique Cracks.")

                except Exception as e:
                    st.error(f"An error occurred: {e}")
                finally:
                    if os.path.exists(tfile.name):
                        os.unlink(tfile.name)

with tab2:
    st.header("2. Geospatial Health Report")

    sample_defects = [
        {"lat": 19.2183, "lon": 72.9781, "type": "Pothole"},
        {"lat": 19.2190, "lon": 72.9790, "type": "Crack"},
        {"lat": 19.2200, "lon": 72.9800, "type": "Pothole"},
    ]
    sample_route = [[19.2183, 72.9781], [19.2190, 72.9790], [19.2200, 72.9800]]


    # Use session_state.route_history if available for route
    if 'unique_defects' in st.session_state:
        defects = st.session_state.get('unique_defects', [])
        route   = st.session_state.get('route', [])
        route_history = st.session_state.get('route_history', [])
    else:
        defects = sample_defects
        route   = sample_route
        route_history = sample_route
        st.info("Showing sample data. Run analysis in Tab 1 to see real results.")

    if route_history:
        map_start_lat = route_history[0][0]
        map_start_lon = route_history[0][1]
    else:
        map_start_lat, map_start_lon = 19.2183, 72.9781

    m = folium.Map(location=[map_start_lat, map_start_lon], zoom_start=15, tiles=None)

    folium.TileLayer(
        tiles='http://mt0.google.com/vt/lyrs=m&hl=en&x={x}&y={y}&z={z}',
        attr='Google', name='Google Maps Standard'
    ).add_to(m)
    folium.TileLayer(
        tiles='http://mt0.google.com/vt/lyrs=s&hl=en&x={x}&y={y}&z={z}',
        attr='Google', name='Google Satellite'
    ).add_to(m)
    # LayerControl moved to AFTER all overlays are added (see bottom of map block)

    # Expose route data, fix OSRM input, and make fallback line visible
    route_points = route_history
    st.info(f"Debug: Your route has {len(route_points)} points.")
    if len(route_points) > 1:
        st.write(f"Start: {route_points[0]} | End: {route_points[-1]}")

        # 1. Set our safe, default fallback variables FIRST
        final_route_to_draw = route_points
        line_color = "purple"
        line_weight = 8
        tooltip_text = "Raw Route"

        try:
            # Pass route_points directly — get_road_snapped_route already
            # expects [lat, lon] and handles the lon,lat flip for OSRM internally.
            # Do NOT pre-flip here or coordinates will be double-swapped.
            with st.spinner("Fetching road-aligned route from OSRM..."):
                snapped_route = get_road_snapped_route(route_points)

            if snapped_route and len(snapped_route) > 0:
                final_route_to_draw = snapped_route  # already [lat, lon] from function
                line_color = "dodgerblue"
                line_weight = 6
                tooltip_text = "Snapped Route"
                st.success(f"OSRM Snapping Successful! ({len(snapped_route)} road points)")
            else:
                st.warning("OSRM returned empty data. Drawing raw route.")

        except Exception as e:
            st.warning(f"OSRM Error: {e}")

        # 5. Draw the line ONCE at the very end using whichever data survived
        folium.PolyLine(
            final_route_to_draw,
            color=line_color,
            weight=line_weight,
            opacity=1.0,
            tooltip=tooltip_text
        ).add_to(m)

    # LayerControl MUST be added last — after all PolyLines, HeatMaps, Markers
    # Adding it before overlays causes them to render beneath the tile layer
    folium.LayerControl().add_to(m)

    if defects:
        heat_data = [
            [d['lat'], d['lon'], 1.0 if d['type'] == 'Pothole' else 0.4]
            for d in defects
        ]
        HeatMap(heat_data, radius=25, blur=20, gradient={0.4: 'orange', 0.8: 'red', 1.0: 'darkred'}).add_to(m)

        for d in defects:
            color = 'red' if d['type'] == 'Pothole' else 'orange'
            folium.Marker(
                [d['lat'], d['lon']],
                popup=f"<b>{d['type']}</b><br>Lat: {d['lat']:.5f}<br>Lon: {d['lon']:.5f}",
                icon=folium.Icon(color=color, icon='info-sign')
            ).add_to(m)

    # Ensure map rendering is last
    components.html(m._repr_html_(), height=600)

    st.markdown("---")
    with st.expander("🔐 Admin Dashboard: View System Logs"):
        st.markdown("Raw data logs of all road scans.")
        if os.path.exists("detection_logs.csv"):
            log_df = pd.read_csv("detection_logs.csv")
            st.dataframe(log_df, use_container_width=True)
            with open("detection_logs.csv", "rb") as file:
                st.download_button(
                    label="📥 Download Master CSV Log",
                    data=file,
                    file_name="master_road_health_logs.csv",
                    mime="text/csv"
                )
        else:
            st.info("No scans logged yet. Process a video in Tab 1 to generate logs.")
