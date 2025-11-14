# Number Guess Game Client - Version 3
# Author: Jiazhen Zhou
# Revised by: Aaron Srok
# Date: October 7, 2025
# This version adds file processing and support of more services

from socket import *

def playNewGame(clientSocket):
    userName = input("Enter your username: ")
    playGameMessage = f"PlayGame {userName}\n"
    clientSocket.send(playGameMessage.encode())

    playGameResponse = clientSocket.recv(1024).decode()
    print(playGameResponse)

    if "Welcome" in playGameResponse:
        while True:
            guessedNumber = input("Enter your guess (or type 'quit' to exit): ")
            if guessedNumber.lower() == "quit":
                break

            guessMessage = f"Guess {guessedNumber}"
            clientSocket.send(guessMessage.encode())

            guessResponse = clientSocket.recv(1024).decode()
            if "hint" in guessResponse:
                hintMessage = guessResponse.split(' ')[1].strip()
                if hintMessage == "correct":
                    print("Congratulations, you guessed correctly")
                    break
                else:
                    print(f"The number is {hintMessage}")


def checkIndRecord(clientSocket):
    userName = input("Enter the username to check: ")
    checkIndRecordRequest = f"CheckIndRecord {userName}\n"
    clientSocket.send(checkIndRecordRequest.encode())
    response = clientSocket.recv(1024).decode()
    print(response)


def topThreeRecord(clientSocket):
    clientSocket.send("TopThreeRecord\r\n".encode())
    response = clientSocket.recv(2048).decode()
    print("\n--- Top Three Records ---")
    print(response)


def lastGameRank(clientSocket):
    username = input("Enter username to check rank: ")
    message = f"LastGameRank {username}\r\n"
    clientSocket.send(message.encode())
    response = clientSocket.recv(1024).decode()
    print("\n--- Last Game Rank ---")
    print(response)


def ClientMain():
    serverIP = "localhost"
    serverPort = 12345

    while True:
        clientSocket = socket(AF_INET, SOCK_STREAM)
        clientSocket.connect((serverIP, serverPort))

        print("\nWelcome to the Number Guess Game")
        print("1 - Play a new game")
        print("2 - Check all play records for a user")
        print("3 - View top three records")
        print("4 - Check last game rank")
        print("Other - Exit the application")

        choice = input("Select an option: ")

        if choice == '1':
            playNewGame(clientSocket)
        elif choice == '2':
            checkIndRecord(clientSocket)
        elif choice == '3':
            topThreeRecord(clientSocket)
        elif choice == '4':
            lastGameRank(clientSocket)
        else:
            print("Exiting the application")
            clientSocket.close()
            break

        clientSocket.close()


ClientMain()
