import streamlit as st
import pandas as pd
import anthropic
import re
import time
import os
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

st.set_page_config(page_title="Claude Geocoding App", layout="wide")
st.title("Claude AI Geocoder")

st.markdown("""
Upload a CSV or Excel file containing address data. The app will use Claude to extract approximate latitude and longitude.
""")

uploaded_file = st.file_uploader("Upload your file", type=["csv", "xlsx"])

## Geocoding function
def get_lat_lon_from_claude(address):
    prompt = f"""
What are the latitude and longitude of the following address: "{address}"?

Please provide **only** this format:
Latitude: <value>, Longitude: <value>
"""

    try:
        response = client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=100,
            temperature=0,
            system="You are a helpful geolocation assistant. Always provide just the coordinates.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        text = response.content[0].text.strip()

        ## Regex to extract coordinates
        match = re.search(r"Latitude[:\s]*([\-0-9.]+)[,\s]+Longitude[:\s]*([\-0-9.]+)", text)
        if match:
            lat = float(match.group(1))
            lon = float(match.group(2))
            return lat, lon
        else:
            return None, None
    except Exception as e:
        st.warning(f"Error: {e}")
        return None, None

if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("Uploaded Data")
    st.dataframe(df)

    required_cols = {'LocationName', 'Address', 'LocationType', 'ExtractedDate'}
    if not required_cols.issubset(set(df.columns)):
        st.error(f"Missing required columns: {required_cols - set(df.columns)}")
    else:
        if st.button("Extract Coordinates using Claude"):
            with st.spinner("Querying Claude... please wait"):
                latitudes = []
                longitudes = []

                for idx, row in df.iterrows():
                    address = row['Address']
                    lat, lon = get_lat_lon_from_claude(address)
                    latitudes.append(lat)
                    longitudes.append(lon)
                    time.sleep(1) 

                df['latitude'] = latitudes
                df['longitude'] = longitudes

            st.success("Coordinates extracted!")
            st.subheader("Updated DataFrame with Coordinates")
            st.dataframe(df)

            st.download_button(
                label="Download Updated CSV",
                data=df.to_csv(index=False),
                file_name="claude_geocoded_output.csv",
                mime="text/csv"
            )




