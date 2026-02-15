import streamlit as st
from PIL import Image
import numpy as np
import datetime

# --- 1. CONFIGURATION (Medical Theme) ---
st.set_page_config(
    page_title="Medi-Scan Pro",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. CUSTOM CSS (Professional Look) ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    h1 { color: #2c3e50; }
    .stButton>button {
        background-color: #007bff;
        color: white;
        border-radius: 10px;
        width: 100%;
        font-weight: bold;
        height: 50px;
        font-size: 18px;
    }
    div[data-testid="stMetricValue"] { font-size: 24px; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. SIDEBAR (Instructions) ---
with st.sidebar:
    st.title("🩺 Medi-Scan Pro")
    st.markdown("### 📋 Instructions")
    st.info(
        """
        1. **Ensure Good Lighting**: Natural daylight is best.
        2. **Center the Eye**: Make sure the eye is in the middle of the photo.
        3. **Pull Lower Eyelid**: Expose the pink conjunctiva.
        4. **Upload**: The system analyzes the central tissue color.
        """
    )
    st.divider()
    st.warning("⚠️ **Disclaimer**: This is a screening tool, not a doctor. Consult a professional for diagnosis.")

# --- 4. YOUR LOGIC (The Center-Crop Method) ---
def analyze_anemia(image):
    # Convert image to numpy array
    img_array = np.array(image)
    
    # Calculate the average color of the image
    # We focus on the center of the image where the eye usually is
    height, width, _ = img_array.shape
    center_img = img_array[int(height*0.3):int(height*0.7), int(width*0.3):int(width*0.7)]
    
    avg_red = np.mean(center_img[:, :, 0])
    avg_green = np.mean(center_img[:, :, 1])
    avg_blue = np.mean(center_img[:, :, 2])
    
    # Redness Index Formula
    redness_score = avg_red - (avg_green + avg_blue) / 2
    
    return redness_score, avg_red, avg_green, avg_blue

# --- 5. MAIN DASHBOARD ---
st.title("🩺 Patient Analysis Dashboard")
st.markdown("### Non-Invasive Anemia Detection System")

col1, col2 = st.columns([1, 1])  # Split screen

# --- COLUMN 1: IMAGE UPLOAD ---
with col1:
    st.subheader("📷 Patient Image")
    file = st.file_uploader("Upload Eye Image", type=["jpg", "png", "jpeg"])
    
    if file is not None:
        image = Image.open(file)
        # Show the full image
        st.image(image, caption="Uploaded Sample", use_container_width=True)
    else:
        # Show a placeholder instruction if no image
        st.info("Waiting for patient data upload...")

# --- COLUMN 2: RESULTS ---
with col2:
    st.subheader("📊 Diagnostic Report")
    
    if file is not None:
        # The big blue button
        if st.button("🚀 Run Analysis"):
            
            with st.spinner('🔬 Processing tissue sample...'):
                # Run your math function
                score, r, g, b = analyze_anemia(image)
            
            # Decide the result (Your Thresholds)
            if score > 25:
                diagnosis = "HEALTHY"
                color = "green"
                advice = "Hemoglobin levels appear normal."
                bar_val = 90
            elif score > 10:
                diagnosis = "BORDERLINE"
                color = "orange"
                advice = "Tissue is slightly pale. Monitor diet."
                bar_val = 50
            else:
                diagnosis = "POSSIBLE ANEMIA"
                color = "red"
                advice = "Significant pallor detected. Consult a doctor."
                bar_val = 20

            # --- DISPLAY METRICS ---
            st.divider()
            
            # Row of numbers
            m1, m2, m3 = st.columns(3)
            m1.metric("Red Intensity", f"{r:.1f}")
            m2.metric("Green/Blue", f"{(g+b)/2:.1f}")
            m3.metric("Hemo-Index", f"{score:.1f}")
            
            st.divider()

            # Visual Health Meter
            st.markdown(f"**Tissue Health Meter:**")
            st.progress(bar_val)
            
            # Final Colored Result Box
            if color == "green":
                st.success(f"**Result: {diagnosis}**\n\n{advice}")
            elif color == "orange":
                st.warning(f"**Result: {diagnosis}**\n\n{advice}")
            else:
                st.error(f"**Result: {diagnosis}**\n\n{advice}")
            
            # --- DOWNLOAD BUTTON ---
            # Creates a text file for the user to save
            report_text = f"""
            MEDI-SCAN DIAGNOSTIC REPORT
            ---------------------------
            Date: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
            Scan Type: Conjunctival Pallor (Center Analysis)
            
            Red Intensity: {r:.1f}
            Base Intensity: {(g+b)/2:.1f}
            Hemoglobin Index: {score:.1f}
            
            Diagnosis: {diagnosis}
            Advice: {advice}
            
            This is an AI-generated screening result.
            """
            
            st.download_button(
                label="📄 Download Medical Report",
                data=report_text,
                file_name="MediScan_Report.txt",
                mime="text/plain"
            )