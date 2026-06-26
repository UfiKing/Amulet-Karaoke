from flask import Flask, render_template, redirect, url_for, request
from databaseHandler import DatabaseHandler

handler = DatabaseHandler("database.db")
app = Flask(__name__)

def getSongs():
    return handler.getSongs()

@app.route("/api/list")
def getList():
    return render_template("_list.htmx", items=handler.getSongs())

@app.route('/')
def main():  # put application's code here
    return redirect(url_for("client"))
    #return render_template("index.htmx")

@app.route('/client', methods=["GET", "POST"])
def client():
    if request.method == "POST":
        print(request.values)
        songName = request.values["songName"]
        songLink = request.values["songLink"]
        name = request.values["name"]
        handler.addRow(songName, songLink, name)
    return render_template("client.htmx")

@app.route("/prikaz")
def prikaz():
    return render_template("prikaz.htmx", items=handler.getSongs())

@app.route("/create")
def create():
    return render_template("client.htmx")

@app.route("/insert")
def insert():
    return render_template("client.htmx")


if __name__ == '__main__':
    app.run(debug=True)
