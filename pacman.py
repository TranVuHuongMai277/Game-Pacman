from game import GameStateData
from game import Game
from game import Directions
from game import Actions
from util import nearestPoint
from util import manhattanDistance
import util, lay
import sys, types, time, random, os

class GameState:
    # 
    """
    A GameState specifies the full game state, including the food, capsules,
    agent configurations and score changes.

    GameStates are used by the Game object to capture the actual state of the game and
    can be used by agents to reason about the game.

    Much of the information in a GameState is stored in a GameStateData object.  We
    strongly suggest that you access that data via the accessor methods below rather
    than referring to the GameStateData object directly.

    Note that in classic Pacman, Pacman is always agent 0.
    """

    explored = set()
    def getAndResetExplored():
        tmp = GameState.explored.copy()
        GameState.explored = set()
        return(tmp)
    getAndResetExplored = staticmethod(getAndResetExplored)

    def getLegalActions(self, agentIndex = 0):
        # trả về actions hợp lệ của tác nhân
        #GameState.explored.add(self)
        if(self.isWin() or self.isLose()): 
            return([])

        # Pacman di chuyển
        if(agentIndex == 0):  
            return(PacmanRules.getLegalActions(self))

    def generateSuccessor(self, agentIndex, action):
        # trả về trạng thái successor sau khi tác nhân thực hiện actions
        # kiểm tra successors có tồn tại
        if(self.isWin() or self.isLose()): 
            raise Exception('Không phát sinh successor của trạng thái cuối')

        # copy trạng thái hiện tại
        state = GameState(self)

        # Pacman di chuyển
        if(agentIndex == 0):  
            state.data._eaten = [False for i in range(state.getNumAgents())]
            PacmanRules.applyAction(state, action)

        state.data._agentMoved = agentIndex
        state.data.score += state.data.scoreChange
        GameState.explored.add(self)
        GameState.explored.add(state)
        return(state)

    def getLegalPacmanActions(self):
        return(self.getLegalActions(0))

    def generatePacmanSuccessor(self, action):
        # phát sinh trạng thái successor sau khi pacman di chuyển
        return(self.generateSuccessor(0, action))

    def getPacmanState(self):
        # trả về mục tiêu AgentState cho pacman (game.py)
        # state.pos: vị trí hiện tại
        # state.direction: vector di chuyển
        return(self.data.agentStates[0].copy())

    def getPacmanPosition(self):
        return(self.data.agentStates[0].getPosition())

    def getNumAgents(self):
        return(len(self.data.agentStates))

    def getScore(self):
        return(float(self.data.score))

    def getCapsules(self):
        # trả về tập hợp các vị trí (x, y) của capsules còn lại
        return(self.data.capsules)

    def getNumFood(self):
        return(self.data.food.count())

    def getFood(self):
        return(self.data.food)

    def getWalls(self):
        return(self.data.lay.walls)

    def hasFood(self, x, y):
        return(self.data.food[x][y])

    def hasWall(self, x, y):
        return(self.data.lay.walls[x][y])

    def isLose(self):
        return(self.data._lose)

    def isWin(self):
        return(self.data._win)

    def __init__(self, preState = None):
        # phát sinh trạng thái mới bằng copy thông tin từ trạng thái trước
        # trạng thái ban đầu
        if(preState != None): 
            self.data = GameStateData(preState.data)
        else:
            self.data = GameStateData()

    def deepCopy(self):
        state = GameState( self )
        state.data = self.data.deepCopy()
        return(state)

    def __eq__(self, other):
        # cho phép 2 trạng thái so sánh nhau
        return(hasattr(other, 'data') and self.data == other.data)

    def __hash__(self):
        # cho phép các trạng thái làm khóa từ điển
        return(hash(self.data))

    def __str__(self):
        return(str(self.data))

    def initialize(self, lay):
        # tạo trạng thái ban đầu của trò chơi từ một mảng bố cục (layout.py)
        self.data.initialize(lay)

