from socket import *
import csv
import os
from io import StringIO
serverPort = 12000
serverSocket = socket(AF_INET, SOCK_DGRAM)
serverSocket.bind(('', serverPort))
print ('The server is ready to receive')

#create a class called player 
class Player:
    def __init__(self, userName, passWord, lives = 2, avatar = False, sword = -1, shield = -1, slayingPotion = -1, healingPotion = -1):
        self.userName = userName
        self.passWord = passWord
        self.lives = lives
        self.avatar = avatar
        self.sword = sword
        self.shield = shield
        self.slayingPotion = slayingPotion
        self.healingPotion = healingPotion
#create a class called fight request to process fight requests from clients
class fightReqest:
    def __init__(self, requester, boss, weapon, weaponStrength, winner):
        self.requester = requester
        self.boss = boss
        self.weapon = weapon
        self.weaponStrength = weaponStrength
        self.winner = winner

#create a list of confirmed fight requests, initially empty
fightReqestList = []    

#Create 4 users 
A = Player("A","A")
B = Player("B", "B")
C = Player("C", "C")
D = Player("D", "D")

#Create a list of those users
playersList = [A, B, C, D]

#Create a list of active users 
activePlayersList = []

#Create a list of confirmed fight requests
confirmedFights = []

def userStats (Player) :
    return (str(Player.lives) + "," + str(Player.avatar) + ","
            + str(Player.sword) + "," + str(Player.shield) + "," + str(Player.slayingPotion)
            + "," + str(Player.healingPotion))


#if the client wants a list of active players
def showActiveUsers (name) :

    playerCaller = None
    for i in playersList :
        if i.userName == name :
            playerCaller = i
            break

    if activePlayersList == [] or (len(activePlayersList) == 1 and playerCaller in activePlayersList) :
        showActive = "No other active users exist yet! \n"
    else :
        showActive = f"\nActive User | Sword | Shield | Slaying-Potion | Healing-Potion | Lives"
        for i in activePlayersList :
            if i == playerCaller : #don't add yourself to the other active player's list
                continue
            else :
                showActive += "\n" + (f"{i.userName:^13}") 
                showActive += (f"{i.sword:^8}")
                showActive += (f"{i.shield:^9}")
                showActive += (f"{i.slayingPotion:^17}")
                showActive += (f"{i.healingPotion:^18}")
                showActive += (f"{i.lives:3}")

    #send active players list back to client
    serverSocket.sendto(showActive.encode(), clientAddress)

def processFightRequests (user, boss, fightWeapon, attackStrength, clientAddress) :

    requester = user
    boss = boss
    fightingItem = fightWeapon
    fightingItemStrength = int(attackStrength)
    winner = ""
    error = False

    #check to see if fighting-item-strength is valid
    if requester == "A" :
        indexRequester = 0
    elif requester == "B" :
        indexRequester = 1
    elif requester == "C" :
        indexRequester = 2
    elif requester == "D" :
        indexRequester = 3

    if boss == "A" :
        indexBoss = 0
    elif boss == "B" :
        indexBoss = 1
    elif boss == "C" :
        indexBoss = 2
    elif boss == "D" :
        indexBoss = 3        

    if fightingItem == "sword" :
        if (playersList[indexRequester].sword) < fightingItemStrength :
            error = True
        elif (fightingItemStrength) == (playersList[indexBoss].shield) : #if sword and shield strength are equal
            #both lose a life 
            playersList[indexRequester].lives -= 1
            playersList[indexBoss].lives -= 1
            #attacker loses weapon strength, defender loses shield strength
            playersList[indexRequester].sword -= fightingItemStrength
            playersList[indexBoss].shield -= fightingItemStrength
            winner = "tie"
        elif (fightingItemStrength) > (playersList[indexBoss].shield) :
            #attacker gains a life and defender loses one
            playersList[indexRequester].lives += 1
            playersList[indexBoss].lives -= 1
            (playersList[indexRequester].sword) -= (playersList[indexBoss].shield) #sword loses durability equal to shield
            (playersList[indexBoss].shield) -= (playersList[indexBoss].shield) #defender effectively loses their shield
            winner = playersList[indexRequester].userName #attacker won
        elif (playersList[indexBoss].shield) > (fightingItemStrength) :
            #attacker loses a life and defender gains one
            (playersList[indexRequester].lives) -= 1
            (playersList[indexBoss].lives) += 1
            (playersList[indexBoss].shield) -= (fightingItemStrength) #shield loses durability equal to sword strength
            (playersList[indexRequester].sword) -= (fightingItemStrength) #attacker effectively loses sword
            winner = playersList[indexBoss].userName #defender won
    else : #fighting item was slaying potion
        if (playersList[indexRequester].slayingPotion) < (fightingItemStrength) :
            error = True
        elif (fightingItemStrength) == (playersList[indexBoss].healingPotion) :
            #both lose a life 
            playersList[indexRequester].lives -= 1
            playersList[indexBoss].lives -= 1
            #attacker loses slaying potion strength, defender loses healing potion strength
            playersList[indexRequester].slayingPotion -= fightingItemStrength
            playersList[indexBoss].healingPotion -= fightingItemStrength
            winner = "tie"
        elif (fightingItemStrength) > (playersList[indexBoss].healingPotion) :
            #attacker gains a life and defender loses one
            playersList[indexRequester].lives += 1
            playersList[indexBoss].lives -= 1
            (playersList[indexRequester].slayingPotion) -= (playersList[indexBoss].healingPotion) 
            (playersList[indexBoss].healingPotion) -= (playersList[indexBoss].healingPotion) #defender effectively loses their healing potion
            winner = playersList[indexRequester].userName #attacker won
        elif (playersList[indexBoss].healingPotion) > (fightingItemStrength) :
            #attacker loses a life and defender gains one
            playersList[indexRequester].lives -= 1
            playersList[indexBoss].lives += 1
            (playersList[indexBoss].healingPotion) -= (fightingItemStrength) #healing potion loses durability equal to slaying potion
            (playersList[indexRequester].slayingPotion) -= (fightingItemStrength) #attacker effectively loses slaying potion
            winner = playersList[indexBoss].userName #defender won

    if error == True : #fight request was not valid so do not add to table
        result = "Fight request was invalid! \n"
        
    result = "Requester: " + requester + "\nBoss: " + boss + "\nFighting-Item: " + fightingItem + "\nFighting-Item Stength: " + str(fightingItemStrength) + "\nWinner: " + winner + "\n"
    confirmedFights.append(result) #add request to fights table

    if playersList[indexBoss].lives == 0 : #if lost all lives, no longer active
        activePlayersList.remove(playersList[indexBoss])
    if playersList[indexRequester].lives == 0 :
        activePlayersList.remove(playersList[indexRequester])

    #send status of calling player back to client
    clientMessage = userStats(playersList[indexRequester])
    serverSocket.sendto(clientMessage.encode(), clientAddress) 

