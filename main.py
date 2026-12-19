from flask import Flask, request, jsonify, render_template_string
from ron_core import RonBot

app = Flask(__name__)
bot = RonBot()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>RonBot AI</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #101827;
            color: white;
            text-align: center;
            padding: 20px;
        }
        .chat {
            max-width: 600px;
            margin: auto;
            background: #1e293b;
            padding: 20px;
            border-radius: 15px;
        }
        #messages {
            height: 350px;
            overflow-y: auto;
            text-align: left;
            padding: 10px;
            background: #0f172a;
            border-radius: 10px;
            margin-bottom: 15px;
        }
        input {
            width: 70%;
            padding: 12px;
            border-radius: 8px;
            border: none;
        }
        button {
            padding: 12px;
            background: #22c55e;
            border: none;
            border-radius: 8px;
            color: white;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="chat">
        <h1>🤖 RonBot AI</h1>
        <p>Your intelligent learning assistant</p>
        <div id="messages"></div>
        <input id="message" placeholder="Write to RonBot...">
        <button onclick="sendMessage()">Send</button>
    </div>

    <script>
        async function sendMessage() {
            const input = document.getElementById("message");
            const messages = document.getElementById("messages");
            const text = input.value.trim();

            if (!text) return;

            messages.innerHTML += "<p><b>You:</b> " +
                text.replace(/[&<>"]/g, c =>
                    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])
                ) + "</p>";

            input.value = "";

            try {
                const response = await fetch("/chat", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({message: text})
                });

                const data = await response.json();
                messages.innerHTML += "<p><b>RonBot:</b> " +
                    String(data.reply).replace(/[&<>"]/g, c =>
                        ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])
                    ) + "</p>";
            } catch (error) {
                messages.innerHTML += "<p>Connection error.</p>";
            }

            messages.scrollTop = messages.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "")

    try:
        reply = bot.respond(message)
        return jsonify({"reply": str(reply)})
    except Exception as error:
        return jsonify({"reply": "Error: " + str(error)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