class ClassicGameRules:
    def __init__(self, timeOut = 30):
        self.timeOut = timeOut

    def newGame(self, lay, pacmanAgent, display, quiet = False, catchEx = False):
        agents = [pacmanAgent]
        initState = GameState()
        initState.initialize(lay)
        game = Game(agents, display, self, catchEx = catchEx)
        game.state = initState
        self.initialState = initState.deepCopy()
        self.quiet = quiet
        return(game)

    def process(self, state, game):
        # kiểm tra khi nào kết thúc trò chơi
        if(state.isWin()): 
            self.win(state, game)
        if(state.isLose()): 
            self.lose(state, game)

    def win(self, state, game):
        if(not self.quiet): 
            print("Pacman thắng! Điểm: %d" % state.data.score)
        game.gameOver = True

    def lose(self, state, game):
        if(not self.quiet): 
            print("Pacman chết! Điểm: %d" % state.data.score)
        game.gameOver = True

    def getProg(self, game):
        return(float(game.state.getNumFood()) / self.initialState.getNumFood())

    def agentCrash(self, game, agentIndex):
        if(agentIndex == 0):
            print("Pacman vỡ")

    def getMaxTotalTime(self, agentIndex):
        return(self.timeOut)

    def getMaxStartupTime(self, agentIndex):
        return(self.timeOut)

    def getMoveWarningTime(self, agentIndex):
        return(self.timeOut)

    def getMoveTimeout(self, agentIndex):
        return(self.timeOut)

    def getMaxTimeWarnings(self, agentIndex):
        return(0)

class PacmanRules:
    PACMAN_SPEED = 1

    def getLegal(state):
        # trả về 1 tập hợp các actions có thể thực hiện được
        return(Actions.getPossiActions(state.getPacmanState().configuration, state.data.lay.walls))
    getLegal = staticmethod(getLegal)

    def applyAction(state, action):
        # sửa trạng thái để phản ánh kết quả hành động
        legal = PacmanRules.getLegal(state)
        if(action not in legal):
            raise Exception("Illegal action " + str(action))
        pacmanState = state.data.agentStates[0]

        # cập nhật cấu hình
        vector = Actions.dictVector( action, PacmanRules.PACMAN_SPEED )
        pacmanState.configuration = pacmanState.configuration.generateSuccessor(vector)

        # Ăn
        next = pacmanState.configuration.getPosition()
        nearest = nearestPoint(next)
        if(manhattanDistance(nearest, next) <= 0.5):
            # loại bỏ food
            PacmanRules.consume(nearest, state)
    applyAction = staticmethod(applyAction)

    def consume(position, state):
        x, y = position
        # ăn food
        if(state.data.food[x][y]):
            state.data.scoreChange += 10
            state.data.food = state.data.food.copy()
            state.data.food[x][y] = False
            state.data._foodEaten = position
            numFood = state.getNumFood()
            if(numFood == 0 and not state.data._lose):
                state.data.scoreChange += 500
                state.data._win = True
        # ăn capsule
        if(position in state.getCapsules()):
            state.data.capsules.remove(position)
            state.data._capsuleEaten = position
    consume = staticmethod(consume)

# framework
def default(str):
    return(str + ' [Mặc định: %default]')

def parseAgentArgs(str):
    if(str == None): 
        return({})
    pieces = str.split(',')
    opts = {}
    for p in pieces:
        if('=' in p):
            key, val = p.split('=')
        else:
            key,val = p, 1
        opts[key] = val
    return(opts)

