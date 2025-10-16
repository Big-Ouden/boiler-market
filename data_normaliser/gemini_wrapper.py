import requests

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
API_KEY = "AIzaSyBCdBXEcQ03oGJffYsT85rmCXti0UbIIfM"

headers = {
    "Content-Type": "application/json",
}

class Gemini_wrapper:

    def request(text):
        print(f'sending : {text}')
        data = {
            "contents": [{"parts": [{"text":text}]}]
        }
        response = requests.post(f"{API_URL}?key={API_KEY}", headers=headers, json=data)
        return response.text
