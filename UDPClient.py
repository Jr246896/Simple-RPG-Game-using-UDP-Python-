from socket import *
import csv
import os
from io import StringIO
serverName = 'localhost'
serverPort = 12000
clientSocket = socket(AF_INET, SOCK_DGRAM)

class Player :
    def __init__(self, lives, avatar, sword, shield, slayingPotion, healingPotion) :
        self.lives = lives
        self.avatar = avatar
        self.sword = sword
        self.shield = shield
        self.slayingPotion = slayingPotion
        self.healingPotion = healingPotion

def displayPlayer (Player) :
    toBeDisplayed = ""
    if Player.sword == '-1' :
         
        toBeDisplayed += "\nPlayer Stats: \n"
        toBeDisplayed += "Lives: " + Player.lives + "\n"
        toBeDisplayed += "Avatar: " + Player.avatar + "\n"
        toBeDisplayed += "Sword: unassigned\n"
        toBeDisplayed += "Shield: unassigned\n"
        toBeDisplayed += "Slaying Potion: unassigned\n"
        toBeDisplayed += "Healing Potion: unassigned\n"
    else :
        toBeDisplayed += "\nPlayer Stats: \n"
        toBeDisplayed += "Lives: " + Player.lives + "\n"
        toBeDisplayed += "Avatar: " + Player.avatar + "\n"
        toBeDisplayed += "Sword: " + Player.sword + "\n"
        toBeDisplayed += "Shield: " + Player.shield + "\n"
        toBeDisplayed += "Slaying Potion: " + Player.slayingPotion + "\n"
        toBeDisplayed += "Healing Potion: " + Player.healingPotion + "\n"

    return toBeDisplayed

def pickStrengths (Player) : 
    print("Spend your points on skills. Each skill can range from level 0 to 3.\n")
    validAttributes = False
    swordUnconfirmed = 0
    shieldUnconfirmed = 0
    slayingPotionUnconfirmed = 0
    healingPotionUnconfirmed = 0

    while validAttributes == False :
        totalSpent = 0
        swordUnconfirmed = int(input("Sword: "))
        shieldUnconfirmed = int(input("Shield: "))
        slayingPotionUnconfirmed = int(input("Slaying Potion: "))
        healingPotionUnconfirmed = int(input("Healing Potion: "))
        #count the number of skill points spent to determine if it was valid
        totalSpent = swordUnconfirmed + shieldUnconfirmed + slayingPotionUnconfirmed + healingPotionUnconfirmed
        #check to make sure each atrriute recieved a value between [0,3]
        if totalSpent != 10 or  not(0 <= swordUnconfirmed <=3) or not (0 <= shieldUnconfirmed <= 3) or not(0 <= slayingPotionUnconfirmed <= 3) or not(0 <= healingPotionUnconfirmed <= 3):
            print ("\nInvalid amount of skill points spent. Try again.\n")
            validAttributes = False
        else : validAttributes = True

    Player.sword = str(swordUnconfirmed)
    Player.shield = str(shieldUnconfirmed)
    Player.slayingPotion = str(slayingPotionUnconfirmed)
    Player.healingPotion = str(healingPotionUnconfirmed)

def fightRequest (Player) :
    fightData = ""
    boss = input("Who would you like to attack?\n" )
    #some funcionality to ensure boss is valid

    #loop to make sure user eneter a valid weapon choice
    validWeapon = False
    while validWeapon == False :
        weapon = input("what weapon would you like to attack with?\n(1)Sword\n(2)Slaying Potion")
        if weapon == '1' :
            fightWeapon = "sword"
            validWeapon = True
        if weapon == '2' :
            fightWeapon = "slaying potion"
            validWeapon = True
        else : print("Invalid entry for weapon. Please try again.\n")

    attackStrength = input("What Strength would you like to attack with? ")

    fightData = fightData + userName + "," #requester
    fightData = fightData + boss + ","
    fightData = fightData + fightWeapon + ","
    fightData = fightData + attackStrength + ","
    clientSocket.sendto(("FIGHT,"+fightData).encode(), (serverName, serverPort))

def activePlayersRequest (userName) :
    #After client initializes character, ask if they'd like to see list of active players
    response = input("Woud you like to see all other active players? ")
    #if the response from player is y
    if response == 'y' :
        clientSocket.sendto(("ACTIVE,"+userName).encode(),(serverName, serverPort)) #let the server know the client wants the list and who's asking
    else : quit()

