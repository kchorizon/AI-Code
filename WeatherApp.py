import tkinter as tk
from tkinter import messagebox
import threading
import requests


class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Weather App')
        self.resizable(False, False)
        # dark background
        self.configure(bg='black')

        tk.Label(self, text='City:', font=('Segoe UI', 11), bg='black', fg='white').grid(row=0, column=0, padx=6, pady=6, sticky='e')
        self.city_entry = tk.Entry(self, font=('Segoe UI', 11), width=25, bg='gray15', fg='white', insertbackground='white')
        self.city_entry.grid(row=0, column=1, padx=6, pady=6)
        tk.Label(self, text='State (US):', font=('Segoe UI', 11), bg='black', fg='white').grid(row=1, column=0, padx=6, pady=6, sticky='e')
        self.state_entry = tk.Entry(self, font=('Segoe UI', 11), width=5, bg='gray15', fg='white', insertbackground='white')
        self.state_entry.grid(row=1, column=1, padx=6, pady=6, sticky='w')

        self.unit_var = tk.StringVar(value='fahrenheit')
        tk.Radiobutton(self, text='Fahrenheit', variable=self.unit_var, value='fahrenheit', bg='black', fg='white', selectcolor='gray20').grid(row=2, column=0, padx=6, pady=6)
        tk.Radiobutton(self, text='Celsius', variable=self.unit_var, value='celsius', bg='black', fg='white', selectcolor='gray20').grid(row=2, column=1, padx=6, pady=6, sticky='w')

        self.get_btn = tk.Button(self, text='Get Weather', command=self.on_get_weather, width=20, bg='gray30', fg='white', activebackground='gray40', activeforeground='white')
        self.get_btn.grid(row=3, column=0, columnspan=2, padx=6, pady=8)

        self.result_label = tk.Label(self, text='', font=('Segoe UI', 12), justify='left', bg='black', fg='white')
        self.result_label.grid(row=4, column=0, columnspan=2, padx=6, pady=6)

        # Keyboard
        self.bind('<Return>', lambda e: self.on_get_weather())

    def on_get_weather(self):
        city = self.city_entry.get().strip()
        state = self.state_entry.get().strip()
        if not city:
            messagebox.showwarning('Input needed', 'Please enter a city name.')
            return
        # Disable button while fetching
        self.get_btn.config(state='disabled')
        self.result_label.config(text='Fetching...')
        thread = threading.Thread(target=self.fetch_and_display, args=(city, state, self.unit_var.get()), daemon=True)
        thread.start()

    def fetch_and_display(self, city, state, unit):
        try:
            # Use Open-Meteo Geocoding API (no API key required)
            # build geocoding request; we'll search by city name and optionally filter by state
            geo_url = 'https://geocoding-api.open-meteo.com/v1/search'
            params = {'name': city, 'country': 'US', 'count': 5}
            r = requests.get(geo_url, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            if 'results' not in data or not data['results']:
                self.show_result(f'Location not found: {city}')
                return

            # if state provided, try to match
            loc = data['results'][0]
            if state:
                # map abbreviation to full name for comparison
                abbr = state.strip().upper()
                state_names = {
                    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
                    'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
                    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
                    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
                    'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
                    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
                    'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
                    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico',
                    'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota',
                    'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania',
                    'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota',
                    'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
                    'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
                    'WI': 'Wisconsin', 'WY': 'Wyoming'
                }
                target = state_names.get(abbr, '')
                for candidate in data['results']:
                    adm1 = candidate.get('admin1', '')
                    if adm1.lower().startswith(target.lower()):
                        loc = candidate
                        break
            lat = loc['latitude']
            lon = loc['longitude']
            place = f"{loc.get('name')}, {loc.get('admin1', '')}"

            # Fetch current weather
            temp_unit = 'fahrenheit' if unit == 'fahrenheit' else 'celsius'
            weather_url = 'https://api.open-meteo.com/v1/forecast'
            wparams = {
                'latitude': lat,
                'longitude': lon,
                'current_weather': True,
                'temperature_unit': temp_unit,
                'timezone': 'auto'
            }
            wr = requests.get(weather_url, params=wparams, timeout=10)
            wr.raise_for_status()
            wdata = wr.json()
            if 'current_weather' not in wdata:
                self.show_result('Weather data not available')
                return
            cw = wdata['current_weather']
            temp = cw.get('temperature')
            wind = cw.get('windspeed')
            direction = cw.get('winddirection')
            weather_txt = f'Location: {place}\nTemperature: {temp} °{"F" if temp_unit=="fahrenheit" else "C"}\nWind: {wind} {wdata.get("timezone","") if wind is not None else ""}\nWind Dir: {direction}°'
            self.show_result(weather_txt)
        except Exception as e:
            self.show_result(f'Error: {e}')
        finally:
            self.get_btn.config(state='normal')

    def show_result(self, text):
        # Update UI from main thread
        def updater():
            self.result_label.config(text=text)
        self.after(0, updater)


if __name__ == '__main__':
    app = WeatherApp()
    app.mainloop()
