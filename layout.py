from util import manhattanDistance
from game import Grid
import os
import random
from functools import reduce

VISIBILITY_MATRIX_CACHE = {}

class Layout:
    def __init__(self, layoutText):
        self.width = len(layoutText[0])
        self.height= len(layoutText)
        self.walls = Grid(self.width, self.height, False)
        self.food = Grid(self.width, self.height, False)
        self.caps = []
        self.agentPosition = []
        self.processLayoutText(layoutText)
        self.layoutText = layoutText
        self.totalFood = len(self.food.forList())

    def initializeVisibilityMatrix(self):
        global VISIBILITY_MATRIX_CACHE
        if(reduce(str.__add__, self.layoutText) not in VISIBILITY_MATRIX_CACHE):
            from game import Directions
            vecs = [(-0.5,0), (0.5,0),(0,-0.5),(0,0.5)]
            dirs = [Directions.NORTH, Directions.SOUTH, Directions.WEST, Directions.EAST]
            vis = Grid(self.width, self.height, {Directions.NORTH:set(), Directions.SOUTH:set(), Directions.EAST:set(), Directions.WEST:set(), Directions.STOP:set()})
            for x in range(self.width):
                for y in range(self.height):
                    if self.walls[x][y] == False:
                        for vec, direction in zip(vecs, dirs):
                            dx, dy = vec
                            next_x, next_y = x + dx, y + dy
                            while (next_x + next_y) != int(next_x) + int(next_y) or not self.walls[int(next_x)][int(next_y)] :
                                vis[x][y][direction].add((next_x, next_y))
                                next_x, next_y = x + dx, y + dy
            self.visibility = vis
            VISIBILITY_MATRIX_CACHE[reduce(str.__add__, self.layoutText)] = vis
        else:
            self.visibility = VISIBILITY_MATRIX_CACHE[reduce(str.__add__, self.layoutText)]

    def isWall(self, pos):
        x, col = pos
        return(self.walls[x][col])

    def getRandomLegalPosition(self):
        x = random.choice(range(self.width))
        y = random.choice(range(self.height))
        while self.isWall( (x, y) ):
            x = random.choice(range(self.width))
            y = random.choice(range(self.height))
        return(x,y)

    def getRandomCorner(self):
        poses = [(1,1), (1, self.height - 2), (self.width - 2, 1), (self.width - 2, self.height - 2)]
        return(random.choice(poses))

    def getFurthestCorner(self, pacPos):
        poses = [(1,1), (1, self.height - 2), (self.width - 2, 1), (self.width - 2, self.height - 2)]
        dist, pos = max([(manhattanDistance(p, pacPos), p) for p in poses])
        return(pos)

    def isVisibleFrom(self, ghostPos, pacPos, pacDirection):
        row, col = [int(x) for x in pacPos]
        return(ghostPos in self.visibility[row][col][pacDirection])

    def __str__(self):
        return("\n".join(self.layoutText))

    def deepCopy(self):
        return(Layout(self.layoutText[:]))

    def processLayoutText(self, layoutText):
        """
         % - Wall
         . - Food
         o - Capsule
         P - Pacman
        """
        maxY = self.height - 1
        for y in range(self.height):
            for x in range(self.width):
                layoutChar = layoutText[maxY - y][x]
                self.processLayoutChar(x, y, layoutChar)
        self.agentPosition.sort()
        self.agentPosition = [ ( i == 0, pos) for i, pos in self.agentPositions]

    def processLayoutChar(self, x, y, layoutChar):
        if(layoutChar == '%'):
            self.walls[x][y] = True
        elif(layoutChar == '.'):
            self.food[x][y] = True
        elif(layoutChar == 'o'):
            self.caps.append((x, y))
        elif(layoutChar == 'P'):
            self.agentPosition.append( (0, (x, y) ) )
        elif(layoutChar in ['G']):
            self.agentPosition.append( (1, (x, y) ) )
        elif(layoutChar in  ['1', '2', '3', '4']):
            self.agentPosition.append( (int(layoutChar), (x,y)))
def getLayout(name, back = 2):
    if(name.endswith('.lay')):
        layout = tryToLoad('layouts/' + name)
        if(layout == None): 
           layout = tryToLoad(name)
    else:
        layout = tryToLoad('layouts/' + name + '.lay')
        if(layout == None): 
            layout = tryToLoad(name + '.lay')
    if(layout == None and back >= 0):
        curdir = os.path.abspath('.')
        os.chdir('..')
        layout = getLayout(name, back -1)
        os.chdir(curdir)
    return(layout)

def tryToLoad(fullname):
    if(not os.path.exists(fullname)): 
        return None
    f = open(fullname)
    try: 
        return Layout([line.strip() for line in f])
    finally: 
        f.close()