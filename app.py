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

# Hotels listing page
@app.route('/hotels')
def hotels():
    return render_template("hotels.html")

# Individual hotel detail pages
@app.route('/hotels/aberdeen')
def hotel_aberdeen():
    return render_template("hotels/aberdeen.html")

@app.route('/hotels/belfast')
def hotel_belfast():
    return render_template("hotels/belfast.html")

@app.route('/hotels/birmingham')
def hotel_birmingham():
    return render_template("hotels/birmingham.html")

@app.route('/hotels/bristol')
def hotel_bristol():
    return render_template("hotels/bristol.html")

@app.route('/hotels/cardiff')
def hotel_cardiff():
    return render_template("hotels/cardiff.html")

@app.route('/hotels/edinburgh')
def hotel_edinburgh():
    return render_template("hotels/edinburgh.html")

@app.route('/hotels/glasgow')
def hotel_glasgow():
    return render_template("hotels/glasgow.html")

@app.route('/hotels/london')
def hotel_london():
    return render_template("hotels/london.html")

@app.route('/hotels/manchester')
def hotel_manchester():
    return render_template("hotels/manchester.html")

@app.route('/hotels/newcastle')
def hotel_newcastle():
    return render_template("hotels/newcastle.html")

@app.route('/hotels/norwich')
def hotel_norwich():
    return render_template("hotels/norwich.html")

@app.route('/hotels/nottingham')
def hotel_nottingham():
    return render_template("hotels/nottingham.html")

@app.route('/hotels/oxford')
def hotel_oxford():
    return render_template("hotels/oxford.html")

@app.route('/hotels/plymouth')
def hotel_plymouth():
    return render_template("hotels/plymouth.html")

@app.route('/hotels/swansea')
def hotel_swansea():
    return render_template("hotels/swansea.html")

@app.route('/hotels/bournemouth')
def hotel_bournemouth():
    return render_template("hotels/bournemouth.html")

@app.route('/hotels/kent')
def hotel_kent():
    return render_template("hotels/kent.html")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
