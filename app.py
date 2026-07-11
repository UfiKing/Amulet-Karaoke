from flask import Flask, render_template, redirect, url_for, request, Response, make_response
from databaseHandler import DatabaseHandler, Song
import logging
import asyncio
from formHandlers import SongForm
import os

logger = logging.getLogger(__name__)
logging.basicConfig(filename="app.log", level=logging.DEBUG, format="%(asctime)s %(name)s %(levelname)s: %(message)s")
handler = DatabaseHandler("database.db")
app = Flask(__name__)

def getSongs():
    return handler.getSongs()

@app.route("/api/updateOrder", methods=["POST"])
async def updateOrder():
    newIDs = request.form.getlist("song-id")
    handler.swapSongs(newIDs)
    response = make_response("",204)
    response.headers["HX-Trigger"] = "RefreshQueue"
    return response

@app.route("/api/list")
def getList():
    return render_template("_list.htmx", items=handler.getSongs())


@app.route("/api/adminList")
def getAdminList():
    return render_template("_admin_list.htmx", items=handler.getAllSongs())


@app.route("/api/delete/<int:id>", methods=["DELETE"])
def delete(id):
    handler.deleteSong(id)
    return Response(status=204)

@app.route("/api/done/<int:id>", methods=["DELETE"])
def done(id):
    handler.doneSong(id)
    return Response(status=204)

@app.route('/')
def main():  # put application's code here
    return redirect(url_for("prikaz"))

@app.route("/home", methods=["GET", "POST"])
def home():
    form = SongForm()
    if form.validate_on_submit():
        print(form.data)
    return render_template("index.htmx", form=form)

@app.route("/show")
@app.route("/prikaz")
def prikaz():
    return render_template("prikaz.htmx", items=handler.getSongs())

@app.route("/submit", methods=["GET", "POST"])
@app.route("/prijavi", methods=["GET", "POST"])
async def prijavi():
    form = SongForm()
    if form.validate_on_submit():
        print("a")
        if request.cookies.get("pelin") == "true":
            return redirect(url_for("failure"))
        print(form.data)
        naslov = form.data["naslov"]
        izvajalec = form.data["izvajalec"]
        vzdevek = form.data["vzdevek"]
        vrstaPesmi = form.data["vrstaPesmi"]
        link = form.data["link"]

        handler.addToQueue(naslov, izvajalec, vzdevek, vrstaPesmi, link)
        response = Response()
        response.status_code = 302
        response.location = "/success"
        response.set_cookie("pelin", "true", max_age=60)
        return response
    return render_template("submit.htmx", form=form)

@app.route("/admin")
def admin():
    return render_template("admin.htmx", items=handler.getAllSongs())

@app.route("/success")
def success():
    return render_template("success.htmx")

@app.route("/failure")
def failure():
    return render_template("failure.htmx")



if __name__ == '__main__':
    app.config["SECRET_KEY"] = os.urandom(32)
    app.run(debug=True)
