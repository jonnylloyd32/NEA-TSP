from calendar import c
from os import times
from stat import filemode
import matplotlib.pyplot as plt
#import matplotlib.ticker as ticker
#import networkx as nx
import tkinter as tk
import time
import numpy as np
import math
import threading

from abc import ABC, abstractmethod
from itertools import permutations
from itertools import combinations
from tkinter import *
from tkinter import messagebox
from tkinter import filedialog
from tkinter import ttk
from tkinter.ttk import *
from PIL import Image, ImageTk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from fileinput import filename



class Route:
    def __init__(self, cities):
        self.cities = cities
    def distance(self):
        total_distance = 0
        for i in range(len(self.cities)):
            current_city = self.cities[i]
            next_city = self.cities[(i + 1) % len(self.cities)]
            total_distance += current_city.distanceTo(next_city)
        return total_distance
    def addCity(self, city):
        self.cities.append(city)
    def getCities(self):
        return self.cities


#creates the city class and give each object x and y coordinate parameters
class City:
    def __init__(self, x, y):
        self.x = x
        self.y = y


    #calculates the distance to the next city according to the algorithm
    def distanceTo(self, next):
        actualDist = math.sqrt((self.x - next.x)**2 + (self.y - next.y)**2)
        return actualDist

    def __repr__(self):
        return f"City({self.x}, {self.y})"



def RouteDistanceCalc(route):
    distance = 0

    for i in range(len(route)):
        current = route[i]
        nextCity = route[(i+1) % len(route)]

        distance += current.distanceTo(nextCity)

    return distance



#the function to load the cities from the given filename
def loadCities(filename):
    cities = []

#error handling

    try:
        with open(filename) as file:
            for line in file:
                x, y = map(float
                           , line.strip().split(","))
                cities.append(City(x, y))
                
#checks if the file name is available and calls this 
    except FileNotFoundError:
        raise Exception("Check if the file is added to the folder correctly or if you miss-spelt it") 

#checks if the file has the correct format to read
    except ValueError:
        raise Exception("coordinates in the file must be in the form x,y") 
    return cities









#simply used to load default cities for testing purpose and menu additions
def loadDefaultCities():
    cities = []
    file = "Coords.txt"
    try:
        with open(file) as file:
                for line in file:
                    x, y = map(float, line.strip().split(","))
                    cities.append(City(x, y))
    except FileNotFoundError:
        raise Exception("Check if the file is added to the folder correctly or if you miss-spelt it") 
    
    return cities



class Plotter:
    def __init__(self, cities):
        self.cities = cities

    def drawGraph(self):
        plt.ylim(-90, 90)
        plt.xlim(-180, 180)


        #loads the map image file
        img = plt.imread("Equirectangular.jpg")

        #creates a list of xand y coordinates from each city object
        xCoords = [city.x for city in self.cities]
        yCoords = [city.y for city in self.cities]

        #puts the map background in the correct place
        plt.imshow(img, extent=[-180, 180, -90, 90])

        #actually plots the points using the coord list from above assigning values to the points
        plt.scatter(xCoords, yCoords, color = "black", s = 10)


        #plots the number of the city in order of reading from the file
        for i in range(len(self.cities)):
            plt.text(xCoords[i], yCoords[i], str(i), color = "red")

        #draws the route
        xCoords.append(self.cities[0].x)
        yCoords.append(self.cities[0].y)
        plt.plot(xCoords, yCoords, color="white")
        

        
        #handles the values and labels on the graph that never change
        plt.xlabel("X Coordinate")
        plt.ylabel("Y Coordinate")
        plt.title("TSP Cities")
        plt.axis("equal")    
        plt.grid(True)
        plt.show()


class tspSolver(ABC):
    #abstracty method to define the contract for the algorithms to abide by 
    #ensures that every method must solve
    @abstractmethod
    def solve (self, cities):
        pass




