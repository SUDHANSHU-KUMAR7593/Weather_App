import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import io

API_KEY = "81f15b204686308ff31b904bee8475ed"
is_celsius = True

def get_weather_icon(icon_code):
    icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
    try:
        response = requests.get(icon_url, stream=True)
        response.raise_for_status()
        image_data = response.content
        image = Image.open(io.BytesIO(image_data)).convert("RGBA")
        glow = image.filter(ImageFilter.GaussianBlur(8))
        combined = Image.alpha_composite(glow, image)
        photo = ImageTk.PhotoImage(combined)
        return photo
    except Exception:
        return default_icon

def emoji_for_condition(condition):
    cond = condition.lower()
    if "cloud" in cond:
        return "☁️"
    elif "rain" in cond:
        return "🌧️"
    elif "clear" in cond:
        return "☀️"
    elif "snow" in cond:
        return "❄️"
    elif "storm" in cond or "thunder" in cond:
        return "⛈️"
    elif "mist" in cond or "fog" in cond:
        return "🌫️"
    else:
        return "🌡️"

def update_weather_display(data):
    global is_celsius
    city = data['name']
    country = data['sys']['country']
    temp_c = data['main']['temp']
    temp_f = (temp_c * 9/5) + 32
    conditions = data['weather'][0]['description'].title()
    humidity = data['main']['humidity']
    wind_speed = data['wind']['speed']
    icon_code = data['weather'][0]['icon']

    location_label.config(text=f"{city}, {country}")
    conditions_label.config(text=f"{emoji_for_condition(conditions)} {conditions}")
    humidity_label.config(text=f"💧 Humidity: {humidity}%")
    wind_label.config(text=f"💨 Wind: {wind_speed:.1f} m/s")

    if is_celsius:
        temp_label.config(text=f"{temp_c:.1f}°C")
    else:
        temp_label.config(text=f"{temp_f:.1f}°F")

    weather_icon = get_weather_icon(icon_code)
    icon_label.config(image=weather_icon)
    icon_label.image = weather_icon

def get_weather(city):
    if not city:
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return
    city = city.strip().title()
    print(f"Searching for city: '{city}'") # Optional: for debugging
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        weather_data = response.json()
        update_weather_display(weather_data)
    except requests.exceptions.HTTPError:
        messagebox.showerror("Error", f"City not found: {city}")
    except requests.exceptions.RequestException:
        messagebox.showerror("Error", "Could not connect to the weather service.\nPlease check your internet connection.")

def toggle_units():
    global is_celsius
    is_celsius = not is_celsius
    current_city = city_entry.get()
    if current_city:
        get_weather(current_city)

def on_enter(e):
    e.widget.config(bg="#b2bec3")

def on_leave(e):
    e.widget.config(bg="#d1d8e0")

# --- GUI SETUP ---

root = tk.Tk()
root.title("Weather App")
root.geometry("450x600")
root.resizable(False, False)

# Gradient background using Canvas
canvas = tk.Canvas(root, width=450, height=600, highlightthickness=0)
canvas.pack(fill="both", expand=True)
for i in range(0, 600, 2):
    color = "#a1c4fd" if i < 300 else "#c2e9fb"
    canvas.create_rectangle(0, i, 450, i+2, outline="", fill=color)

# Glassmorphism effect for main frame
def create_glass_frame(width, height, radius=30):
    img = Image.new("RGBA", (width, height), (255,255,255,0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((0,0,width,height), radius, fill=(255,255,255,180))
    img = img.filter(ImageFilter.GaussianBlur(2))
    return ImageTk.PhotoImage(img)

glass_img = create_glass_frame(420, 540)
glass_label = tk.Label(canvas, image=glass_img, bd=0)
glass_label.place(relx=0.5, rely=0.5, anchor="center")

main_frame = tk.Frame(canvas, bg="#f0f0f0", bd=0)
main_frame.place(relx=0.5, rely=0.5, anchor="center", width=420, height=540)

large_font = ("Segoe UI", 14)
medium_font = ("Segoe UI", 12)
small_font = ("Segoe UI", 10)
temp_font = ("Segoe UI", 48, "bold")

input_frame = tk.Frame(main_frame, bg="#f0f0f0")
input_frame.pack(pady=20)

city_entry = tk.Entry(input_frame, font=large_font, width=20, relief="flat", bd=0, bg="#eaf6fb", highlightthickness=2, highlightbackground="#a1c4fd")
city_entry.pack(side=tk.LEFT, padx=5, ipady=6)

search_button = tk.Button(input_frame, text="🔍 Get Weather", font=medium_font, command=lambda: get_weather(city_entry.get()), relief="flat", bg="#d1d8e0", activebackground="#b2bec3", bd=0, cursor="hand2")
search_button.pack(side=tk.LEFT, padx=5, ipady=4)
search_button.bind("<Enter>", on_enter)
search_button.bind("<Leave>", on_leave)

unit_toggle_button = tk.Button(input_frame, text="°C / °F", font=medium_font, command=toggle_units, relief="flat", bg="#d1d8e0", activebackground="#b2bec3", bd=0, cursor="hand2")
unit_toggle_button.pack(side=tk.LEFT, padx=5, ipady=4)
unit_toggle_button.bind("<Enter>", on_enter)
unit_toggle_button.bind("<Leave>", on_leave)

weather_frame = tk.Frame(main_frame, bg="#f0f0f0")
weather_frame.pack(pady=20, padx=20)

location_label = tk.Label(weather_frame, text="", font=("Segoe UI", 20, "bold"), bg="#f0f0f0")
location_label.pack(pady=5)

temp_icon_frame = tk.Frame(weather_frame, bg="#f0f0f0")
temp_icon_frame.pack(pady=10)

# Default icon (simple sun image with glow)
default_icon_img = Image.new("RGBA", (100, 100), (255, 223, 0, 255))
draw = ImageDraw.Draw(default_icon_img)
draw.ellipse((10,10,90,90), fill=(255,223,0,255))
default_icon_img = default_icon_img.filter(ImageFilter.GaussianBlur(8))
default_icon = ImageTk.PhotoImage(default_icon_img)
icon_label = tk.Label(temp_icon_frame, bg="#f0f0f0", image=default_icon)
icon_label.pack(side=tk.LEFT, padx=10)

temp_label = tk.Label(temp_icon_frame, text="", font=temp_font, bg="#f0f0f0")
temp_label.pack(side=tk.LEFT)

conditions_label = tk.Label(weather_frame, text="", font=large_font, bg="#f0f0f0")
conditions_label.pack(pady=5)

details_frame = tk.Frame(weather_frame, bg="#f0f0f0", pady=15)
details_frame.pack(pady=10)

humidity_label = tk.Label(details_frame, text="", font=medium_font, bg="#f0f0f0")
humidity_label.pack(side=tk.LEFT, padx=20)

wind_label = tk.Label(details_frame, text="", font=medium_font, bg="#f0f0f0")
wind_label.pack(side=tk.LEFT, padx=20)

footer = tk.Label(main_frame, text="Powered by OpenWeatherMap | Designed by You", font=small_font, bg="#f0f0f0", fg="#636e72")
footer.pack(side=tk.BOTTOM, pady=10)

root.mainloop()