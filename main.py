import flet as ft
import flet_charts as fch
import requests, time, asyncio

geo_url = "https://geocoding-api.open-meteo.com/v1/search"
location = ""

def get_weather(city):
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

        # Request weather data
        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "timezone": "auto",
                "timeformat": "iso8601",
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "wind_speed_10m"
                )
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

        return current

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

def main(page: ft.Page):
    global location
    page.window.width=1100
    page.window.height=700
    page.window.resizable=False
    page.window.maximizable=False
    page.theme = ft.Theme(
        color_scheme=ft.ColorScheme(
            on_surface="#CDD6F4",  # Controls the hover highlight tint
            on_surface_variant="#7F849C",  # Default idle icon color
            on_secondary_container="#11111B",  # Selected icon color inside the pill
        )
    )
    page.title = "PyWeather"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.bgcolor = "#0B1220"
    content = ft.Container(expand=True)
    temp = ft.Text("", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=20)

    def home_page():
        home = ft.Container(
            ft.Column([
                ft.Container(content=ft.Text("Pyweather", font_family="sans-serif", weight=ft.FontWeight.BOLD, size=50),
                             padding=15, bgcolor="#121f38", border_radius=20),
                ft.Container(content=temp),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            expand=True,
        )

        if location=="":
            temp.value = "ERROR: City not found!"
        else:
            temp.value=get_weather(location)

        return home

    def location_page():
        def on_enter(e):
            global location
            location = location_box.value
            print(location)
        location_box = ft.TextField(label="Location",on_submit=on_enter)
        button =ft.IconButton(ft.Icons.SEARCH,on_click=on_enter, bgcolor="#2878D0", icon_color=ft.Colors.WHITE, highlight_color="#1b6ac2", hover_color="#368beb")
        return ft.Row([location_box,button], alignment=ft.CrossAxisAlignment.CENTER)

    def change_page(e):
        selected = e.control.selected_index

        if selected == 0:
            content.content = home_page()
        elif selected == 1:
            content.content = location_page()

    nav_rail = ft.NavigationRail(
        bgcolor="#172438",
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        extended=True,
        min_width=90,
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
        temp.value=get_weather(location)

        await asyncio.sleep(1)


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