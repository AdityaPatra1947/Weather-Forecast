from django.shortcuts import render
import json
import urllib.request
import urllib.error
import datetime

def index(request):
    city = ''
    data = {}
    error_message = None

    if request.method == 'POST':
        city = request.POST.get('city', '').strip()
        lat = request.POST.get('lat', '').strip()
        lon = request.POST.get('lon', '').strip()

        if not city and not (lat and lon):
            error_message = "Please enter a city name or use your location."
        else:
            try:
                if lat and lon:
                    api_url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid=cb771e45ac79a4e8e2205c0ce66ff633"
                else:
                    city_encoded = urllib.parse.quote(city)
                    api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city_encoded}&appid=cb771e45ac79a4e8e2205c0ce66ff633"

                res = urllib.request.urlopen(api_url).read()
                json_data = json.loads(res)

                if not city:
                    city = json_data.get("name", "")


                if json_data.get("cod") != 200:
                    error_message = "Location not found."
                else:
                    temp_celsius = round(float(json_data['main']['temp']) - 273.15, 1)
                    data = {
                        "country_code": str(json_data['sys'].get('country', '')),
                        "coordinate": f"{json_data['coord'].get('lon', '')} {json_data['coord'].get('lat', '')}",
                        "temp": str(temp_celsius),
                        "pressure": str(json_data['main'].get('pressure', '')),
                        "humidity": str(json_data['main'].get('humidity', '')),
                        "weather_main": json_data['weather'][0].get('main', '') if json_data.get('weather') else '',
                        "weather_desc": json_data['weather'][0].get('description', '') if json_data.get('weather') else '',
                        "wind_speed": str(json_data['wind'].get('speed', '')),
                        "wind_deg": str(json_data['wind'].get('deg', '')),
                        "cloudiness": str(json_data['clouds'].get('all', '')),
                        "rain_1h": str(json_data.get('rain', {}).get('1h', 0)),
                        "rain_3h": str(json_data.get('rain', {}).get('3h', 0)),
                        "snow_1h": str(json_data.get('snow', {}).get('1h', 0)),
                        "snow_3h": str(json_data.get('snow', {}).get('3h', 0)),
                        "sunrise": datetime.datetime.fromtimestamp(json_data['sys'].get('sunrise', 0)).strftime('%H:%M:%S') if json_data['sys'].get('sunrise') else '',
                        "sunset": datetime.datetime.fromtimestamp(json_data['sys'].get('sunset', 0)).strftime('%H:%M:%S') if json_data['sys'].get('sunset') else '',
                        "timezone": str(json_data.get('timezone', '')),
                        "data_time": datetime.datetime.fromtimestamp(json_data.get('dt', 0)).strftime('%Y-%m-%d %H:%M:%S') if json_data.get('dt') else ''
                    }

            except urllib.error.HTTPError:
                error_message = "Unable to fetch weather data from the server."
            except urllib.error.URLError:
                error_message = "Network error. Please check your internet connection."

    return render(request, 'index.html', {
        'city': city.title(),
        'data': data,
        'error_message': error_message
    })
