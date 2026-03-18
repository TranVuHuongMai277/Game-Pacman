# search.py
# thực hiện thuật toán tìm kiếm được gọi bởi tác nhân Pacman (searchAgents.py)

import util

class SearchProblem:
    #  phác thảo cấu trúc của vấn đề tìm kiếm
    def getStartState(self):
        # tìm kiếm trạng thái (state)
        # trả về trạng thái ban đầu của vấn đề tìm kiếm
        util.raiseNotDefined()

    def isGoalState(self, state):
        # tìm kiếm trạng thái (state)
        # True khi và chỉ khi trạng thái mục tiêu hợp lệ
        util.raiseNotDefined()

    def getSuccessors(self, state):
        # tìm kiếm trạng thái (state)
        # Ví dụ trạng thái có sẵn, nó sẽ trả về 3 thành phần (successor, action, stepCost)
        # successor là vị trí của trạng thái hiện tại
        # action là hành động cần thực hiện để đến vị trí đó
        # stepCost là tổng các bước triển khai đến successor
        util.raiseNotDefined()

    def getCostOfActions(self, actions):
        # tập hợp các actions (actions)
        # phương thức trả về tổng các bước của từng chuỗi hành động riêng (actions)
        util.raiseNotDefined()


def tinyMazeSearch(problem):
    # trả về chuỗi các bước để giải tinyMaze
    from game import Directions
    s = Directions.SOUTH
    w = Directions.WEST
    return([s, s, w, s, w, w, s, w])

def uniformCostSearch(problem):
    from util import PriorityQueue

    open_list = PriorityQueue()
    visited_list = []
    path = []
    priority = 0    
    start_position = problem.getStartState()

    # đẩy vị trí đầu vào PriorityQueue
    open_list.push((start_position, path), priority)

    while not open_list.isEmpty():
        current_node = open_list.pop()
        position = current_node[0]
        path = current_node[1]

        if(position not in visited_list):
            visited_list.append(position)

        # trả về đường đi cuối cùng nếu vị trí hiện tại đến mục tiêu
        if(problem.isGoalState(position)):
            return(path)

        # nhận successors của nút hiện tại
        successors = problem.getSuccessors(position)

        # định nghĩa hàm để ưu tiên nút có tồn tại trong open_list 
        def getPriorityOfNode(priority_queue, node):
            for item in priority_queue.heap:
                if(item[2][0] == node):
                    return(problem.getCostOfActions(item[2][1]))

        # đẩy successors của nút hiện tại vào PriorityQueue nếu nó không trong visited_list hoặc open_list
        for item in successors:
            if(item[0] not in visited_list and (item[0] not in (node[2][0] for node in open_list.heap))):
                new_path = path + [item[1]]
                new_priority = problem.getCostOfActions(new_path)
                open_list.push((item[0], new_path), new_priority)

            # nếu successor có sẵn trong open_list, kiểm tra sự ưu tiên
            elif(item[0] not in visited_list and (item[0] in (node[2][0] for node in open_list.heap))):
                old_priority = getPriorityOfNode(open_list, item[0])
                new_priority = problem.getCostOfActions(new_path)

                # cập nhật giá trị ưu tiên của successor nếu giá trị ưu tiên mới nhỏ hơn giá trị cũ 
                if(old_priority > new_priority):
                    new_path = path + [item[1]]
                    open_list.update((item[0], new_path), new_priority)
    util.raiseNotDefined()


def nullHeuristic(state, problem = None):
    # hàm Heuristic ước lượng giá trị của vị trí hiện tại đến mục tiêu gần nhất trong điều kiện searchProblem
    return(0)


def aStarSearch(problem, heuristic = nullHeuristic):
    from util import PriorityQueue

    open_list = PriorityQueue()
    visited_list = []
    path = []
    priority = 0    
    start_position = problem.getStartState()

    # đẩy vị trí đầu vào PriorityQueue.
    open_list.push((start_position, path), priority)

    while not open_list.isEmpty():
        current_node = open_list.pop()
        position = current_node[0]
        path = current_node[1]

        # trả về đường đi cuối cùng nếu vị trí hiện tại đến mục tiêu
        if(problem.isGoalState(position)):
            return(path)

        if position not in visited_list:
            visited_list.append(position)

            # nhận successors của nút hiện tại
            successors = problem.getSuccessors(position)

            # đẩy successors của vị trí hiện tại vào PriorityQueue nếu nó chưa đi qua
            for item in successors:
                if(item[0] not in visited_list):
                    new_position = item[0]
                    new_path = path + [item[1]]

                    # cập nhật giá trị ưu tiên của successor bằng hàm f(n)
                    # g(n): giá trị hiện tại từ trạng thái ban đầu đến vị trí hiện tại
                    g = problem.getCostOfActions(new_path)

                    # h(n): ước lượng giá trị thấp nhất từ vị trí hiện tại đến trạng thái mục tiêu
                    h = heuristic(new_position, problem)

                    # f(n): ước lượng giá trị thấp nhất của hướng đi giải quyết từ trạng thái ban đầu đến trạng thái mục tiêu có đi qua vị trí hiện tại
                    f = g + h

                    new_priority = f
                    open_list.push((new_position, new_path), new_priority)
    util.raiseNotDefined()

astar = aStarSearch
ucs = uniformCostSearch