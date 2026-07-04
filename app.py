from flask import Flask, render_template, redirect, url_for, request, Response
from databaseHandler import DatabaseHandler

handler = DatabaseHandler("database.db")
app = Flask(__name__)

def getSongs():
    return handler.getSongs()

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
    return redirect(url_for("home"))

@app.route("/home")
def home():
    return render_template("index.htmx")

@app.route("/prikaz")
def prikaz():
    return render_template("prikaz.htmx", items=handler.getSongs())

@app.route("/prijavi", methods=["GET", "POST"])
def prijavi():
    if request.method == "POST":
        print(request.values)
        songName = request.values["songName"]
        songLink = request.values["songLink"]
        name = request.values["name"]
        handler.addToQueue(songName, songLink, name)
    return render_template("submit.htmx")

@app.route("/admin")
def admin():
    return render_template("admin.htmx", items=handler.getAllSongs())

if __name__ == '__main__':
    app.run(debug=True)
