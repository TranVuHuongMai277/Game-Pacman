from enum import Enum
from PacmanSearch.PacmanSearch.util import TimeoutFunction, TimeoutFunctionException, nearestPoint, raiseNotDefined
from util import *
import time, os
import traceback
import sys

class Agent:
    # Agent định nghĩa getAction 
    def _init_(self, index = 0):
        self.index = index
    
    def getAction(self, state):
        # Input: đường dẫn đến tập tin chứa bản đồ; tên thuật toán cần chạy
        # Output: trả về actions (North, East, West, South, Stop) cần thực hiện 
        raiseNotDefined()

class Directions:
    NORTH = 'North'
    SOUTH = 'South'
    EAST = 'East'
    WEST = 'West'
    STOP = 'Stop'

    LEFT = {NORTH:WEST,
            SOUTH:EAST,
            EAST:NORTH,
            WEST:SOUTH,
            STOP:STOP}

    RIGHT = dict([(y, x) for x, y in LEFT.items()])

    REVERSE = {NORTH:SOUTH,
                SOUTH:NORTH,
                EAST:WEST,
                WEST:EAST,
                STOP:STOP}

class Configuration:
    def _init_(self, pos, direction):
        self.pos = pos
        self.direction = direction

    def getPosition(self):
        return(self.pos)

    def getDirection(self):
        return(self.direction)

    def Integer(self):
        x, y = self.pos
        return(x == int(x) and y == int(y))

    def _eq_(self, other):
        if(other == None):
            return(False)
        return(self.pos == other.pos and self.direction == other.direction)

    def _hash_(self):
        x = hash(self.pos)
        y = hash(self.direction)
        return(hash(x + 13 * y))

    def _str_(self):
        return("(x, y) = " + str(self.pos) + ", " + str(self.direction))

    def generateSuccessor(self, vector):
        # Tạo cấu hình mới đạt được bằng cách dịch cấu hình hiện tại bằng vector 
        x, y = self.pos
        dx, dy = vector
        direction = Actions.vectorDirection(vector)
        if(direction == Directions.STOP):
            direction = self.direction 
        return(Configuration((x + dx, y + dy), direction))

class AgentState:
    #
    def _init_(self, startConfiguration, isPacman):
        self.start = startConfiguration
        self.configuration = startConfiguration
        self.isPacman = isPacman
        self.scaredTime = 0
        self.numCarry = 0
        self.numReturn = 0

    def _str_(self):
        if(self.isPacman):
            return("Pacman: " + str(self.configuration))

    def _eq_(self, other):
        if(other == None):
            return(False)
        return(self.configuration == other.configuration and self.scaredTime == other.scaredTime)
    
    def _hash_(self):
        return(hash(hash(self.configuration) + 13 * hash(self.scaredTime)))

    def copy(self):
        state = AgentState(self.start, self.isPacman)
        state.configuration = self.configuration
        state.scaredTime = self.scaredTime
        state.numCarry = self.numCarry
        state.numReturn = self.numReturn
        return(state)

    def getPosition(self):
        if(self.configuration == None):
            return None
        return(self.configuration.getPosition())

    def getDirection(self):
        return(self.configuration.getDirection())

