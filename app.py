from flask import Flask, render_template

app = Flask(__name__, template_folder='app/templates', static_folder='static', static_url_path="/")

@app.after_request
def disable_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# Default route
@app.route('/')
def index():
    return render_template("index.html")

# Login page
@app.route('/login')
def login():
    return render_template("login.html")

# Register page
@app.route('/register')
def register():
    return render_template("register.html")

# Privacy Policy page
@app.route('/privacy-policy')
def privacy_policy():
    return render_template("privacy_policy.html")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