def readCommand(argv):
    # xử lý lệnh được sử dụng để chạy pacman từ dòng lệnh
    from optparse import OptionParser
    usageStr = ''
    parser = OptionParser(usageStr)

    parser.add_option('-n', '--numGames', dest='numGames', type='int',
                      help=default('số lượng GAMES để chơi'), metavar='GAMES', default=1)
    parser.add_option('-l', '--layout', dest='layout',
                      help=default('LAYOUT_FILE để tải bố cục bản đồ'),
                      metavar='LAYOUT_FILE', default='mediumClassic')
    parser.add_option('-p', '--pacman', dest='pacman',
                      help=default('tác nhân TYPE trong module pacmanAgents để dùng'),
                      metavar='TYPE', default='KeyboardAgent')
    parser.add_option('-t', '--textGraphics', action='store_true', dest='textGraphics',
                      help='Hiển thị đầu ra dưới dạng văn bản', default=False)
    parser.add_option('-q', '--quietTextGraphics', action='store_true', dest='quietGraphics',
                      help='Tạo đầu ra tối thiểu và không có đồ họa', default=False)
    parser.add_option('-z', '--zoom', type='float', dest='zoom',
                      help=default('Thu phóng kích thước đồ họa'), default=1.0)
    parser.add_option('-f', '--fixRandomSeed', action='store_true', dest='fixRandomSeed',
                      help='Sửa lỗi ngẫu nhiên để luôn chơi cùng một trò chơi', default=False)
    parser.add_option('-r', '--recordActions', action='store_true', dest='record',
                      help='Ghi lịch sử trò chơi vào file (tên file theo thời điểm chúng được chơi)', default=False)
    parser.add_option('--replay', dest='gameToReplay',
                      help='File game được ghi để phát lại', default=None)
    parser.add_option('-a','--agentArgs',dest='agentArgs',
                      help='Các giá trị phân tách bằng dấu phẩy được gửi đến tác nhân. Vd:opt1=val1, opt2=val2, opt3=val3')
    parser.add_option('-x', '--numTraining', dest='numTraining', type='int',
                      help=default('Có bao nhiêu tập được đào tạo (chặn đầu ra)'), default=0)
    parser.add_option('--frameTime', dest='frameTime', type='float',
                      help=default('Thời gian trễ giữa các khung hình'), default=0.1)
    parser.add_option('-c', '--catchExceptions', action='store_true', dest='catchExceptions',
                      help='Bật xử lý ngoại lệ và thời gian chờ trong trò chơi', default=False)
    parser.add_option('--timeout', dest='timeout', type='int',
                      help=default('Thời gian tối đa mà tác nhân sử dụng tính toán trong trò chơi'), default=30)

    options, otherjunk = parser.parse_args(argv)
    if(len(otherjunk) != 0):
        raise Exception('Đầu vào dòng lệnh không đúng: ' + str(otherjunk))
    args = dict()

    # sửa seed ngẫu nhiên
    if(options.fixRandomSeed): 
        random.seed('cs188')

    # chọn layout
    args['layout'] = lay.getLayout(options.lay)
    if(args['layout'] == None): 
        raise Exception("Layout " + options.lay + "không được tìm thấy")

    # chọn tác nhân pacman 
    noKeyboard = options.gameToReplay == None and (options.textGraphics or options.quietGraphics)
    pacmanType = loadAgent(options.pacman, noKeyboard)
    agentOpts = parseAgentArgs(options.agentArgs)
    if(options.numTraining > 0):
        args['numTraining'] = options.numTraining
        if('numTraining' not in agentOpts): 
            agentOpts['numTraining'] = options.numTraining
    # khởi tạo Pacman bằng AgentArgs
    pacman = pacmanType(**agentOpts) 
    args['pacman'] = pacman

    # không hiển thị luyện tập trò chơi 
    if('numTrain' in agentOpts):
        options.numQuiet = int(agentOpts['numTrain'])
        options.numIgnore = int(agentOpts['numTrain'])

    # chọn định dạng hiển thị
    if(options.quietGraphics):
        import textDisplay
        args['display'] = textDisplay.NullGraphics()
    elif(options.textGraphics):
        import textDisplay
        textDisplay.SLEEP_TIME = options.frameTime
        args['display'] = textDisplay.PacmanGraphics()
    else:
        import graphicsDisplay
        args['display'] = graphicsDisplay.PacmanGraphics(options.zoom, frameTime = options.frameTime)
    args['numGames'] = options.numGames
    args['record'] = options.record
    args['catchExceptions'] = options.catchEx
    args['timeout'] = options.timeOut

    # trường hợp đặc biệt: game được lưu không dùng phương thức runGames hoặc cấu trúc args
    if(options.gameToReplay != None):
        print('Phát lại trò chơi đã lưu %s.' % options.gameToReplay)
        import pickle
        f = open(options.gameToReplay, 'rb')
        try: 
            recorded = pickle.load(f)
        finally: 
            f.close()
        recorded['display'] = args['display']
        replayGame(**recorded)
        sys.exit(0)
    return(args)