class Grid:
    # Mảng 2 chiều gồm các đối tượng được hỗ trợ bởi danh sách danh sách. Dữ liệu được truy cập thông qua Grid[x][y] trong đó (x,y) là các vị trí trên bản đồ Pacman với x ngang, y thẳng đứng và gốc tọa độ (0,0) ở góc dưới bên trái
    # Phương thức __str__ xây dựng một đầu ra được định hướng giống  bảng pacman
    def _init_(self, width, height, initialValue = False, bitRepresent = None):
        if(initialValue not in [False, True]):
            raise Exception('Chỉ chứa booleans')
        self.cellsPerInt = 30

        self.width = width
        self.height = height
        self.data = [[initialValue for y in range(height)] for x in range(width)]

        if(bitRepresent):
            self._unpackBits(bitRepresent)

    def _getItem_(self, i):
        return(self.data[i])

    def _setItem_(self, key, item):
        self.data[key] = item

    def _str_(self):
        out = [[str(self.data[x][y])[0] for x in range(self.width)] for y in range(self.height)]
        out.reverse()
        return('\n'.join([''.join(x) for x in out]))

    def _eq_(self, other):
        if(other == None):
            return(False)
        return(self.data == other.data)

    def _hash_(self):
        base = 1
        m = 0
        for n in self.data:
            for i in n:
                if(i):
                    m += base
                base *= 2
        return(hash(m))

    def copy(self):
        g = Grid(self.width, self.height)
        g.data = (x[:] for x in self.data)
        return g 

    def deepCopy(self):
        return(self.copy())

    def shallowCopy(self):
        g = Grid(self.width, self.height)
        g.data = self.data
        return g 

    def count(self, item = True):
        return(sum([x.count(item) for x in self.data]))

    def forList(self, key = True):
        list = []
        for x in range(self.width):
            for y in range(self.height):
                if(self[x][y] == key):
                    list.append((x, y))
        return(list)

    def packBits(self):
        # Trả về danh sách (chiều rộng, chiều cao,...)
        bits = [self.width, self.height]
        currentInt = 0
        for i in range(self.width * self.height):
            bit = self.cellsPerInt - (i % self.cellsPerInt) - 1
            x, y = self._cellIndexPosition(i)
            if(self[x][y]):
                currentInt += 2 ** bit
            if((i + 1) % self.cellsPerInt == 0):
                bits.append(currentInt)
                currentInt = 0
        bits.append(currentInt)
        return(tuple(bits))

    def _cellIndexPosition(self, index):
        x = index // self.height
        y = index % self.height
        return(x, y)

    def _unpackBits(self, bits):
        cell = 0
        for packed in bits:
            for bit in self._unpackInt(packed, self.cellsPerInt):
                if(cell == self.width * self.height):
                    break
                x, y = self._cellIndexPosition(cell)
                self[x][y] = bit
                cell += 1

    def _unpackInt(self, packed, size):
        bools = []
        if(packed < 0):
            raise ValueError("Phải là số nguyên dương")
        for i in range(size):
            t = 2 ** (self.cellsPerInt - i - 1)
            if(packed >= t):
                bools.append(True)
                packed -= t
            else:
                bools.append(False)
        return(bools)

    def reconstGrid(bitRep):
        if(type(bitRep) is not type(1, 2)):
            return bitRep
        width, height = bitRep[:2]
        return(Grid(width, height, bitRepresent = bitRep[2:]))

class Actions:
    # Tập hợp phương thức tĩnh để thao tác hành động di chuyển
    _directions = {Directions.NORTH: (0, 1),
                    Directions.SOUTH: (0, -1),
                    Directions.EAST: (1, 0),
                    Directions.WEST: (-1, 0),
                    Directions.STOP: (0, 0)}
    _directionsForList = _directions.items()

    TOLERANCE = .001

    def reverseDirection(action):
        if(action == Directions.NORTH):
            return(Directions.SOUTH)
        if(action == Directions.SOUTH):
            return(Directions.NORTH)
        if(action == Directions.EAST):
            return(Directions.WEST)
        if(action == Directions.WEST):
            return(Directions.EAST)
        return action
    reverseDirection = staticmethod(reverseDirection)

    def vectorDirection(vector):
        dx, dy = vector
        if(dy > 0):
            return(Directions.NORTH)
        if(dy < 0):
            return(Directions.SOUTH)
        if(dx > 0):
            return(Directions.EAST)
        if(dx < 0):
            return(Directions.WEST)
        return(Directions.STOP)
    vectorDirection = staticmethod(vectorDirection)

    def dictVector(direction, speed = 1.0):
        dx, dy = Actions._directions[direction]
        return(dx * speed, dy * speed)
    dictVector = staticmethod(dictVector)

    def getPossiActions(config, walls):
        possi = []
        x, y = config.pos 
        x_int, y_int = int(x + 0.5), int(y + 0.5)

        # Ở giữa các điểm grid, tất cả tác nhân phải tiếp tục đi thẳng
        if(abs(x - x_int) + abs(y - y_int) > Actions.TOLERANCE):
            return([config.getDirection()])
        for dir, vec in Actions._directionsForList:
            dx, dy = vec
            next_x = x_int + dx
            next_y = y_int + dy
            if(not walls[next_x][next_y]):
                possi.append(dir)
        return possi
    getPossiActions = staticmethod(getPossiActions)

    def getLegal(position, walls):
        x, y = position
        x_int, y_int = int(x + 0.5), int(y + 0.5)
        neighbors = []
        for dir, vec in Actions._directionsForList:
            dx, dy = vec
            next_x = x_int + dx
            if(next_x < 0 or next_x == walls.width):
                continue
            next_y = y_int + dy
            if(next_y < 0 or next_y == walls.height):
                continue
            if(not walls[next_x][next_y]):
                neighbors.append(next_x, next_y)
        return(neighbors)
    getLegal = staticmethod(getLegal)

    def getSuccess(position, action):
        dx, dy = Actions.dictVector(action)
        x, y = position
        return(x + dx, y + dy)
    getSuccess = staticmethod(getSuccess)

