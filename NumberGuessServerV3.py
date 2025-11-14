# Number Guess Game Server - Version 3
# Author: Jiazhen Zhou
# Revised by: Aaron Srok
# Date: October 7, 2025
# This version adds file processing and support of more services

from socket import *
from _thread import *
from random import randint

def checkIndRecord(clientRequest, connectSocket):
    userName = clientRequest.split(' ')[1].strip()
    try:
        with open("gameRecord.txt", "r") as inputFile:
            lines = inputFile.readlines()
    except FileNotFoundError:
        lines = []

    response = "RecordResponse\n"
    for line in lines:
        if line.strip():
            parts = [p.strip() for p in line.split(',')]
            if len(parts) == 4 and parts[0] == userName:
                name, number, guesses, score = parts
                response += f"Name: {name}, Number: {number}, Guesses: {guesses}, Score: {score}\n"

    if response == "RecordResponse\n":
        response += "No records found for that user.\n"
    connectSocket.send(response.encode())


def playGame(clientRequest, connectSocket):
    userName = clientRequest.split(' ')[1].strip()
    welcomeMessage = f"Welcome {userName}! Please input a guess between 1 and 100: "
    connectSocket.send(welcomeMessage.encode())

    number = randint(1, 100)
    guessCount = 0

    while True:
        guessRequest = connectSocket.recv(1024).decode().strip()
        if not guessRequest:
            break
        if guessRequest.split(' ')[0].strip() != "Guess":
            continue

        guessedNumber = int(guessRequest.split(' ')[1].strip())
        guessCount += 1

        if guessedNumber > number:
            guessResponse = "hint lower"
        elif guessedNumber < number:
            guessResponse = "hint higher"
        else:
            guessResponse = "hint correct"

        connectSocket.send(guessResponse.encode())

        if guessedNumber == number:
            score = 7.0/guessCount
            playRecord = f"{userName},{number},{guessCount},{score:.2f}\n"
            with open("gameRecord.txt", "a+") as outputFile:
                outputFile.write(playRecord)
            break


def topThreeRecord(connectSocket):
    try:
        with open("gameRecord.txt", "r") as f:
            records = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        records = []

    if not records:
        connectSocket.send("TopThreeResponse \nNo records found.\n".encode())
        return

    records.sort(key = lambda r: int(r.split(',')[2]))
    top_three = records[:3]

    response = "TopThreeRecord\r\n" + "\n".join(top_three) + "\n"
    connectSocket.send(response.encode())


def lastGameRank(clientRequest, connectSocket):
    username = clientRequest.split(' ')[1].strip()
    try:
        with open("gameRecord.txt", "r") as f:
            records = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        records = []

    if not records:
        connectSocket.send("LastGameRankResponse NoRecords\r\n".encode())
        return

    user_records = [r for r in records if r.split(',')[0] == username]
    if not user_records:
        connectSocket.send("LastGameRankResponse NoUser\r\n".encode())
        return

    last_game = user_records[-1]
    last_attempts = int(last_game.split(',')[2])

    sorted_records = sorted(records, key = lambda r: int(r.split(',')[2]))
    attempts = [int(r.split(',')[2]) for r in sorted_records]

    ranks = {}
    rank = 1
    for i, val in enumerate(attempts):
        if val not in ranks:
            ranks[val] = rank
        rank = i+2

    user_rank = ranks[last_attempts]
    response = f"LastGameRankResponse {user_rank}\r\n"
    connectSocket.send(response.encode())


def numberGuessThread(connectSocket):
    print("New client connected")
    clientRequest = connectSocket.recv(1024).decode().strip()
    print(f"Received: {clientRequest}")

    if not clientRequest:
        connectSocket.close()
        return

    requestCommand = clientRequest.split(' ')[0].strip()

    if requestCommand == 'PlayGame':
        playGame(clientRequest, connectSocket)
    elif requestCommand == 'CheckIndRecord':
        checkIndRecord(clientRequest, connectSocket)
    elif requestCommand == 'TopThreeRecord':
        topThreeRecord(connectSocket)
    elif requestCommand == 'LastGameRank':
        lastGameRank(clientRequest, connectSocket)
    else:
        connectSocket.send("Invalid Command\n".encode())

    connectSocket.close()
    print("Client disconnected.")


def serverMain():
    serverPort = 12345
    serverSocket = socket(AF_INET, SOCK_STREAM)
    serverSocket.bind(("", serverPort))
    serverSocket.listen(5)
    print("The Number Guess Game Server is running on port", serverPort)

    while True:
        connectSocket, addr = serverSocket.accept()
        start_new_thread(numberGuessThread, (connectSocket,))


serverMain()
