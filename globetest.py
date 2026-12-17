import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Replace this string block with: df = pd.read_csv("your_file.csv")
csv_data = """Capital,Country,Latitude,Longitude
London,United Kingdom,51.5074,-0.1278
Washington D.C.,United States,38.9072,-77.0369
Ottawa,Canada,45.4215,-75.6972
Mexico City,Mexico,19.4326,-99.1332
Brasilia,Brazil,-15.8267,-47.9218
Buenos Aires,Argentina,-34.6037,-58.3816
Paris,France,48.8566,2.3522
Berlin,Germany,52.5200,13.4050
Rome,Italy,41.9028,12.4964
Madrid,Spain,40.4168,-3.7038
Moscow,Russia,55.7558,37.6173
Cairo,Egypt,30.0444,31.2357
Nairobi,Kenya,-1.2921,36.8219
Pretoria,South Africa,-25.7479,28.2293
Riyadh,Saudi Arabia,24.7136,46.6753
New Delhi,India,28.6139,77.2090
Beijing,China,39.9042,116.4074
Tokyo,Japan,35.6762,139.6503
Seoul,South Korea,37.5665,126.9780
Canberra,Australia,-35.2809,149.1300"""

df = pd.read_csv(io.StringIO(csv_data))

#df = pd.read_csv("globe.csv")
# Create the geographic scatter plot
fig = px.scatter_geo(
    df,
    lat="Latitude",
    lon="Longitude",
    hover_name="Capital",
    hover_data={"Country": True, "Latitude": False, "Longitude": False},
    projection="orthographic",  # This turns the flat map into a 3D globe
)

#customize the globe's appearance
fig.update_geos(
    showcoastlines=True,
    coastlinecolor="RebeccaPurple",
    showland=True,
    landcolor="LightGreen",
    showocean=True,
    oceancolor="LightBlue",
    showcountries=True,
    countrycolor="Gray",
)

#adjust marker size and color
fig.update_traces(marker=dict(size=8, color="Red"))


fig.update_traces(marker=dict(size=8, color="Red"))

#ADD LINES BETWEEN POINTS
fig.add_trace(
    go.Scattergeo(
        lat=df["Latitude"],
        lon=df["Longitude"],
        mode="lines",
        line=dict(width=2, color="blue"),
        hoverinfo="none"
    )
)

fig.show()