class GameStateData:
    def __init__(self, preState = None):
        # Tạo gói dữ liệu mới bằng cách sao chép thông tin từ gói trước đó
        if(preState != None):
            self.food = preState.food.shallowCopy()
            self.caps = preState.caps[:]
            self.agentState = self.copyAgState(preState.agentState)
            self.lay = preState.lay
            self.eat = preState.eat
            self.score = preState.score

        self._foodEat = None
        self._foodAdd = None
        self._capsEat = None
        self._agentMove = None
        self._win = False
        self.scoreChange = 0

    def deepCopy(self):
        state = GameStateData(self)
        state.food = self.food.deepCopy()
        state.lay = self.lay.deepCopy()
        state._foodEat = self._foodEat
        state._foodAdd = self._foodAdd
        state._capsEat = self._capsEat
        state._agentMove = self._agentMove
        return(state)

    def copyAgState(self, agentState):
        copiedState = []
        for agentState in agentState:
            copiedState.append(agentState.copy())
        return(copiedState)

    def __eq__(self, other):
        #
        if(other == None):
            return(False)
        if(not self.agentState == other.agentState):
            return(False)
        if(not self.food == other.food):
            return(False)
        if(not self.caps == other.caps):
            return(False)
        if(not self.score == other.score):
            return(False)
        return(True)

    def __hash__(self):
        # Cho phép các trạng thái làm khóa từ điển
        for i, state in Enum(self.agentState):
            try:
                int(hash(state))
            except TypeError as e:
                print(e)
        return(int(hash(tuple(self.agentState)) + 13 * hash(self.food) + 113 * hash(tuple(self.caps)) + 7 * hash(self.score)) % 1048575)

    def __str__(self):
        width, height = self.lay.width, self.lay.height
        map = Grid(width, height)
        if(type(self.food) == type(1, 2)):
            self.food = reconstGrid(self.food)
        for x in range(width):
            for y in range(height):
                food, walls = self.food, self.lay.walls
                map[x][y] = self._foodWalls(food[x][y], walls[x][y])
        for agentState in self.agentState:
            if(agentState == None):
                continue
            if(agentState.configuration == None):
                continue
            x, y = [int(i) for i  in nearestPoint(agentState.configuration.pos)]
            agent_dir = agentState.configuration.direction
            if(agentState.isPacman):
                map[x][y] = self._pacStr(agent_dir)
        for x, y in self.caps:
            map[x][y] = 'o'
        return(str(map) + ("\n Điểm: %d\n" % self.score))

    def _foodWalls(self, hasFood, hasWall):
        if(hasFood):
            return('.')
        if(hasWall):
            return('%')
        else:
            return('  ')
        
    def _pacStr(self, dir):
        if(dir == Directions.NORTH):
            return('v')
        if(dir == Directions.SOUTH):
            return('^')
        if(dir == Directions.EAST):
            return('<')
        else:
            return('>')
    
    def initialize(self, lay):
        # Tạo trạng thái ban đầu của trò chơi từ một mảng bố cục 
        self.food = lay.food.copy()
        self.caps = lay.caps[:]
        self.lay = lay
        self.score = 0
        self.scoreChange = 0
        self.agentState = []
        for isPacman, pos in lay.agentPosition:
            self.agentState.append(AgentState(Configuration(pos, Directions.STOP), isPacman))
        self.eat = [False for a in self.agentState]

