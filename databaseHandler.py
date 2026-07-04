import sqlite3
import yt_dlp
import logging

logger = logging.getLogger(__name__)

databaseName = "database.db"
allTables = set()
allTables.add("test")
currentTable = None

class Song:
    def __init__(self, naslov: str, izvajalec: str, vzdevek: str, type: str, link: str, id: int = None, length: int = None):
        self.id = id
        self.naslov = naslov
        self.izvajalec = izvajalec
        self.vzdevek = vzdevek
        self.type = type
        self.link = link
        self.length = length
        if length is None:
            try:
                with yt_dlp.YoutubeDL() as ydl:
                    info = ydl.extract_info(link, download=False)
                    self.length = info['duration']
            except Exception as e:
                logger.warning(f"Failed to get length of {link}")
        logger.debug(f"Successfully created song with params: {self.__str__()}")

    def __str__(self):
        #return f"{self.name} - {self.singer}"
        return f"id: {self.id}, naslov: {self.naslov}, izvajalec: {self.izvajalec}, vzdevek: {self.vzdevek}, type: {self.type}, link: {self.link}, length: {self.length}"

class DatabaseHandler:
    def __init__(self, databaseName: str):
        self.databaseName = databaseName
        self.queueTableName = "queue"
        self.doneTableName = "done"
        self.songQueue = list()

        connection = sqlite3.connect(databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.queueTableName} (
        id INTEGER PRIMARY KEY,
        naslov TEXT,
        izvajalec TEXT,
        vzdevek TEXT,
        type TEXT,
        link TEXT,
        length INTEGER
        );
        """)

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.doneTableName} (
        id INTEGER PRIMARY KEY,
        naslov TEXT,
        izvajalec TEXT,
        vzdevek TEXT,
        type TEXT,
        link TEXT,
        length INTEGER
        );
        """)

        self.refreshQueue()

        cursor.close()
        connection.close()

    #def addToQueue(self, naslov: str, izvajalec: str, vzdevek: str, type: str, link: str, length: int):
    def addToQueue(self, song: Song):
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        cursor.execute(f"""
        INSERT INTO {self.queueTableName} (naslov, izvajalec, vzdevek, type, link, length) 
        VALUES ("{song.naslov}", "{song.izvajalec}", "{song.vzdevek}", "{song.type}", "{song.link}", "{song.length}")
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
            self.songQueue.append(Song(row[1], row[2], row[3], row[4], row[5], row[0], row[6]))

    def refreshQueueConnectionless(self, cursor):
        rows = cursor.execute(f"SELECT * FROM {self.queueTableName} LIMIT 5").fetchall()
        self.songQueue.clear()
        for row in rows:
            self.songQueue.append(Song(row[1], row[2], row[3], row[4], row[5], row[0], row[6]))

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
            l.append(Song(row[1], row[2], row[3], row[4], row[5], row[0], row[6]))
        connection.commit()
        connection.close()
        return l
