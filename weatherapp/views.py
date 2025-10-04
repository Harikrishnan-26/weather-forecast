import requests
from django.shortcuts import render, redirect
from django.conf import settings
from .forms import CityForm

API_KEY = settings.OPENWEATHER_API_KEY
CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

def home(request):
    form = CityForm()
    return render(request, 'weatherapp/home.html', {'form': form})

def result(request):
    if request.method != 'GET':
        return redirect('weatherapp:home')

    form = CityForm(request.GET)
    if not form.is_valid():
        return render(request, 'weatherapp/home.html', {'form': form})

    city = form.cleaned_data['city']

    # Current weather
    params = {'q': city, 'appid': API_KEY, 'units': 'metric'}
    try:
        r = requests.get(CURRENT_WEATHER_URL, params=params, timeout=10)
        r.raise_for_status()
        current = r.json()
    except requests.RequestException as e:
        return render(request, 'weatherapp/home.html', {'form': form, 'error': f"Couldn't fetch weather data: {e}"})

    # Forecast
    try:
        r2 = requests.get(FORECAST_URL, params=params, timeout=10)
        r2.raise_for_status()
        forecast = r2.json()
    except requests.RequestException:
        forecast = None

    data = {
        'city': f"{current.get('name')}, {current['sys'].get('country')}",
        'temp': current['main'].get('temp'),
        'feels_like': current['main'].get('feels_like'),
        'description': current['weather'][0].get('description').title(),
        'icon': current['weather'][0].get('icon'),
        'humidity': current['main'].get('humidity'),
        'wind_speed': current['wind'].get('speed'),
        'raw': current
    }

    # 5-day forecast summary
    forecast_list = []
    if forecast and 'list' in forecast:
        seen_days = set()
        for item in forecast['list']:
            day = item['dt_txt'].split(' ')[0]
            if day in seen_days:
                continue
            seen_days.add(day)
            forecast_list.append({
                'date': day,
                'temp': item['main'].get('temp'),
                'description': item['weather'][0].get('description').title(),
                'icon': item['weather'][0].get('icon'),
            })
            if len(forecast_list) >= 5:
                break

    return render(request, 'weatherapp/result.html', {'form': form, 'data': data, 'forecast': forecast_list})


# Create your views here.
