import pygame
from copy import deepcopy
import datetime  # datetime模块用于操作时间
import random  # random模块用于生成随机数

from math import log, sqrt  # math数学计算库导入对数函数log，开方函数sqrt
from time import time  # 时间模块用于时间的设置


# 背景音乐
# pygame.mixer.music.load('BGM.wav')
# pygame.mixer.music.set_volume(0.5)
# pygame.mixer.music.play(-1, 0.0)

# win = pygame.mixer.Sound('win.wav')
# lose = pygame.mixer.Sound('lose.wav')
# down = pygame.mixer.Sound('down.wav')


class Reversi:
    def __init__(self):
        self.board = [['.' for i in range(8)] for j in range(8)]
        self.board[3][3] = 'O'
        self.board[4][4] = 'O'
        self.board[3][4] = 'X'
        self.board[4][3] = 'X'
        self._tips_cache = {}
        self._board_hash = ''

    def _isOnBoard(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def _compute_board_hash(self):
        """计算棋盘状态的简单哈希，用于检测棋盘是否变化"""
        return str(self.board)

    def _invalidate_cache(self):
        """棋盘变化时使缓存失效"""
        self._tips_cache = {}

    def reset(self):
        self.board = [['.' for i in range(8)] for j in range(8)]
        self.board[3][3] = 'O'
        self.board[4][4] = 'O'
        self.board[3][4] = 'X'
        self.board[4][3] = 'X'
        self._tips_cache = {}
        self._board_hash = ''

    def isValidMove(self, tile, r, c):
        r = int(r)
        c = int(c)
        if not self._isOnBoard(r, c) or self.board[r][c] != '.':
            return False
        otherTile = 'O' if tile == 'X' else 'X'  # 对手棋子
        # 翻面列表
        tilesToFlip = []
        for rd, cd in SEARCH_DIRECTIONS:
            # 对周围每个位置搜索
            rm, cm = r, c
            rm += rd
            cm += cd
            # 搜索目标在棋盘范围且是对方棋子
            while self._isOnBoard(rm, cm) and self.board[rm][cm] == otherTile:
                # 再往这个方向走一各
                rm += rd
                cm += cd
                # 如果还在棋盘内并且是自己的棋子
                if self._isOnBoard(rm, cm) and self.board[rm][cm] == tile:
                    # 意味着这是个有效点，两点之间的所有棋子翻面
                    while True:
                        rm -= rd
                        cm -= cd
                        if r == rm and c == cm:
                            break
                        # 该翻面目标点加入列表
                        tilesToFlip.append([rm, cm])
        if len(tilesToFlip) == 0:
            return False
        return tilesToFlip

    def getTips(self, tile):
        # 检查缓存
        cache_key = tile
        if cache_key in self._tips_cache:
            return self._tips_cache[cache_key]

        # 重新计算
        tips = []
        for r in range(8):
            for c in range(8):
                hasTip = self.isValidMove(tile, r, c)
                if hasTip:
                    tips.append((r, c))
        # 更新缓存
        self._tips_cache[cache_key] = tips
        return tips

    def has_free_area(self):
        """检查是否还有可走的位置（使用缓存）"""
        return len(self.getTips('X')) > 0 and len(self.getTips('O')) > 0

    # 走动
    def makeMove(self, r, c, tile):
        tilesToFlip = self.isValidMove(tile, r, c)
        # 移动后使缓存失效
        self._invalidate_cache()
        if not tilesToFlip:
            return False
        self.board[r][c] = tile
        for i, j in tilesToFlip:
            self.board[i][j] = tile
        return tilesToFlip

    # 获取数量
    def getScroe(self):
        play1 = 0
        play2 = 0
        for i in range(8):
            for j in range(8):
                if self.board[i][j] == 'X':
                    play1 += 1
                elif self.board[i][j] == 'O':
                    play2 += 1
        return {'X': play1, 'O': play2}

    def get_winner(self):
        """
        判断黑棋和白旗的输赢，通过棋子的个数进行判断
        :return: 0-黑棋赢，1-白旗赢，2-表示平局，黑棋个数和白旗个数相等
        """

        # 定义黑白棋子初始的个数
        black_count, white_count = 0, 0
        for i in range(8):
            for j in range(8):
                # 统计黑棋棋子的个数
                if self.board[i][j] == 'X':
                    black_count += 1
                # 统计白旗棋子的个数
                if self.board[i][j] == 'O':
                    white_count += 1
        if black_count > white_count:
            # 黑棋胜
            return 0, black_count - white_count
        elif black_count < white_count:
            # 白棋胜
            return 1, white_count - black_count
        elif black_count == white_count:
            # 表示平局，黑棋个数和白旗个数相等
            return 2, 0


class SilentGame(object):
    ''' 重构游戏类，模拟下棋过程中，不实时打印棋盘  '''

    def __init__(self, black_player, white_player, reversi, current_player=None):
        self.reversi = reversi  # 棋盘
        # 定义棋盘上当前下棋棋手，先默认是 None
        self.current_player = current_player
        self.black_player = black_player  # 黑棋一方
        self.white_player = white_player  # 白棋一方
        self.black_player.color = "X"
        self.white_player.color = "O"

    def switch_player(self, black_player, white_player):
        """
        游戏过程中切换玩家
        :param black_player: 黑棋
        :param white_player: 白棋
        :return: 当前玩家
        """
        # 如果当前玩家是 None 或者 白棋一方 white_player，则返回 黑棋一方 black_player;
        if self.current_player is None:
            return black_player
        else:
            # 如果当前玩家是黑棋一方 black_player 则返回 白棋一方 white_player
            if self.current_player == self.black_player:
                return white_player
            else:
                return black_player

    def run(self):
        """
        运行游戏
        :return:
        """
        # 定义统计双方下棋时间
        total_time = {"X": 0, "O": 0}
        # 定义双方每一步下棋时间
        step_time = {"X": 0, "O": 0}
        # 初始化胜负结果和棋子差
        winner = None
        diff = -1
        # 游戏开始
        while True:
            # 切换当前玩家,如果当前玩家是 None 或者白棋 white_player，则返回黑棋 black_player;
            #  否则返回 white_player。
            self.current_player = self.switch_player(self.black_player, self.white_player)
            start_time = datetime.datetime.now()
            # 当前玩家对棋盘进行思考后，得到落子位置
            # 判断当前下棋方
            color = "X" if self.current_player == self.black_player else "O"
            # 获取当前下棋方合法落子位置
            legal_actions = list(self.reversi.getTips(color))
            if len(legal_actions) == 0:
                # 判断游戏是否结束
                if self.game_over():
                    # 游戏结束，双方都没有合法位置
                    winner, diff = self.reversi.get_winner()  # 得到赢家 0,1,2
                    break
                else:
                    # 另一方有合法位置,切换下棋方
                    continue

            action = self.current_player.get_move(self.reversi)

            if action is None:
                continue
            else:
                success = self.reversi.makeMove(action[0], action[1], color)
                if self.game_over():
                    winner, diff = self.reversi.get_winner()  # 得到赢家 0,1,2
                    break

        return winner, diff

    def game_over(self):
        """
        判断游戏是否结束
        :return: True/False 游戏结束/游戏没有结束
        """

        # 根据当前棋盘，判断棋局是否终止
        # 如果当前选手没有合法下棋的位子，则切换选手；如果另外一个选手也没有合法的下棋位置，则比赛停止。
        b_list = list(self.reversi.getTips('X'))
        w_list = list(self.reversi.getTips('O'))

        is_over = len(b_list) == 0 and len(w_list) == 0  # 返回值 True/False

        return is_over


def oppo(color):
    """
    交换棋手
    :return: 切换下一步落子棋手
    """

    if color == 'X':
        return 'O'
    return 'X'


class TreeNode():
    """
    蒙特卡洛树节点
    """

    def __init__(self, parent, color):
        self.parent = parent
        self.w = 0
        self.n = 0
        self.color = color
        self.child = dict()


class RoxannePlayer(object):
    ''' Roxanne 策略 详见 《Analysis of Monte Carlo Techniques in Othello》 '''
    ''' 提出者：Canosa, R. Roxanne canosa homepage. https://www.cs.rit.edu/~rlc/ '''

    def __init__(self, color):
        """
        Roxanne策略初始化
        :param roxanne_table: 从上到下依次按落子优先级排序
        :param color: 执棋方
        """

        self.roxanne_table = [
            [(0, 0), (0, 7), (7, 0), (7, 7)],
            [(2, 2), (2, 5), (5, 2), (5, 5)],
            [(3, 2), (3, 5), (4, 2), (4, 5), (2, 3), (2, 4), (5, 3), (5, 4)],
            [(2, 0), (2, 7), (5, 0), (5, 7), (0, 2), (0, 5), (7, 2), (7, 5)],
            [(3, 0), (3, 7), (4, 0), (4, 7), (0, 3), (0, 4), (7, 3), (7, 4)],
            [(2, 1), (2, 6), (5, 1), (5, 6), (1, 2), (1, 5), (6, 2), (6, 5)],
            [(3, 1), (3, 6), (4, 1), (4, 6), (1, 3), (1, 4), (6, 3), (6, 4)],
            [(1, 1), (1, 6), (6, 1), (6, 6)],
            [(1, 0), (1, 7), (6, 0), (6, 7), (0, 1), (0, 6), (7, 1), (7, 6)]
        ]
        self.color = color

    def roxanne_select(self, reversi):
        """
        采用Roxanne 策略选择落子策略
        :return: 落子策略
        """

        action_list = list(reversi.getTips(self.color))
        if len(action_list) == 0:
            return None
        else:
            for move_list in self.roxanne_table:
                random.shuffle(move_list)
                for move in move_list:
                    if move in action_list:
                        return move

    def get_move(self, board):
        """
        采用Roxanne 策略进行搜索
        :return: 落子
        """

        if self.color == 'X':
            player_name = '黑棋'
        else:
            player_name = '白棋'
        # print("请等一会，对方 {}-{} 正在思考中...".format(player_name, self.color))
        action = self.roxanne_select(board)
        return action


class AIPlayer(object):
    ''' 蒙特卡罗树搜索智能算法 '''

    def __init__(self, color, time_limit=2):
        """
        蒙特卡洛树搜索策略初始化
        :param color: 执棋方
        :param time_limit: 蒙特卡洛树搜索每步的搜索时间步长
        :param tick:记录开始搜索的时间
        :param sim_black, sim_white: 采用Roxanne策略代替随机策略搜索
        """

        self.time_limit = time_limit
        self.tick = 0
        self.sim_black = RoxannePlayer('X')
        self.sim_white = RoxannePlayer('O')
        self.color = color

    def mcts(self, reversi):
        """
        蒙特卡洛树搜索，在时间限制范围内，拓展节点搜索结果
        :return: 选择最佳拓展
        """

        root = TreeNode(None, self.color)
        while time() - self.tick < self.time_limit - 1:
            sim_board = deepcopy(reversi)
            choice = self.select(root, sim_board)
            self.expand(choice, sim_board)
            winner, diff = self.simulate(choice, sim_board)
            back_score = [1, 0, 0.5][winner]
            if choice.color == 'X':
                back_score = 1 - back_score
            self.back_prop(choice, back_score)

        best_n = -1
        best_move = None
        for k in root.child.keys():
            if root.child[k].n > best_n:
                best_n = root.child[k].n
                best_move = k
        print("AI选择落子：", best_move)
        return best_move

    def select(self, node, reversi):
        """
        蒙特卡洛树搜索，节点选择
        :return: 搜索树向下递归选择子节点
        """

        if len(node.child) == 0:
            return node
        else:
            best_score = -1
            best_move = None
            N = 0
            current_node = node
            while current_node is not None:
                N += current_node.n
                current_node = current_node.parent
            for k in node.child.keys():
                if node.child[k].n == 0:
                    best_move = k
                    break
                else:
                    '''作业任务1:补充实现UCB算法'''
                    w = node.child[k].w
                    n = node.child[k].n
                    ucb_point = w / n + 1.414 * sqrt(log(N) / n)
                    if best_score < ucb_point:
                        best_score = ucb_point
                        best_move = k

        reversi.makeMove(best_move[0], best_move[1], node.color)
        return self.select(node.child[best_move], reversi)

    def expand(self, node, reversi):
        """
        蒙特卡洛树搜索，节点扩展
        """
        tips = reversi.getTips(node.color)
        for move in tips:
            node.child[move] = TreeNode(node, oppo(node.color))

    def simulate(self, node, reversi):
        """
        蒙特卡洛树搜索，采用Roxanne策略代替随机策略搜索，模拟扩展搜索树
        """

        if node.color == 'O':
            current_player = self.sim_black
        else:
            current_player = self.sim_white

        '''作业任务2（选做）:替换SilentGame中的模拟策略'''
        sim_game = SilentGame(self.sim_black, self.sim_white, deepcopy(reversi), current_player)

        return sim_game.run()

    def back_prop(self, node, score):
        """
        蒙特卡洛树搜索，反向传播，回溯更新模拟路径中的节点奖励
        """

        node.n += 1
        node.w += score
        if node.parent is not None:
            self.back_prop(node.parent, 1 - score)

    def get_move(self, reversi):
        """
        蒙特卡洛树搜索
        :return: 采取最佳拓展落子策略
        """

        self.tick = time()
        if self.color == 'X':
            player_name = '黑棋'
        else:
            player_name = '白棋'
        action = self.mcts(reversi)
        return action


# 定义颜色
BLACK = (77, 51, 0)
WHITE = (204, 136, 0)
RED = (255, 200, 0)
WIN_COLOR = (175, 175, 0)
LOSE_COLOR = (0, 102, 255)
TIP_COLOR = (255, 0, 255)


def show_text_center(text, color=WIN_COLOR, bias=(0, 0)):
    # 字体
    font = pygame.font.SysFont('simhei', WIDTH + 5)
    # 创建文字表面
    text = font.render(text, True, color)
    # 获取文字矩形
    text_rect = text.get_rect()
    # 将矩形居中于屏幕
    text_rect.center = (screen.get_width() // 2 + (bias[1]), screen.get_height() // 2 + (bias[0]))
    # 绘制文字
    screen.blit(text, text_rect)  # 创建文字表面


# 搜索方向
SEARCH_DIRECTIONS = [
    [-1, -1],
    [0, -1],
    [1, -1],
    [-1, 0],
    [1, 0],
    [-1, 1],
    [0, 1],
    [1, 1]
]

# 格子数
nRow = 8
nCol = 8

# 单元格之间的空白
MARGIN = 5

# 网格的宽高
WIDTH = 60
HEIGHT = 60

# 设置屏幕高度和宽度
WINDOW_SIZE = [(MARGIN + WIDTH) * nCol + MARGIN,
               (MARGIN + HEIGHT) * nRow + MARGIN + 60]

done = False
gameLock = False
pygame.display.set_caption("黑白棋")
current = 'X'
canChange = False

if __name__ == '__main__':
    # 初始化pygame
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    # 初始化游戏类
    reversi = Reversi()
    # 初始化AI类
    player = AIPlayer('O')
    # 屏幕更新
    clock = pygame.time.Clock()
    # 设置背景
    screen.fill(BLACK)

    while not done:
        # 用户走
        if current == 'X':
            for event in pygame.event.get():  # 用户触发事件
                if event.type == pygame.QUIT:  # 点击关闭
                    done = True  # 结束标记，退出循环
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if gameLock:
                        screen.fill(BLACK)
                        reversi.reset()
                        player = AIPlayer('O')
                        gameLock = False
                    else:
                        # 单击鼠标，获取位置
                        pos = pygame.mouse.get_pos()
                        # 换算网格坐标
                        column = pos[0] // (WIDTH + MARGIN)
                        row = pos[1] // (HEIGHT + MARGIN)
                        # 设置位置为1
                        print("点击", row, column)
                        move = (row, column)
                        if reversi.isValidMove(current, move[0], move[1]):
                            reversi.makeMove(move[0], move[1], current)
                            canChange = True
        if not gameLock:
            # 电脑走
            if current == 'O':
                # 获取可以走的点
                action = player.get_move(deepcopy(reversi))
                if reversi.isValidMove(current, action[0], action[1]):
                    reversi.makeMove(action[0], action[1], current)
                    canChange = True
            # 字体
            font = pygame.font.SysFont('simhei', WIDTH + 5)
            if current == 'X' and not canChange:
                userTips = reversi.getTips('X')
            else:
                userTips = []
            # 画网格
            hasFreeArea = reversi.has_free_area()
            for row in range(nRow):
                for column in range(nCol):
                    if (row, column) in userTips:
                        color = RED
                    else:
                        color = WHITE

                    pygame.draw.rect(screen,
                                     color,
                                     [(MARGIN + WIDTH) * column + MARGIN,
                                      (MARGIN + HEIGHT) * row + MARGIN,
                                      WIDTH,
                                      HEIGHT])

                    if reversi.board[row][column] == 'X':
                        color = (0, 0, 0)
                        pygame.draw.circle(screen, color, [(MARGIN + WIDTH) * column + MARGIN + int(WIDTH / 2),
                                                           (MARGIN + HEIGHT) * row + MARGIN + int(HEIGHT / 2)],
                                           int(HEIGHT / 2))
                    elif reversi.board[row][column] == 'O':
                        color = (255, 255, 255)
                        pygame.draw.circle(screen, color, [(MARGIN + WIDTH) * column + MARGIN + int(WIDTH / 2),
                                                           (MARGIN + HEIGHT) * row + MARGIN + int(HEIGHT / 2)],
                                           int(HEIGHT / 2))
            pygame.draw.rect(screen,
                             (154, 205, 154),
                             [0, WINDOW_SIZE[1] - 60,
                              (MARGIN + WIDTH) * nCol + MARGIN, 60])
            pygame.draw.circle(screen, (0, 0, 0), [0 + int(HEIGHT / 2),
                                                   WINDOW_SIZE[1] - 30], int(HEIGHT / 3))
            pygame.draw.circle(screen, (255, 255, 255), [int(WINDOW_SIZE[1] / 2),
                                                         WINDOW_SIZE[1] - 30], int(HEIGHT / 3))
            score = reversi.getScroe()
            text = font.render(':{}'.format(score['X']), True, (0, 0, 0))
            screen.blit(text, (0 + int(HEIGHT / 2) * 2, WINDOW_SIZE[1] - 50))
            text = font.render(':{}'.format(score['O']), True, (0, 0, 0))
            screen.blit(text, (int(WINDOW_SIZE[1] / 2) +
                               int(HEIGHT / 2), WINDOW_SIZE[1] - 50))

            # 改变下一次移动
            if canChange:
                current = 'X' if current == 'O' else 'O'
                canChange = False

            # 判断输赢
            if not hasFreeArea:
                score = reversi.getScroe()
                # 用户赢
                if score['X'] > score['O']:
                    show_text_center('YOU WIN!', WIN_COLOR, (-50, 0))
                    show_text_center('QUIT', WIN_COLOR)
                    show_text_center('CLICK TO CONTINUE', WIN_COLOR, (50, 0))
                # 电脑赢
                elif score['X'] < score['O']:
                    show_text_center('YOU LOSE!', LOSE_COLOR, (-50, 0))
                    show_text_center('QUIT', LOSE_COLOR)
                    show_text_center('CLICK TO CONTINUE', WIN_COLOR, (50, 0))

                else:
                    show_text_center('DRAW!', WIN_COLOR, (-50, 0))
                    show_text_center('QUIT', WIN_COLOR)
                    show_text_center('CLICK TO CONTINUE', WIN_COLOR, (50, 0))
                gameLock = True

        # 每秒60帧
        clock.tick(60)

        # 更新画布
        pygame.display.flip()
