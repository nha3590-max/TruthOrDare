import os

from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from functools import wraps


app = Flask(__name__)


# -------------------------
# APP CONFIG
# -------------------------

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key"
)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///responses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# -------------------------
# DATABASE MODEL
# -------------------------

class Response(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    game_type = db.Column(
        db.String(20),
        nullable=False
    )

    question = db.Column(
        db.String(500),
        nullable=False
    )

    answer = db.Column(
        db.String(1000),
        nullable=False
    )


# -------------------------
# CREATE DATABASE
# -------------------------

with app.app_context():
    db.create_all()


# -------------------------
# HOME PAGE
# -------------------------

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# -------------------------
# SUBMIT ANSWER
# -------------------------

@app.route(
    "/submit",
    methods=["POST"]
)
def submit():

    name = request.form.get(
        "name"
    )

    game_type = request.form.get(
        "game_type"
    )

    question = request.form.get(
        "question"
    )

    answer = request.form.get(
        "answer"
    )


    new_response = Response(

        name=name,

        game_type=game_type,

        question=question,

        answer=answer
    )


    db.session.add(
        new_response
    )

    db.session.commit()


    return """
    <html>

    <head>

        <title>Submitted</title>

        <meta
            name="viewport"
            content="width=device-width, initial-scale=1.0"
        >

        <style>

            body {

                margin: 0;

                min-height: 100vh;

                display: flex;

                justify-content: center;

                align-items: center;

                background:
                    linear-gradient(
                        135deg,
                        #12001f,
                        #32004d
                    );

                color: white;

                font-family: Arial;

                text-align: center;

            }

            .box {

                padding: 35px;

                width: 85%;

                max-width: 400px;

                background:
                    rgba(
                        255,
                        255,
                        255,
                        0.1
                    );

                border-radius: 20px;

            }

            h2 {

                font-size: 26px;

            }

        </style>

    </head>


    <body>

        <div class="box">

            <h2>
                ✅ Answer submitted!
            </h2>

            <p>
                Thanks for playing 😈🔥
            </p>

        </div>

    </body>

    </html>
    """


# -------------------------
# ADMIN PASSWORD
# -------------------------

ADMIN_PASSWORD = os.environ.get(
    "ADMIN_PASSWORD",
    "12345"
)


# -------------------------
# ADMIN LOGIN
# -------------------------

@app.route(
    "/admin",
    methods=["GET", "POST"]
)
def admin():

    if request.method == "POST":

        password = request.form.get(
            "password"
        )


        if password == ADMIN_PASSWORD:

            session[
                "admin_logged_in"
            ] = True

            return redirect(
                "/admin/dashboard"
            )


        else:

            return render_template(
                "admin_login.html",
                error="Wrong password 😈"
            )


    return render_template(
        "admin_login.html"
    )


# -------------------------
# ADMIN PROTECTION
# -------------------------

def admin_required(function):

    @wraps(function)
    def wrapper(
        *args,
        **kwargs
    ):

        if not session.get(
            "admin_logged_in"
        ):

            return redirect(
                "/admin"
            )


        return function(
            *args,
            **kwargs
        )


    return wrapper


# -------------------------
# ADMIN DASHBOARD
# -------------------------

@app.route(
    "/admin/dashboard"
)
@admin_required
def dashboard():

    responses = (
        Response.query
        .order_by(
            Response.id.desc()
        )
        .all()
    )


    return render_template(
        "dashboard.html",
        responses=responses
    )


# -------------------------
# LOGOUT
# -------------------------

@app.route(
    "/admin/logout"
)
def logout():

    session.clear()

    return redirect(
        "/admin"
    )


# -------------------------
# RUN SERVER
# -------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )