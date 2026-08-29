from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

app = Flask(__name__)

# Secret key for login session
app.secret_key = "change-this-secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///responses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    game_type = db.Column(db.String(20), nullable=False)
    question = db.Column(db.String(500), nullable=False)
    answer = db.Column(db.String(1000), nullable=False)


with app.app_context():
    db.create_all()


# -------------------------
# HOME
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# SUBMIT ANSWER
# -------------------------

@app.route("/submit", methods=["POST"])
def submit():

    name = request.form.get("name")
    game_type = request.form.get("game_type")
    question = request.form.get("question")
    answer = request.form.get("answer")

    new_response = Response(
        name=name,
        game_type=game_type,
        question=question,
        answer=answer
    )

    db.session.add(new_response)
    db.session.commit()

    return """
    <h2 style="text-align:center; margin-top:100px;">
        ✅ Answer submitted successfully!
    </h2>

    <p style="text-align:center;">
        You can close this page now 😄
    </p>
    """


# -------------------------
# ADMIN LOGIN
# -------------------------

ADMIN_PASSWORD = "12345"


@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        password = request.form.get("password")

        if password == ADMIN_PASSWORD:

            session["admin_logged_in"] = True

            return redirect("/admin/dashboard")

        else:

            return render_template(
                "admin_login.html",
                error="Wrong password 😈"
            )

    return render_template("admin_login.html")


# -------------------------
# ADMIN DASHBOARD
# -------------------------

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):

            return redirect("/admin")

        return function(*args, **kwargs)

    return wrapper


@app.route("/admin/dashboard")
@admin_required
def dashboard():

    responses = Response.query.order_by(
        Response.id.desc()
    ).all()

    return render_template(
        "dashboard.html",
        responses=responses
    )


# -------------------------
# LOGOUT
# -------------------------

@app.route("/admin/logout")
def logout():

    session.clear()

    return redirect("/admin")


# -------------------------
# RUN SERVER
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)