def showFightRequests (userName) :
    response = input("Would you like to see a list of confirmed fight requests? ")
    if response == 'y' :
        clientSocket.sendto(("FIGHTLIST," + userName).encode(), (serverName, serverPort))
        fightList, serverAddress = clientSocket.recvfrom(2048)
        print(fightList.decode())

def uploadAvatar (name) :
    #uploads a jpg avatar to the server, but file size must be < 60KB
    while True :

        answer = input("Would you like to uplaod an avatar? (y/n)")
        if answer != "y" : #if user doesn't want to upload an avatar continue
            break 
        filePathJpg = input("Please enter the file path for the image you'd like to upload as your avatar: ")

        if not os.path.exists(filePathJpg) :
            print ("Invalid file path, file not found! \n")
        else :
            with open(filePathJpg, "rb") as f:
                fileData = f.read()
            header = f"AVATARUP, {name}, {len(fileData)}"
            clientSocket.sendto(header.encode(), (serverName, serverPort))
            clientSocket.sendto(fileData, (serverName, serverPort))
            break

def stealAvatar (user) : #paramter is the user who's avatar we're taking
    header = "AVATARDOWN," + user
    clientSocket.sendto(header.encode(), (serverName, serverPort))
    stolenSize, serverAddress = clientSocket.recvfrom(2048)
    stolenAvatar, serverAddress = clientSocket.recvfrom(int(stolenSize.decode()))
    os.makedirs(userName + "'s downloads", exist_ok=True) #ensure the folder exists if not make it
    filePath = os.path.join(userName + "'s downloads", "my.jpg") #userName is client's username
    with open (filePath, "wb") as f:
        f.write(stolenAvatar)

while True :
    #Ask client to enter username and password and store
    userName = input('Username: ')
    passWord = input('\nPassword: ')
    credentials = userName + "," + passWord

    #Send username and password to server
    clientSocket.sendto(("LOGIN,"+credentials).encode(),(serverName, serverPort))
    loginStatus, serverAddress = clientSocket.recvfrom(2048)


    if (loginStatus.decode() == "Game Over") :
        print("You are out of lives and cannot participate in the game, goodbye.")
        exit()
    elif (loginStatus.decode() == "1") :
        #logged in successfully
        #obtain all attributes associated with client from server
        clientStats, serverAddress = clientSocket.recvfrom(2048)
        csvClientStats = StringIO(clientStats.decode())
        reader = csv.reader(csvClientStats)
        playerAttributes = []
        for row in reader :
            playerAttributes += row
        #create client user with attriutes passed from server
        client = Player(playerAttributes[0], playerAttributes[1], playerAttributes[2], playerAttributes[3], playerAttributes[4], playerAttributes[5])
        print(displayPlayer(client))
        break
    else :
        #loginStatus == "-1"
        choice = input('Invalid username or password.\n(1) Try again\n(2) Quit\n')

        if choice == '2' :
            quit()
        if choice == '1' :
            continue

#check to see if the gamer is inactive 
if client.sword == '-1' :
    uploadAvatar(userName)
    print ("You are given 10 strengths.\n")
    pickStrengths(client)
    print(displayPlayer(client))
    #After client sets attribute values, update server table with this data
    clientStats = (client.lives + "," + client.avatar + "," + client.sword + "," + client.shield + "," + client.slayingPotion + "," + client.healingPotion)
    clientSocket.sendto(("UPDATE,"+ userName + "," +clientStats).encode(), (serverName, serverPort))

activePlayersRequest(userName)
repsonse, serverAddress = clientSocket.recvfrom(2048)
print(repsonse.decode())
if (repsonse.decode() == "No other active users exist yet! \n") :
    quit()

#ask user if they want the fights list from server
showFightRequests(userName)

#implement client side funstion to prompt user if they want to download another user's avatar from the server
download = input("Would you like to download another player's avatar? (y/n) ")
if download == "y" :
    who = input("Enter the name of the player whos avatar you want to download: ")
    stealAvatar(who)

#send fight request to server
fight = input("Would you like to make a fight request? (y/n)")
while fight == "y" :
    fightRequest(client)
    #update client data with results of fight
    clientStats, serverAddress = clientSocket.recvfrom(2048)
    csvClientStats = StringIO(clientStats.decode())
    reader = csv.reader(csvClientStats)
    playerAttributes = []
    for row in reader :
        playerAttributes += row
    fight = input("Would you like to make a fight request? (y/n)")

print(displayPlayer(client))

activePlayersRequest(userName)
repsonse, serverAddress = clientSocket.recvfrom(2048)
print(repsonse.decode())
if (repsonse.decode() == "No other active users exist yet! \n") :
    quit()



clientSocket.close()