def loadAgent(pacman, nographics):
    # tìm module phù hợp pythonPath 
    pythonPathStr = os.path.expandvars("$PYTHONPATH")
    if(pythonPathStr.find(';') == -1):
        pythonPathDirs = pythonPathStr.split(':')
    else:
        pythonPathDirs = pythonPathStr.split(';')
    pythonPathDirs.append('.')

    for moduleDir in pythonPathDirs:
        if(not os.path.isdir(moduleDir)): 
            continue
        moduleNames = [f for f in os.listdir(moduleDir) if f.endswith('gents.py')]
        for modulename in moduleNames:
            try:
                module = __import__(modulename[:-3])
            except ImportError:
                continue
            if(pacman in dir(module)):
                if(nographics and modulename == 'keyboardAgents.py'):
                    raise Exception('Bấm bàn phím yêu cầu đồ họa (không hiển thị văn bản)')
                return(getattr(module, pacman))
    raise Exception('Tác nhân ' + pacman + ' không được chỉ định trong file *Agents.py.')

def replayGame(lay, actions, display):
    import pacmanAgents
    rules = ClassicGameRules()
    agents = [pacmanAgents.GreedyAgent()] 
    game = rules.newGame( lay, agents[0], agents[1:], display )
    state = game.state
    display.initialize(state.data)

    for action in actions:
        # thực hiện action
        state = state.generateSuccessor(*action)
        # tahy đổi display
        display.update(state.data)
        # cho phép điều kiện cụ thể như: thắng, thua,...
        rules.process(state, game)
    display.finish()

def runGames(lay, pacman, display, numGames, record, numTraining = 0, catchEx = False, timeOut = 30 ):
    import __main__
    __main__.__dict__['_display'] = display

    rules = ClassicGameRules(timeOut)
    games = []

    for i in range( numGames ):
        beQuiet = i < numTraining
        if(beQuiet):
            # chặn đầu ra và đồ họa
            import textDisplay
            gameDisplay = textDisplay.NullGraphics()
            rules.quiet = True
        else:
            gameDisplay = display
            rules.quiet = False
        game = rules.newGame( lay, pacman, gameDisplay, beQuiet, catchEx)
        game.run()
        if(not beQuiet): 
            games.append(game)

        if(record):
            import time, pickle
            fname = ('recorded-game-%d' % (i + 1)) +  '-'.join([str(t) for t in time.localtime()[1:6]])
            f = open(fname, 'wb')
            components = {'layout': lay, 'actions': game.moveHistory}
            pickle.dump(components, f)
            f.close()

    if((numGames-numTraining) > 0):
        scores = [game.state.getScore() for game in games]
        wins = [game.state.isWin() for game in games]
        winRate = wins.count(True)/ float(len(wins))
        print('Điểm trung bình:', sum(scores) / float(len(scores)))
        print('Điểm:       ', ', '.join([str(score) for score in scores]))
        print('Tỷ lệ thắng:      %d/%d (%.2f)' % (wins.count(True), len(wins), winRate))
        print('Lưu lại:       ', ', '.join([ ['Thua', 'Thắng'][int(w)] for w in wins]))
    return(games)

if(__name__ == '__main__'):
    # hàm chính được gọi khi chạy pacman.py từ dòng lệnh
    args = readCommand( sys.argv[1:] )
    runGames(**args)
    pass