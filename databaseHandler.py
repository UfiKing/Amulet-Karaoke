import sqlite3
from multiprocessing import connection

databaseName = "database.db"
allTables = set()
allTables.add("test")
currentTable = None

class Song:
    def __init__(self, name: str, link: str, singer: str, id: int = None):
        self.id = id
        self.name = name
        self.link = link
        self.singer = singer

    def __str__(self):
        #return f"{self.name} - {self.singer}"
        return f"id:{self.id} - {self.name} - {self.singer} - {self.link}"

class DatabaseHandler:
    def __init__(self, databaseName: str):
        self.databaseName = databaseName
        self.queueTableName = "queue"
        self.doneTableName = "done"
        self.songQueue = list()


        #self.songQueue.append(Song("silvija", "link1", "ufi"))
        #self.songQueue.append(Song("insomnia", "link2", "amulet"))
        #self.songQueue.append(Song("zeleni jure", "link3", "blaz"))
        #self.songQueue.append(Song("idi", "link4", "ufi in danilo"))
        #self.songQueue.append(Song("prazan stan", "link5", "zorc in ufi"))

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

        self.refreshQueue()

        cursor.close()
        connection.close()

    def addToQueue(self, songName, songLink, singer):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        INSERT INTO {self.queueTableName} (songName, songLink, singer)
        VALUES ("{songName}", "{songLink}", "{singer}")
        """)
        self.refreshQueueConnectionless(cursor)
        cursor.close()
        connection.commit()
        connection.close()

    def refreshQueue(self):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        rows = cursor.execute(f"SELECT * FROM {self.queueTableName} LIMIT 5").fetchall()
        self.songQueue.clear()
        for row in rows:
            self.songQueue.append(Song(row[1], row[2], row[3], row[0]))

    def refreshQueueConnectionless(self, cursor):
        rows = cursor.execute(f"SELECT * FROM {self.queueTableName} LIMIT 5").fetchall()
        self.songQueue.clear()
        for row in rows:
            self.songQueue.append(Song(row[1], row[2], row[3], row[0]))

    def deleteSong(self, songId):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        cursor.execute(f"DELETE FROM {self.queueTableName} WHERE id = {songId}")
        self.refreshQueueConnectionless(cursor)
        connection.commit()
        connection.close()

    def doneSong(self, songId):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        INSERT INTO {self.doneTableName}
            SELECT * FROM {self.queueTableName} WHERE id = {songId}
        """)
        cursor.execute(f"DELETE FROM {self.queueTableName} WHERE id = {songId}")
        self.refreshQueueConnectionless(cursor)
        connection.commit()
        connection.close()

    def getSongs(self):
        return list(self.songQueue)

    def getAllSongs(self):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        l = list()
        rows = cursor.execute(f"SELECT * FROM {self.queueTableName}").fetchall()
        for row in rows:
            l.append(Song(row[1], row[2], row[3], row[0]))
        connection.commit()
        connection.close()
        return l
