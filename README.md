# PyWeather
A python weather app with a GUI made with Flet

# Overview
<img width="1149" height="689" alt="image" src="https://github.com/user-attachments/assets/110cc889-e45a-4269-92b0-4dbce3c57f9e" />
<img width="1151" height="684" alt="image" src="https://github.com/user-attachments/assets/d1361640-e981-4b26-80ae-25e5446466a9" />

---

**There are 2 tabs on the left: "Home" and "Location". When you open "location", you will see this:**<img width="1149" height="678" alt="image" src="https://github.com/user-attachments/assets/494c0b1e-bb21-44ae-8e0b-b9ead0bc7d13" />
It's a textbox with a "location" hint in it. You put in the name of the city you're in(not the country, otherwise it may show wrong data), and press enter or click the search button. Then when you go to the home page, it automatically updates by then.

The UI shows:
1. **Temperature**
2. **Weather status(E.g. Cloudy)**
3. **Wind speed and direction**
4. **Relative humidity**
5. **24-hour forecast as a chart**
6. **7-day forecast as cards(each day has its own card)**

# How it works
This app uses the requests library to send a request to the "OpenMeteo" API. But first of all, it grabs the coordinates of the city you're looking for, and then it sends the data to OpenMeteo. The data that is got from the API is then distributed across the interface. **It also creates "settings.json" with the city you enter listed in it so you wouldn't have to enter it every time.** The file is created in the folder you start the app from.

# Running it
You need Python 3.10 or newer.

**From the source code:**
```sh
pip install "flet[desktop]" flet-charts requests
python main.py
```

**As an .exe:** download `PyWeather.exe` from the releases, or build it yourself (below). The first time it starts, it downloads the Flet window runtime, so it needs internet then (it needs internet for the weather anyway).

# Building the .exe
On Windows, run `build.bat` (from Command Prompt, or just double-click it):

| Command | What it does |
|---|---|
| `build.bat` | Builds `dist\PyWeather.exe` with PyInstaller |
| `build.bat clean` | Deletes the `build\` and `dist\` folders |

The first time, it creates a `.venv` folder and installs the requirements and PyInstaller into it, so you don't have to install anything yourself except Python. The result is one `PyWeather.exe` file with no console window, which you can copy anywhere.

**That's all!**
