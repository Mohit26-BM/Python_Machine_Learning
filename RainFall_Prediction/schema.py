"""The model's input fields, shared by training and the web app."""

# name: (label, unit, minimum, maximum) accepted by the app
FIELDS = {
    "pressure": ("Pressure", "hPa", 950, 1070),
    "dewpoint": ("Dew point", "°C", -20, 35),
    "humidity": ("Humidity", "%", 0, 100),
    "cloud": ("Cloud cover", "%", 0, 100),
    "sunshine": ("Sunshine", "hrs", 0, 24),
    "winddirection": ("Wind direction", "°", 0, 360),
    "windspeed": ("Wind speed", "km/h", 0, 150),
}

FEATURES = list(FIELDS)
