import flet as ft
import requests, time, asyncio
import flet_charts as fch
import json
from pathlib import Path

ICON_PATH = Path(__file__).parent / "icon.ico"

# SAVING/LOADING THE CITY NAME
SETTINGS_FILE = "settings.json"

def save_city(city):
    with open(SETTINGS_FILE, "w") as file:
        json.dump({"city": city}, file)

def load_city():
    try:
        with open(SETTINGS_FILE, "r") as file:
            return json.load(file).get("city", "")
    except (FileNotFoundError, json.JSONDecodeError):
        return ""

geo_url = "https://geocoding-api.open-meteo.com/v1/search"
location = ""
city_name = ""

def get_weather_status(code):
    weather_conditions = {
        0: "Clear sky ☀️",
        1: "Mainly clear 🌤️",
        2: "Partly cloudy ⛅",
        3: "Overcast ☁️",
        45: "Fog 🌫️",
        48: "Depositing rime fog 🌫️",
        51: "Light drizzle 🌦️",
        53: "Moderate drizzle 🌦️",
        55: "Dense drizzle 🌧️",
        61: "Slight rain 🌧️",
        63: "Moderate rain 🌧️",
        65: "Heavy rain 🌧️",
        71: "Slight snowfall ❄️",
        73: "Moderate snowfall ❄️",
        75: "Heavy snowfall ❄️",
        80: "Rain showers 🌦️",
        81: "Moderate rain showers 🌧️",
        82: "Violent rain showers ⛈️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with hail ⛈️",
        99: "Thunderstorm with heavy hail ⛈️"
    }

    return weather_conditions.get(code, "Unknown condition")

def get_weather_icon(code):
    weather_conditions = {
        0: "☀️",
        1: "🌤️",
        2: "⛅",
        3: "☁️",
        45: "🌫️",
        48: "🌫️",
        51: "🌦️",
        53: "🌦️",
        55: "🌧️",
        61: "🌧️",
        63: "🌧️",
        65: "🌧️",
        71: "❄️",
        73: "❄️",
        75: "❄️",
        80: "🌦️",
        81: "🌧️",
        82: "⛈️",
        95: "⛈️",
        96: "⛈️",
        99: "⛈️",
        56: "🌧️",
        57: "🌧️",
        66: "🌧️",
        67: "🌧️",
        77: "❄️",
        85: "🌨️",
        86: "🌨️",
    }

    return weather_conditions.get(code, "Unknown condition")

def get_wind_direction(degrees):
    directions = [
        "N", "NE", "E", "SE",
        "S", "SW", "W", "NW"
    ]

    index = round(degrees / 45) % 8
    return directions[index]

def get_weather(city,forecast=False,day=False):
    global city_name
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    weather_url = "https://api.open-meteo.com/v1/forecast"

    try:
        # Find city coordinates
        geo_response = requests.get(
            geo_url,
            params={"name": city, "count": 1},
            timeout=10
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        # Check whether city exists
        results = geo_data.get("results")

        if not results:
            print(f"City '{city}' was not found.")
            return None

        location = results[0]

        latitude = location["latitude"]
        longitude = location["longitude"]
        city_name = location['name']

        # Request weather data
        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "wind_speed_10m,"
                    "wind_direction_10m,"
                    "weather_code"
                ),


                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_sum,"
                    "wind_speed_10m_max"
                ),

                "forecast_days": 7,

                "hourly": (
                    "temperature_2m,"
                    "precipitation_probability,"
                    "weather_code"
                ),
                "forecast_hours": 24,
            },
            timeout=10
        )

        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current = weather_data.get("current")

        if not current:
            print("Weather information is unavailable.")
            return None

        # Display results
        print(f"\nWeather in {location['name']}")
        print("----------------------")
        print(f"Temperature: {current['temperature_2m']} °C")
        print(f"Humidity: {current['relative_humidity_2m']}%")
        print(f"Wind speed: {current['wind_speed_10m']} km/h")

        daily = weather_data["daily"]
        hourly = weather_data['hourly']

        if not forecast:
            return current
        elif forecast and day!=True:
            return daily
        elif forecast and day==True:
            return hourly

    except requests.exceptions.Timeout:
        print("Request timed out. Please try again.")

    except requests.exceptions.ConnectionError:
        print("No internet connection. Check your network.")

    except requests.exceptions.HTTPError as error:
        print(f"Server returned an error: {error}")

    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")

    except (ValueError, KeyError, TypeError):
        print("Received invalid or incomplete weather data.")

    return None

