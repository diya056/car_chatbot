from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import os
from cars_data import CARS

HOST = "localhost"
PORT = 8000

def get_car_details(query: str) -> str:
    query = query.lower().strip()
    for key, car in CARS.items():
        if query in key.lower():
            return (f"<b>{car['brand']} {car['model']}</b><br>"
                    f"Horsepower: {car['horsepower']} hp<br>"
                    f"0-60 mph: {car['0_60_mph']} s<br>"
                    f"Top speed: {car['top_speed_mph']} mph<br>"
                    f"Estimated price: {car['price_estimate_usd']}<br>"
                    f"{car['description']}")
    return "Sorry, I don’t have information about that car."

class ChatHandler(BaseHTTPRequestHandler):
    def render_page(self, user_msg="", bot_response=""):
        template_path = os.path.join("templates", "index.html")
        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()

        # Simple replacement (no Flask/Jinja)
        if user_msg and bot_response:
            chat_html = f"""
            <div class='chat'>
                <p><b>You:</b> {user_msg}</p>
                <p><b>Bot:</b> {bot_response}</p>
            </div>
            """
            html = html.replace(
                "{% if user_msg %}","").replace("{% endif %}","").replace(
                "{{user_msg}}", user_msg).replace(
                "{{bot_response}}", bot_response)
        else:
            # Remove template tags if no response yet
            html = html.split("{% if user_msg %}")[0] + html.split("{% endif %}")[-1]

        return html

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(self.render_page().encode())

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        post_data = self.rfile.read(length).decode()
        params = urllib.parse.parse_qs(post_data)
        message = params.get("message", [""])[0]

        response = get_car_details(message) if message else "Please ask about a car."
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(self.render_page(user_msg=message, bot_response=response).encode())

def run():
    server = HTTPServer((HOST, PORT), ChatHandler)
    print(f"🚀 Server running at http://{HOST}:{PORT}")
    server.serve_forever()

if __name__ == "__main__":
    run()