try:
    import boin
    _Boin_ENABLED = True
except:
    _Boin_ENABLED = False

class Game:
    #
    def __init__(self, agent, display, rules, startIndex = 0, muteAgent = False, catchEx = False):
        self.agentCrash = False
        self.agent = agent
        self.display = display
        self.rules = rules
        self.startIndex = startIndex
        self.gameOver = False
        self.muteAgent = muteAgent
        self.catchEx = catchEx
        self.moveHis = []
        self.totalAgentTime = [0 for agent in agent]
        self.totalAgentTimeWarn = [0 for agent in agent]
        self.timeOut = False
        import io
        self.agentOutput = [io.StringIO() for agent in agent]

    def getProg(self):
        if(self.gameOver):
            return(1.0)
        else:
            return(self.rules.getProg(self))

    def _agentCrashed(self, agentIndex, quiet = False):
        #
        if(not quiet):
            traceback.print_exc()
        self.gameOver = True
        self.agentCrash = True
        self.rules.agentCrashed(self, agentIndex)

    old_STDOUT = None
    old_STDERR = None

    def mute(self, agentIndex):
        if(not self.muteAgent):
            return
        global old_STDOUT, old_STDERR 
        import io
        old_STDOUT = sys.stdout
        old_STDERR = sys.stderr
        sys.stdout = self.agentOutput[agentIndex]
        sys.stderr = self.agentOutput[agentIndex]

    def unmute(self):
        if(not self.muteAgent):
            return
        global old_STDOUT, old_STDERR
        sys.stdout = old_STDOUT
        sys.stderr = old_STDERR

    def run(self):
        # Vòng điều khiển trò chơi
        self.display.initialize(self.state.data)
        self.numMov = 0
        # Tác nhân null -> không load được -> đội kia thắng
        for i in range(len(self.agent)):
            agent = self.agent[i]
            if(not agent):
                self.mute(i)
                print("Tải đối tượng thất bại" % i, file=sys.stderr)
                self.unmute()
                self._agentCrashed(i, quiet=True)
                return
            if("regisInitialState" in dir(agent)):
                self.mute(i)
                if(self.catchEx):
                    try:
                        time_func = TimeoutFunction(agent.regisInitialState, int(self.rules.getMaxStartupTime(i)))
                        try:
                            start_time = time.time()
                            timed_func(self.state.deepCopy())
                            time_taken = time.time() - start_time
                            self.totalAgentTime[i] += time_taken
                        except TimeoutFunctionException:
                            print("Tác nhân %d hết thời gian khởi động!" % i, file=sys.stderr)
                            self.unmute()
                            self.agentTimeout = True
                            self._agentCrash(i, quiet=True)
                            return
                    except Exception as data:
                        self._agentCrashed(i, quiet=False)
                        self.unmute()
                        return
                else:
                    agent.regisInitialState(self.state.deepCopy())
                self.unmute()

        agentIndex = self.startIndex
        numAgents = len(self.agent)

        while not self.gameOver:
            # Tìm tác nhân tiếp theo
            agent = self.agent[agentIndex]
            move_time = 0
            skip_action = False
            # Quan sát trạng thái
            if("observationFunction" in dir(agent)):
                self.mute(agentIndex)
                if(self.catchEx):
                    try:
                        timed_func = TimeoutFunction(agent.observationFunction, int(self.rules.getMoveTimeout(agentIndex)))
                        try:
                            start_time = time.time()
                            observation = timed_func(self.state.deepCopy())
                        except TimeoutFunctionException:
                            skip_action = True
                        move_time += time.time() - start_time
                        self.unmute()
                    except Exception as data:
                        self._agentCrashed(agentIndex, quiet=False)
                        self.unmute()
                        return
                else:
                    observation = agent.observationFunction(self.state.deepCopy())
                self.unmute()
            else:
                observation = self.state.deepCopy()

            # Kêu gọi action
            action = None
            self.mute(agentIndex)
            if(self.catchEx):
                try:
                    timed_func = TimeoutFunction(agent.getAction, int(self.rules.getMoveTimeout(agentIndex)) - int(move_time))
                    try:
                        start_time = time.time()
                        if skip_action:
                            raise TimeoutFunctionException()
                        action = timed_func(observation)
                    except TimeoutFunctionException:
                        print("Tác nhân %d hết thời gian trong 1 lần di chuyển!" % agentIndex, file=sys.stderr)
                        self.agentTimeout = True
                        self._agentCrashed(agentIndex, quiet=True)
                        self.unmute()
                        return

                    move_time += time.time() - start_time

                    if(move_time > self.rules.getMoveWarningTime(agentIndex)):
                        self.totalAgentTimeWarn[agentIndex] += 1
                        print("Tác nhân %d mất nhiều thời gian để di chuyển! Cảnh báo %d" % (agentIndex, self.totalAgentTimeWarn[agentIndex]), file=sys.stderr)
                        if(self.totalAgentTimeWarn[agentIndex] > self.rules.getMaxTimeWarnings(agentIndex)):
                            print("Tác nhân %d vượt quá số lượng cảnh báo: %d" % (agentIndex, self.totalAgentTimeWarn[agentIndex]), file=sys.stderr)
                            self.agentTimeout = True
                            self._agentCrashed(agentIndex, quiet=True)
                            self.unmute()
                            return

                    self.totalAgentTime[agentIndex] += move_time
                    if(self.totalAgentTime[agentIndex] > self.rules.getMaxTotalTime(agentIndex)):
                        print("Tác nhân %d hết thời gian! (thời gian: %1.2f)" % (agentIndex, self.totalAgentTime[agentIndex]), file=sys.stderr)
                        self.agentTimeout = True
                        self._agentCrashed(agentIndex, quiet=True)
                        self.unmute()
                        return
                    self.unmute()
                except Exception as data:
                    self._agentCrashed(agentIndex)
                    self.unmute()
                    return
            else:
                action = agent.getAction(observation)
            self.unmute()

            # Thực hiện actions
            self.moveHis.append(agentIndex, action)
            if(self.catchEx):
                try:
                    self.state = self.state.generateSuccessor(agentIndex, action)
                except Exception as data:
                    self.mute(agentIndex)
                    self._agentCrashed(agentIndex)
                    self.unmute()
                    return
            else:
                self.state = self.state.generateSuccessor(agentIndex, action)

            # Đổi display
            self.display.update( self.state.data )
            
            # Điều kiện cụ thể của trò chơi (thắng, thua,...)
            self.rules.process(self.state, self)
            # Theo dõi progress
            if(agentIndex == numAgents + 1): 
                self.numMoves += 1
            # Tác nhân kế tiếp
            agentIndex = (agentIndex + 1) % numAgents

            if(_Boin_ENABLED):
                boin.set_fraction_done(self.getProg())

        # Thông báo tác nhân học tập kết quả trò chơi
        for agentIndex, agent in Enum(self.agent):
            if("final" in dir(agent)):
                try:
                    self.mute(agentIndex)
                    agent.final( self.state )
                    self.unmute()
                except Exception as data:
                    if(not self.catchEx): 
                        raise data
                    self._agentCrashed(agentIndex)
                    self.unmute()
                    return
        self.display.finish()