def forecast_card(day,status,max_temp,min_temp):
    return ft.Container(ft.Column([
        ft.Text(day,font_family="sans_serif",size=18,weight=ft.FontWeight.W_500),
        ft.Text(status, font_family="sans_serif", size=30, weight=ft.FontWeight.W_500),
        ft.Text(max_temp, font_family="sans_serif", size=18, weight=ft.FontWeight.W_500),
        ft.Text(min_temp, font_family="sans_serif", size=14, weight=ft.FontWeight.W_500,color=ft.Colors.GREY_400)
    ], spacing=6,horizontal_alignment=ft.CrossAxisAlignment.CENTER),
    padding=15,
    bgcolor="#172438",
    border_radius=15,
    expand=True)


forecast = ft.Row([
        forecast_card("","","",""),
        forecast_card("","","",""),
        forecast_card("","","",""),
        forecast_card("","","",""),
        forecast_card("","","",""),
        forecast_card("","","",""),
        forecast_card("","","",""),
],alignment=ft.CrossAxisAlignment.CENTER,spacing=20)

def create_temperature_chart(times, temperatures):

    points = [
        fch.LineChartDataPoint(
            x=i,
            y=temperature,
            tooltip=f"{times[i].split('T')[-1] if isinstance(times[i], str) else times[i]}: {temperature} °C"
        )
        for i, temperature in enumerate(temperatures)
    ]

    chart_data = fch.LineChartData(
        points=points,
        stroke_width=3,
        curved=True,
        color="#38BDF8",
        below_line_bgcolor="#263F60",
        point=True,
    )

    return fch.LineChart(
        data_series=[chart_data],

        min_x=0,
        max_x=len(times) - 1,
        min_y=min(temperatures) - 2,
        max_y=max(temperatures) + 2,

        left_axis=fch.ChartAxis(
            labels=[
                fch.ChartAxisLabel(value=i, label=ft.Text(str(i)))
                for i in [10, 8, 6, 4, 2, 0, -2]
            ],
            title=ft.Text("°C"),
        ),

        bottom_axis=fch.ChartAxis(
            labels=[
                fch.ChartAxisLabel(
                    value=i,
                    label=ft.Text(time.split("T")[1], size=10),
                )
                for i, time in enumerate(times)
            ],
        ),

        horizontal_grid_lines=fch.ChartGridLines(
            interval=5,
            color="#293B52",
            width=1,
        ),

        border=ft.Border.all(1, "#293B52"),
        expand=True,
        height=250,
    )

forecast_day = ft.Row([create_temperature_chart(["2026-12-10T22:00", "2026-12-10T23:00"],[12, 10])],alignment=ft.CrossAxisAlignment.CENTER)