#nearest naighbour solver class
class NN(tspSolver):
    
    
    def solve(self, cities):
        
        totalDistance = 0
        print("running nearest neighbour")
        route = []
        #creates a copy of the list of cities and stores it as unvisited

        unvisited = cities.copy()
        #print(f"list of cities + coords i am going to explore: {unvisited}")
        current = unvisited.pop(0)

        route.append(current)

        if len(unvisited) == 0:
            return route
        else:
            nearest = unvisited[0]

 
        #unvisited.remove(nearest)
        #checks if they have all been visited yet and continues if there are still some cities that are yet to be visited
        while len(unvisited) > 0:
            nearest = unvisited[0]

            #loops through the list of all unvisited cities
            for city in unvisited:
                #if the distance to the current city is less than distance to the 
                if current.distanceTo(city) < current.distanceTo(nearest):
                    nearest = city

            previous = current
            current = nearest

            route.append(current)
            unvisited.remove(current)

            totalDistance += previous.distanceTo(current)
            print(current)

        totalDistance += current.distanceTo(route[0])    
        print (f"this routes total distance is: {totalDistance}")
        
        
        print(route)
        return route
        #return cities


class twoOpt(tspSolver):

   
    def solve(self, cities):
        
        
        route = NN().solve(cities)
        improved = True 

        #while the routes efficiency is still being improved
        while improved:
            improved = False


            optimal = RouteDistanceCalc(route)
         

            #logic of despair and agony
            #loops through the list of cities in a loop
            #the -2 here is necessary to leave enough room for th j variable to be at least 2 values ahead of it in the list
            #if it was only 1 value ahead it wouldnt make a great difference in the route
            #i chooses where the reversed section ends and j chooses where it starts
            #flipping wasteman

            for i in range(1, len(route)-2):

                for j in range(i+1, len(route)):
                    #need to reverse the section between i and j
                    newRoute = (route[:i] + route[i:j][::-1] + route[j:])


                    newDistance = RouteDistanceCalc(newRoute)

                    #checks if the new distance is better than the "optimal" distance
                    if newDistance < optimal:
                        route = newRoute
                        optimal = newDistance
                        improved = True
                    
                    

        print("Improved distance:", RouteDistanceCalc(route))
        
        
       
        print(route)
        return route


#brute force solver class
class BruteForce(tspSolver):

    
    def solve(self, cities):
        if len(cities) > 12:
            print("WARNING: MANY NODES PRESENT WILL TAKE AGES")
        
        
        print(cities)
        #loads it as infinity because we are lookiong for the smallest value so we start checking from the biggest value
        bestDistance = math.inf
        bestRoute = []

        unvisited = cities.copy()
        

        print(f"list of cities + coords i am going to explore: {unvisited}")

        startCity = unvisited.pop(0)
        print(f"Starting city: {startCity}")
        print(f"Remaining cities: {unvisited}")

        #generates every possible order of the unvisitd cities left
        for permutation in permutations(unvisited):
            #adds the start city to the end of the now list of every combination (was a tuple before the "list" conversion)
            currentRoute = [startCity] + list(permutation)
            currentDistance = RouteDistanceCalc(currentRoute)

            if currentDistance < bestDistance:
                bestDistance = currentDistance
                bestRoute = currentRoute



        totalDistance = bestDistance
        print(f"shortest distance calculated: {bestDistance}")
        

       
        

        return bestRoute


#HeldKarp solver class

