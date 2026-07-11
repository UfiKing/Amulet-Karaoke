import sqlite3
import yt_dlp
import logging

logger = logging.getLogger(__name__)

databaseName = "database.db"
allTables = set()
allTables.add("test")
currentTable = None

class Song:
    def __init__(self, naslov: str, izvajalec: str, vzdevek: str, vrstaPesmi: str, link: str, id: int = None, length: str = None):

        self.id = id
        self.naslov = naslov
        self.izvajalec = izvajalec
        self.vzdevek = vzdevek
        self.vrstaPesmi = vrstaPesmi
        self.link = link
        self.length = length
        if length is None:
            try:
                with yt_dlp.YoutubeDL() as ydl:
                    link = link.split("&")
                    self.link = link[0]

                    info = ydl.extract_info(self.link, download=False)
                    self.length = info['duration']
                    logger.debug(f"Successfully got length of {self.link}: {self.length}s")
                    self.length = f"{self.length // 60}:{self.length % 60}"
                    logger.debug(f"Converted length to {self.length}")
            except Exception:
                logger.warning(f"Failed to get length of {link}")
        logger.debug(f"Successfully created song with params: {self.__str__()}")

    def __str__(self):
        #return f"{self.name} - {self.singer}"
        return f"id: {self.id}, naslov: {self.naslov}, izvajalec: {self.izvajalec}, vzdevek: {self.vzdevek}, type: {self.vrstaPesmi}, link: {self.link}, length: {self.length}"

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
        length TEXT 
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
        length TEXT 
        );
        """)

        self.refreshQueue()

        cursor.close()
        connection.close()

    #def addToQueue(self, naslov: str, izvajalec: str, vzdevek: str, type: str, link: str, length: int):
    def addToQueue(self, naslov: str, izvajalec: str, vzdevek: str, type: str, link: str):
        song = Song(naslov, izvajalec, vzdevek, type, link)
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()
        values = (song.naslov, song.izvajalec, song.vzdevek, song.vrstaPesmi, song.link, song.length)
        cursor.execute(f"""
        INSERT INTO {self.queueTableName} (naslov, izvajalec, vzdevek, type, link, length) 
        VALUES (?, ?, ?, ?, ?, ?)
        """, values)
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
        INSERT INTO {self.doneTableName} (naslov,izvajalec,vzdevek,type,link,length)
            SELECT naslov,izvajalec,vzdevek,type,link,length FROM {self.queueTableName} WHERE id = {songId}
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

    def getAllSongsDict(self):
        return {song.id: song for song in self.getAllSongs()}

    def swapSongs(self, newIDs: list):
        allSongs = self.getAllSongsDict()
        swappedSongs = list()
        currentIDs = self.getAllSongs() # contains tuples, first element is the old ID, second is the new ID

        for i in range(len(newIDs)):
            if int(newIDs[i]) != currentIDs[i].id:
                swappedSongs.append((currentIDs[i].id, int(newIDs[i])))
        connection = sqlite3.connect(self.databaseName)
        cursor = connection.cursor()

        for song in swappedSongs:
            values = (
                allSongs[song[1]].naslov,
                allSongs[song[1]].izvajalec,
                allSongs[song[1]].vzdevek,
                allSongs[song[1]].vrstaPesmi,
                allSongs[song[1]].link,
                allSongs[song[1]].length,
                song[0]
            )
            cursor.execute(f"""UPDATE {self.queueTableName} 
            SET naslov = ?, 
            izvajalec = ?, 
            vzdevek = ?, 
            type = ?, 
            link = ?, 
            length = ? 
            WHERE id = ?""", values)
            connection.commit()

        connection.close()
        self.refreshQueue()