def showFights () :
    response = ""
    if confirmedFights == [] : #if empty
        response = "No valid fights have ocurred!\n"
    else :
        for fight in confirmedFights :
            response += fight + "\n" 
    #send fight list back to client
    serverSocket.sendto(response.encode(), clientAddress) 

while 1:
    #Recieve the username and password that the client enters
    message, clientAddress = serverSocket.recvfrom(2048)
    messageParts = message.decode().split(",") #check the action of the message in order to properly handle it
    messageType = messageParts[0]
    
    #define current outside of if enclosures so I can use it throughout
    current = None

    if messageType == "LOGIN" :
        name, password = messageParts[1],messageParts[2]
        #Iterate through the playerlist and look for a matching username
        found = False
        for p in playersList:
            if p.userName == name and p.passWord == password:
                current = p
                found = True
                break
        
        if found == True and current.lives == 0 :
            logInStatus = "Game Over"
            print("User " + current.userName + " is authenticated.\n")
            serverSocket.sendto(logInStatus.encode(), clientAddress)
        elif found == True:
            logInStatus = "1"
            #send successfully authenticated message
            print("User " + current.userName + " is authenticated.\n")
            serverSocket.sendto(logInStatus.encode(), clientAddress)
            #send gamer's current state to the client
            userStatsString = userStats(p)
            #Sending all player's attributes to client
            print("Sending user " + current.userName + "'s attributes to client.\n")
            serverSocket.sendto(userStatsString.encode(), clientAddress)
        else : #log in info not found
            logInStatus = "-1"
            serverSocket.sendto(logInStatus.encode(), clientAddress)

    elif messageType == "AVATARUP" :
        name = messageParts[1] #collect username of client
        fileSize = int(messageParts[2])

        jpgFile,clientAddress = serverSocket.recvfrom(fileSize + 2048) #recieve the image data

        os.makedirs("avatars", exist_ok=True) #ensure the folder exists if not make it
        filePath = os.path.join("avatars",name + ".jpg")
        with open (filePath, "wb") as f:
            f.write(jpgFile)

        print("Saved avatar for " + name + " as " + filePath + ".\n")

    elif messageType == "AVATARDOWN" : #functionality incomplete
        name = messageParts[1] #index of user we're downloading image from
        fileName = os.path.join("avatars", " " + name + ".jpg") #get the file path for the avatar requested
        with open (fileName, "rb") as f:
            jpgFile = f.read()

        serverSocket.sendto(str(len(jpgFile)).encode(), clientAddress) #send jpg file size to client requesting it
        serverSocket.sendto(jpgFile, clientAddress) #send the jpg file itself
        print("Sent avatar " + name + " to client.\n")



    elif messageType == "UPDATE" :
        #Recieve the updated attribute values from client and update user list 
        for p in playersList :
            if p.userName == messageParts[1] :
                current = p
                break
        current.lives = int(messageParts[2])
        current.avatar = messageParts[3]
        current.sword = int(messageParts[4])
        current.shield = int(messageParts[5])
        current.slayingPotion = int(messageParts[6])
        current.healingPotion = int(messageParts[7])
        print("Recieved updated user attributes and updated player info on server.\n")
        if current not in activePlayersList :
            activePlayersList.append(current)

    elif messageType == "ACTIVE" :
        showActiveUsers(messageParts[1])
        print("Sending active users list to user " + messageParts[1] + "\n")
    
    elif messageType == "FIGHT" :
        processFightRequests(messageParts[1],messageParts[2], messageParts[3], messageParts[4],clientAddress)
        print("Processing a fight request for " + messageParts[1] + ".\n")
    
    elif messageType == "FIGHTLIST" :
        showFights()
        print("Sending confirmed fight requests list to user " + messageParts[1] + ".\n")



    #modifiedMessage = message.decode().upper()
    #serverSocket.sendto(modifiedMessage.encode(), clientAddress)