class HeldKarp(tspSolver):
    def solve(self, cities):
        #number of cities in the path
        numCities = len(cities)


        #this creates a matrix using the number of cities, at the time its 12, so it creates a 12 X 12  2D matrix an dfills it in with 0's
        dist = np.zeros((numCities, numCities), dtype=float)
        #print(dist)


        #fills in the matrix with the distanceTo method essentially calculating the distance to each node from the starting point
        for i in range (numCities):
            for j in range (numCities):
                dist[i][j] = cities[i].distanceTo(cities[j])

        #print(dist)

        #two dictionaries
        #dp is shortest distance knonwn for a route
        #it is a subset of visited cites and the current city


        # p[arent is the previous city
        #

        #
        dp = {}
        parent = {}
        for i in range(1, numCities):
            subset = frozenset([0, i])

            dp[(subset, i)] = dist[0][i]

            parent[(subset, i)] = 0
        #print("dp:", dp)
        #print("parent:", parent)
        #print("number of cities:", numCities)
       
        for subset_size in range(3, numCities + 1):
            for subset in combinations(range(numCities), subset_size):
                if 0 not in subset:
                    continue

                subset = frozenset(subset)

                for j in subset:
                    if j == 0:
                        continue

                    #
                    best_cost = float('inf')
                    best_parent = None

                    prev_subset = subset - {j}

                    for i in prev_subset:
                        if i == 0:
                            continue

                        cost = dp[(prev_subset, i)] + dist[i][j]
                        if cost < best_cost:
                            best_cost = cost
                            best_parent = i

                    dp[(subset, j)] = best_cost
                    parent[(subset, j)] = best_parent

        all_cities = frozenset(range(numCities))

        best_cost = float('inf')
        best_last_city = None

        for j in range(1, numCities):
            cost = dp[(all_cities, j)] + dist[j][0]
            if cost < best_cost:
                best_cost = cost
                best_last_city = j

        path = []

        subset = all_cities
        last = best_last_city

        while last != 0:
            path.append(last)
            last = parent[(subset, last)]
            subset = subset - {path[-1]}

        path.append(0)

        path.reverse()
        path.append(0)



        myRoute = [cities[i] for i in path]


        totalDist = RouteDistanceCalc(myRoute)
        print(totalDist)
        return myRoute




#Start with city 0.
#Build the route one city at a time.
#At each point, branch by trying every possible unvisited city.
#Calculate a lower bound for the best possible completion of that partial route.
#If that lower bound is already worse than the best complete route we've found, don't explore that branch.
#Otherwise, keep exploring it.
#Once all cities are visited, calculate the complete route and update the best route.
#        



class BranchandBound(tspSolver):

    def solve(self, cities):

        startCity = cities[0]
        initialRoute = [startCity]
        #calculates how many cities are in the list
        numCities = len(cities)
        #creates a 2D matrix of the distances between each city with the distanceTo method
        dist_Matrix = np.zeros((numCities, numCities), dtype=float)
        #loops through the cities calculating distance to eachother and adds it to the 2D matrix
        for i in range(numCities):
            for j in range(numCities):
                dist_Matrix[i][j] = cities[i].distanceTo(cities[j])

        #initialises the best route list and creates an infinite value for distance so that it is never exceded by any other distance
        bestRoute = []
        bestDistance = float('inf')

        #sets the start city to the first city in the list
        startCity = cities[0]

        for i in range(1, len(cities)):
            currentCity = cities[i]
            initialRoute += [currentCity]


        bestRoute = initialRoute
        bestDistance = RouteDistanceCalc(bestRoute)


        currentRoute = [startCity]
        #sets the unvisited cities to all the cities except the first one which is the start city
        unvisited = cities[1:]

        def BaB(currentRoute, unvisited, currentDistance):
            nonlocal bestRoute, bestDistance

            if len(unvisited) == 0:
                #currentRoute[-1] is the final item in the list of cities
                #currentRoute[0] is the first item in the list of cities
                totalDistance = (currentDistance + currentRoute[len(currentRoute) - 1].distanceTo(currentRoute[0]))
                if totalDistance < bestDistance:
                    bestDistance = totalDistance
                    bestRoute = currentRoute.copy() 

                    return
                #sets the lowest bound to the curent distance of the route so far to act as a marker to compare
                bound = currentDistance

                #loops through all the unvisited cities and
                for city in unvisited:
                    nearestDistance = float('inf')

                    #loops through all the cities to find the nearest distance to the current city
                    for otherCity in cities:
                        if city != otherCity:
                            distance = city.distanceTo(otherCity)
                            if distance < nearestDistance:
                                nearestDistance = distance
                    bound += nearestDistance

                    if bound >= bestDistance:   
                        return 


                    #loops through all the currently unvisted cities and ads them to the current route and removes them from this list
                    for city in unvisited:
                        #copys the current route and adds the new city to it
                        newRoute = currentRoute.copy()
                        #adds the city to the end of the current route
                        newRoute.append(city)

                        newUnvisited = unvisited.copy()
                        newUnvisited.remove(city)

                        #updates newDistance with the distance from last city in currentRioute to the new city being added here
                        newDistance = (currentDistance + currentRoute[-1].distanceTo(city))

                        #makes the recursive call back to the function to explore new routes with the now updated unvisited items
                        BaB(newRoute, newUnvisited, newDistance)


        


        #def BaB(currentRoute, unvisited):
        #    nonlocal bestRoute, bestDistance
        #    
        #    return bestRoute

        #return bestRoute






