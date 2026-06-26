import sqlite3
from multiprocessing import connection
from queue import Queue

databaseName = "database.db"
allTables = set()
allTables.add("test")
currentTable = None

class Song:
    def __init__(self, name: str, link: str, singer: str):
        self.name = name
        self.link = link
        self.singer = singer

class DatabaseHandler:
    def __init__(self, databaseName: str):
        self.databaseName = databaseName
        self.queueTableName = "queue"
        self.doneTableName = "done"
        self.songQueue = Queue(maxsize=5)

        self.songQueue.put(Song("silvija", "link1", "ufi"))
        self.songQueue.put(Song("insomnia", "link2", "amulet"))
        self.songQueue.put(Song("zeleni jure", "link3", "blaz"))
        self.songQueue.put(Song("idi", "link4", "ufi in danilo"))
        self.songQueue.put(Song("prazan stan", "link5", "zorc in ufi"))

        connection = sqlite3.connect(databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.queueTableName} (
        id INTEGER PRIMARY KEY,
        songName TEXT,
        songLink TEXT,
        singer TEXT
        );
        """)

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.doneTableName} (
        id INTEGER PRIMARY KEY,
        songName TEXT,
        songLink TEXT,
        singer TEXT
        );
        """)

        cursor.close()
        connection.close()

    def addRow(self, songName, songLink, singer):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        INSERT INTO {self.queueTableName} (songName, songLink, singer)
        VALUES ("{songName}", "{songLink}", "{singer}")
        """)
        cursor.close()
        connection.commit()
        connection.close()

    def getSongs(self):
        return list(self.songQueue)