def main(page: ft.Page):
    global location, forecast
    location = load_city()

    page.window.width=1200
    page.window.height=700
    page.window.resizable=True
    page.window.maximizable=False
    page.theme = ft.Theme(
        color_scheme=ft.ColorScheme(
            on_surface="#CDD6F4",  # Controls the hover highlight tint
            on_surface_variant="#7F849C",  # Default idle icon color
            on_secondary_container="#11111B",  # Selected icon color inside the pill
        )
    )
    page.title = "PyWeather"
    page.window.icon = str(ICON_PATH.resolve())
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.bgcolor = "#0B1220"
    content = ft.Container(expand=True)

    # WEATHER TEXTS
    temp = ft.Text("", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=30)
    weather_status = ft.Text("", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=30)
    humidity = ft.Text("", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=30)
    wind_speed = ft.Text("", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=30)
    city=ft.Text("Weather in ", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=30,text_align=ft.TextAlign.CENTER)

    def home_page():
        home = ft.Container(
            ft.Column([
                ft.Container(content=ft.Text("Pyweather", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=50),
                             padding=15, bgcolor="#121f38", border_radius=20),
                city,
                ft.Row([ft.Container(content=ft.Column([ft.Text("Temperature",font_family="sans-serif", weight=ft.FontWeight.W_500, size=25),temp],
                                               horizontal_alignment=ft.CrossAxisAlignment.CENTER),padding=15,bgcolor="#121f38",border_radius=20),
                ft.Container(content=ft.Column([ft.Text("Weather", font_family="sans-serif", weight=ft.FontWeight.W_500, size=25), weather_status],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=15, bgcolor="#121f38",
                             border_radius=20),
                        ], alignment=ft.CrossAxisAlignment.CENTER,spacing=40),
                ft.Row([ft.Container(content=ft.Column(
                    [ft.Text("Wind Speed", font_family="sans-serif", weight=ft.FontWeight.W_500, size=25), wind_speed],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=15, bgcolor="#121f38",
                                     border_radius=20),
                        ft.Container(content=ft.Column(
                            [ft.Text("Relative Humidity", font_family="sans-serif", weight=ft.FontWeight.W_500, size=25),
                             humidity],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=15, bgcolor="#121f38",
                                     border_radius=20),
                        ], alignment=ft.CrossAxisAlignment.CENTER, spacing=40),
                ft.Container(content=ft.Column([
                    ft.Text("24-hour forecast", font_family="sans-serif", weight=ft.FontWeight.W_500, size=25),
                    ft.Container(content=forecast_day,padding=ft.Padding(left=10, top=0, right=25, bottom=0))], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ),
                ft.Container(content=ft.Column([
                    ft.Text("7-day forecast", font_family="sans-serif", weight=ft.FontWeight.W_500, size=25),
                    forecast],horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,scroll=ft.ScrollMode.AUTO,
            ),
            expand=True,
        )

        return home

    def location_page():
        def on_enter(e):
            global location
            location = location_box.value
            page.run_task(refresh_weather)
            location = location_box.value.strip()

            if location:
                save_city(location)
        location_box = ft.TextField(label="Location",on_submit=on_enter)
        button =ft.IconButton(ft.Icons.SEARCH,on_click=on_enter, bgcolor="#2878D0", icon_color=ft.Colors.WHITE, highlight_color="#1b6ac2", hover_color="#368beb")
        return ft.Row([location_box,button], alignment=ft.CrossAxisAlignment.CENTER)

    def change_page(e):
        selected = e.control.selected_index

        if selected == 0:
            content.content = home_page()
        elif selected == 1:
            content.content = location_page()

    async def refresh_weather():
        nonlocal city
        if location == "":
            city.value="Weather in [Please enter the city]"
        else:
            weather = await asyncio.to_thread(get_weather, location)
            if weather is None:
                city.value = "ERR: City not found or weather unavailable"
                weather_status.value=""
                wind_speed.value = ""
                humidity.value = ""
            else:
                city.value="Weather in "+city_name
                temp.value = str(weather['temperature_2m']) + " °C"
                weather_status.value = get_weather_status(weather['weather_code'])
                wind_speed.value = str(weather['wind_speed_10m'])+" km/h "+get_wind_direction(weather['wind_direction_10m'])
                humidity.value = str(weather['relative_humidity_2m'])+" %"
                daily = await asyncio.to_thread(get_weather, location, True)
                hourly = await asyncio.to_thread(get_weather, location, True, True)

                forecast.controls.clear()
                forecast_day.controls.clear()

                if daily:
                    for i in range(7):
                        forecast.controls.append(
                            forecast_card(
                                daily['time'][i],
                                get_weather_icon(daily['weather_code'][i]),
                                str(daily['temperature_2m_max'][i])+" °C",
                                str(daily['temperature_2m_min'][i])+" °C"
                            )
                        )

                if hourly:
                    forecast_day.controls.append(
                        create_temperature_chart(hourly['time'],hourly['temperature_2m'])
                    )
        page.update()

    nav_rail = ft.NavigationRail(
        bgcolor="#172438",
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        extended=True,
        min_width=90,
        min_extended_width=180,
        indicator_color="#263F60",  # Clicked/selected pill hex color
        selected_label_text_style=ft.TextStyle(
            color="#89B4FA",  # Clicked label hex color
            weight=ft.FontWeight.BOLD,
            size=13,
        ),
        unselected_label_text_style=ft.TextStyle(
            color="#94A3B8",  # Idle label hex color
            size=13,
        ),
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icon(
                    ft.Icons.HOME_OUTLINED,
                    color="#94A3B8",
                ),
                selected_icon=ft.Icon(
                    ft.Icons.HOME_FILLED,
                    color="#89B4FA",
                ),
                label="Home",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icon(
                    ft.Icons.LOCATION_ON_OUTLINED,
                    color="#94A3B8",
                ),
                selected_icon=ft.Icon(
                    ft.Icons.LOCATION_ON,
                    color="#89B4FA",
                ),
                label="Location",
            ),
        ],
        on_change=change_page
    )

    async def loop():
        while True:
            await refresh_weather()
            await asyncio.sleep(900)


    content.content = home_page()

    page.add(ft.Row(
        [
            nav_rail,
            ft.VerticalDivider(width=1,color="#263449"),
            content
        ],expand=True,
        spacing=0
    ))
    page.run_task(loop)
    page.update()

ft.run(main)