def geographicDistanceCalc(city1, city2):
    #converts lat and long from degrees to radians
    lat1 = math.radians(city1.y)
    lon1 = math.radians(city1.x)
    lat2 = math.radians(city2.y)
    lon2 = math.radians(city2.x)
    
    lat_dist = lat2 - lat1
    lon_dist = lon2 - lon1
    #a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    w = math.sin(lat_dist / 2)**2
    x = math.cos(lat1)
    y = math.cos(lat2)
    z = math.sin(lon_dist / 2) **2
    a = w + x * y * z
    c = 2 * math.asin(math.sqrt(a))
    return c * 6371
        

class TSP:

    def __init__(self, strategy):
        self.strategy = strategy

    def solve(self, cities):
        return self.strategy.solve(cities)






class Application:

    def __init__(self, root):

        self.root = root

        self.root.title("TSP Solver")
        self.root.geometry("3000x1500")

        self.algorithmChoice = tk.IntVar(value = 1)
        self.coordinateChoice = tk.StringVar(value = "Short_Coords.txt")
        self.loadBackgroundImage()
        self.create_widgets()

        self.totalDistance = 0
        self.runtime = 0

        #self.backgroundGIF()
        






    def run_solver(self):


        algorithmChoice = self.algorithmChoice.get()

        try:



            cities = loadCities(self.coordinateChoice.get())
            #choice = self.algorithmChoice.get()


            cities = loadCities(self.coordinateChoice.get())

            if algorithmChoice == 1:
                solver = TSP(NN())

            elif algorithmChoice == 2:
                solver = TSP(BruteForce())

            elif algorithmChoice == 3:
                solver = TSP(twoOpt())

            elif algorithmChoice == 4:
                solver = TSP(HeldKarp())

            elif algorithmChoice == 5:
                solver = TSP(BranchandBound())
            else:
                messagebox.showerror("Error", "Please select an algorithm.")
                return


            #TIMER
            timeStart = time.perf_counter()
            route = solver.solve(cities)
            runtime = time.perf_counter() - timeStart

            

            #UPDATES DISTANCE AND TIME
            self.distanceLabel.config(text = f"Distance: {self.totalDistance:.2f} km")
            self.runtimeLabel.config(text = f"Runtime: {runtime:.6f} s")

            Plotter(route).drawGraph()

        except Exception as e:
            messagebox.showerror("Error", str(e))



        #UPDATES DISTANCE AND TIMER

        totalDistance = self.distance_calculation(route)
        self.distanceLabel.config(text=f"Distance: {self.totalDistance:.6f} km")

        self.runtimeLabel.config(text = (f"Time: {self.runtime}"))




    #BACKGROUND GIF GRAPHICS
    def backgroundGIF(self):
        print("loading background")
        
        self.GIF = Image.open("EarthRotating.gif")
        self.bgFrames = []
        try:
            while True:

                frame_image = self.GIF.copy().resize((3000, 1500), Image.LANCZOS)
                self.bgFrames.append(ImageTk.PhotoImage(frame_image))
                self.GIF.seek(len(self.bgFrames))

        except EOFError:
            pass

        self.background_label = tk.Label(self.root)
        self.background_label.place(x=0, y=0, relwidth=1, relheight=1)

        #self.animateBackground()




    
    #ANIMATING THE BACKGROUND GIF

    #def animateBackground(self, frame_number=0):
    #    self.background_label.config(image = self.bgFrames[frame_number])
    #    self.root.after(100, self.animateBackground, (frame_number + 1) % len(self.bgFrames))






    def distance_calculation(self, route):
        self.totalDistance = 0

        for i in range(len(route)):
            geographicDistance = geographicDistanceCalc(route[i], route[(i + 1) % len(route)])
            self.totalDistance += geographicDistance


        return self.totalDistance



    def create_widgets(self):
        title = tk.Label(self.root, text = "Travelling Salesman Problem solver", font = ("normal", 50, "bold"))
        title.pack(pady= 20)
        instruction = tk.Label(self.root, text="Choose a TSP algorithm")
        instruction.pack(pady=10, padx = 10)


        sidebar = tk.Frame(self.root)
        sidebar.pack(side="left", fill = "y",padx = 20, pady = 20)

        mapframe = tk.Frame(self.root, bd = 3, relief = "solid")
        mapframe.pack(side = "right", fill = "y", expand = True, padx = 20, pady =10)



        tk.Radiobutton(sidebar, text = "Nearest neighbour", variable = self.algorithmChoice, value = 1).pack(anchor = "w")
        tk.Radiobutton(sidebar, text= "Brute force", variable = self.algorithmChoice, value = 2).pack(anchor = "w")
        tk.Radiobutton(sidebar, text ="Two Opt", variable = self.algorithmChoice, value = 3).pack(anchor = "w")
        tk.Radiobutton(sidebar, text = "Held Karp", variable = self.algorithmChoice, value = 4).pack(anchor = "w")
        tk.Radiobutton(sidebar, text ="Branch and Bound", variable = self.algorithmChoice, value = 5).pack(anchor = "w")



        self.resultsFrame = tk.Frame(self.root, bd = 3, relief = "solid")
        self.resultsFrame.pack(side = "right", fill = "both", padx = 20, pady = 20)

        self.distanceLabel = tk.Label(sidebar, text = (f"Distance: ____ kilometers"), font = ("Arial", 14))
        self.distanceLabel.pack(fill="x", pady=5)

        self.runtimeLabel = tk.Label(sidebar, text = (f"Runtime: ____ seconds "), font = ("Arial", 14))
        self.runtimeLabel.pack(fill="x", pady=5)

        #self.mapLabel = tk.Label(self.resultsFrame, text = ("Map"), font = ("Arial",30))
        #self.mapLabel.pack(anchor = "e", pady = 10)
        


        self.fileLabel = tk.Label(sidebar, textvariable = self.coordinateChoice, wraplength=250)
        self.fileLabel.pack(pady = 5)


   
        tk.Button(sidebar, text = "default coordinates (testing)", command = self.openDefaultCoords, bg = "forest green").pack(fill="x", pady=5)
        tk.Button(sidebar, text = "Choose coordinates", command = self.chooseFile, bg = "forest green").pack(fill="x", pady=5)

        tk.Button(sidebar, text = "SOLVE", command = self.run_solver, bg = "firebrick1").pack(fill = "x", pady = 10)

    def loadBackgroundImage(self):
        #loads the image into a variable
        self.BackgroundImage = Image.open("Earth3.jpg")
        #resizes the image and applies it to tkinter
        self.BackgroundImage = self.BackgroundImage.resize((1900, 1300), Image.Resampling.LANCZOS)
        self.BackgroundImage = ImageTk.PhotoImage(self.BackgroundImage)
        #places it into the background and moulds it into the menu
        self.background_label = tk.Label(self.root, image = self.BackgroundImage)
        self.background_label.place(x = 0, y = 0, relheight = 1, relwidth = 1)

        self.background_label.lower()



    def openDefaultCoords(self):
        self.coordinateChoice.set("Coords.txt")


    def chooseFile(self):
        filename = filedialog.askopenfilename(title = "Select coordinate file", filetypes=[("Text files","*.txt")])
        if len(filename) > 0 :
            self.coordinateChoice.set(filename)




def main():
    root = tk.Tk()
    app = Application(root)
    root.mainloop()

if __name__ == "__main__":
    main()
