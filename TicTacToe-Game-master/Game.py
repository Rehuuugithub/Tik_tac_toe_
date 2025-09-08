
# ----------------------------
# Tic Tac Toe: Deluxe Edition
# ----------------------------

import cv2
import numpy as np
import pygame
from random import randint, choice

pygame.mixer.init()

try:
    pygame.mixer.music.load("bg_music.mp3")
    click_sound = pygame.mixer.Sound("click.wav")
    win_sound = pygame.mixer.Sound("win.wav")
except:
    print("⚠️ Sound files missing: please add bg_music.mp3, click.wav, win.wav")


class Block:
    def __init__(self, i, j):
        self.value = None
        self.pos = (i, j)

    def setValue(self, value):
        self.value = value


class GUI:
    def __init__(self, windowName):
        self.windowName = windowName
        self.width, self.height = 500, 500
        self.menuHeight = 120
        self.image = np.zeros((self.height + self.menuHeight, self.width, 3), np.uint8)
        self.turn = 1
        self.vsCom = 0
        self.theme = "dark"
        self.ai_mode = "easy"
        self.score = {"Player 1": 0, "Player 2": 0, "Draws": 0}
        self.particles = []
        self.reset()

    def reset(self):
        self.blocks = []
        self.win = False
        self.change = True
        self.selected = False
        self.winningLine = None
        self.winningBlocks = []
        self.particles = []

        for i in range(3):
            row = []
            for j in range(3):
                row.append([Block(i, j),
                           (j * (self.width // 3) + 5, i * (self.height // 3) + 5),
                           ((j + 1) * (self.width // 3) - 5, (i + 1) * (self.height // 3) - 5)])
            self.blocks.append(row)

        try:
            pygame.mixer.music.play(-1)
        except:
            pass

    def draw(self):
        bg_color = (255, 255, 255) if self.theme == "light" else (30, 30, 30)
        block_color = (245, 245, 245) if self.theme == "light" else (50, 50, 50)
        text_color = (0, 0, 0) if self.theme == "light" else (255, 255, 255)

        self.image[:] = bg_color

        for i in range(3):
            for j in range(3):
                start_point = self.blocks[i][j][1]
                end_point = self.blocks[i][j][2]
                if self.win and (i, j) in self.winningBlocks:
                    cv2.rectangle(self.image, start_point, end_point, (0, 255, 0), -1)
                else:
                    cv2.rectangle(self.image, start_point, end_point, block_color, -1)

                value = self.blocks[i][j][0].value
                if value:
                    cv2.putText(self.image, value.upper(),
                                (j * (self.width // 3) + 50, (i * self.height // 3) + 150),
                                cv2.FONT_HERSHEY_SIMPLEX, 4, (0, 0, 0), 8, cv2.LINE_AA)

        if self.winningLine:
            cv2.line(self.image, self.winningLine[0], self.winningLine[1], (0, 0, 255), 8)

        # Particle Confetti
        if self.win:
            for _ in range(50):
                x, y = randint(0, self.width), randint(0, self.height)
                color = tuple(np.random.randint(100, 256, size=3).tolist())
                cv2.circle(self.image, (x, y), 3, color, -1)

        if self.win:
            msg = "Player " + ("1" if self.turn == 1 else "2") + " Wins" if self.turn != self.vsCom else "Computer Wins"
        elif self.checkDraw():
            msg = "Match Draw!"
        else:
            msg = "Player " + str(self.turn) + "'s Turn" if self.turn != self.vsCom else "Computer's Turn"

        cv2.putText(self.image, msg, (self.width // 2 - 120, self.height + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, text_color, 2)

        # Scoreboard
        score_text = f"P1: {self.score['Player 1']}  P2: {self.score['Player 2']}  Draws: {self.score['Draws']}"
        cv2.putText(self.image, score_text, (10, self.height + 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color, 1)

        # Footer Info
        cv2.putText(self.image, "R - Reset   Esc - Exit   T - Theme   D - Difficulty",
                    (10, self.height + 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)

        if self.selected and not (self.win or self.checkDraw()):
            self.change = True
            self.selected = False
            self.turn *= -1

    def toggleTheme(self):
        self.theme = "light" if self.theme == "dark" else "dark"

    def toggleDifficulty(self):
        self.ai_mode = "hard" if self.ai_mode == "easy" else "easy"

    def mainLoop(self):
        cv2.namedWindow(self.windowName)
        cv2.setMouseCallback(self.windowName, self.mouseCall)

        while True and cv2.getWindowProperty(self.windowName, 1) != -1:
            win = self.checkWin()
            draw = self.checkDraw()

            if self.change:
                self.change = False
                self.draw()

                if self.vsCom == self.turn and not (win or draw):
                    block = self.nextMove()
                    block.setValue("x" if self.turn == 1 else "o")
                    try:
                        click_sound.play()
                    except:
                        pass
                    self.selected = True
                    self.change = True

                cv2.imshow(self.windowName, self.image)

            key = cv2.waitKey(1)
            if key == 27:
                break
            elif key in [ord("r"), ord("R")]:
                self.reset()
            elif key == ord(" "):
                self.vsCom = 0 if self.vsCom else self.turn
                self.reset()
            elif key in [ord("t"), ord("T")]:
                self.toggleTheme()
            elif key in [ord("d"), ord("D")]:
                self.toggleDifficulty()

        cv2.destroyAllWindows()
        try:
            pygame.mixer.music.stop()
        except:
            pass

    def checkWin(self):
        self.win = False
        lines = [
            [(0, 0), (0, 1), (0, 2)],
            [(1, 0), (1, 1), (1, 2)],
            [(2, 0), (2, 1), (2, 2)],
            [(0, 0), (1, 0), (2, 0)],
            [(0, 1), (1, 1), (2, 1)],
            [(0, 2), (1, 2), (2, 2)],
            [(0, 0), (1, 1), (2, 2)],
            [(0, 2), (1, 1), (2, 0)],
        ]
        for line in lines:
            a, b, c = line
            if self.blocks[a[0]][a[1]][0].value and                self.blocks[a[0]][a[1]][0].value == self.blocks[b[0]][b[1]][0].value == self.blocks[c[0]][c[1]][0].value:
                self.win = True
                self.winningBlocks = [a, b, c]
                x1 = (a[1] * (self.width // 3) + (self.width // 6))
                y1 = (a[0] * (self.height // 3) + (self.height // 6))
                x2 = (c[1] * (self.width // 3) + (self.width // 6))
                y2 = (c[0] * (self.height // 3) + (self.height // 6))
                self.winningLine = ((x1, y1), (x2, y2))
                try:
                    win_sound.play()
                except:
                    pass
                if self.turn == 1:
                    self.score["Player 1"] += 1
                else:
                    self.score["Player 2"] += 1
                return True
        return False

    def checkDraw(self):
        for i in range(3):
            for j in range(3):
                if self.blocks[i][j][0].value is None:
                    return False
        if not self.win:
            self.score["Draws"] += 1
        return True

    def nextMove(self):
        empty_blocks = [self.blocks[i][j][0] for i in range(3) for j in range(3) if self.blocks[i][j][0].value is None]
        return choice(empty_blocks)

    def mouseCall(self, event, posx, posy, flag, param):
        if event == cv2.EVENT_LBUTTONDOWN and not self.win and self.turn != self.vsCom:
            self.setBlockInPos(posx, posy)

    def setBlockInPos(self, x, y):
        for i in range(3):
            for j in range(3):
                if (self.blocks[i][j][0].value is None and
                    self.blocks[i][j][1][0] <= x <= self.blocks[i][j][2][0] and
                    self.blocks[i][j][1][1] <= y <= self.blocks[i][j][2][1]):
                    self.blocks[i][j][0].setValue("x" if self.turn == 1 else "o")
                    try:
                        click_sound.play()
                    except:
                        pass
                    self.change = True
                    self.selected = True
                    break


def mainMenu():
    img = np.zeros((400, 500, 3), np.uint8)
    cv2.putText(img, "TIC TAC TOE", (100, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
    cv2.putText(img, "1. Play vs Player", (100, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(img, "2. Play vs Computer", (100, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(img, "Esc - Exit", (100, 320), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 1)
    cv2.imshow("Menu", img)

    try:
        pygame.mixer.music.play(-1)
    except:
        pass

    while True:
        key = cv2.waitKey(0)
        if key == 27:
            cv2.destroyAllWindows()
            return None
        elif key == ord("1"):
            cv2.destroyAllWindows()
            return 0
        elif key == ord("2"):
            cv2.destroyAllWindows()
            return 1


if __name__ == "__main__":
    mode = mainMenu()
    if mode is not None:
        game = GUI("TicTacToe")
        game.vsCom = mode
        game.mainLoop()
    else:
        print("Game exited from menu.")
