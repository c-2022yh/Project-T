# 화면 위에 표시할 조준점 등 HUD 그리기를 담당

import math
from OpenGL.GL import (
    GL_BLEND, GL_DEPTH_TEST, GL_LINES, GL_MODELVIEW, GL_POINTS, GL_PROJECTION,
    GL_QUADS, GL_LINE_LOOP,
    GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA,
    glBegin, glBlendFunc, glColor3f, glDisable, glEnable,
    glEnd, glLoadIdentity, glPointSize, glLineWidth,
    glMatrixMode, glOrtho, glPopMatrix, glPushMatrix, glVertex2f,
)

from settings import WINDOW_HEIGHT, WINDOW_WIDTH

def draw_crosshair():
    """카메라 정면에 고정된 중앙 조준점을 그림."""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    # HUD에서는 월드의 m 단위 대신 화면 픽셀 좌표를 사용함.
    glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    # 월드 물체에 가려지지 않고 화면 위에 조준점이 보이도록 깊이 비교를 끔.
    glDisable(GL_DEPTH_TEST)

    glColor3f(1.0, 1.0, 1.0)
    x, y = WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2
    glBegin(GL_LINES)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        glVertex2f(x + dx * 4, y + dy * 4)
        glVertex2f(x + dx * 12, y + dy * 12)
    glEnd()

    glPointSize(1.0)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()
    glPointSize(1.0)

    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_scope_overlay():
    """줌 중 화면 바깥을 어둡게 하고 원형 스코프와 십자선을 표시함."""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    center_x, center_y = WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2
    radius = min(WINDOW_WIDTH, WINDOW_HEIGHT) * 0.43
    segments = 96

    # 원 둘레와 화면 경계를 잇는 사각형 조각으로 스코프 바깥을 검게 덮음.
    glColor3f(0.0, 0.0, 0.0)
    glBegin(GL_QUADS)

    def screen_edge_point(angle):
        # 중심에서 뻗은 방향이 가로·세로 화면 경계 중 먼저 만나는 지점을 구함.
        dx, dy = math.cos(angle), math.sin(angle)
        distance_x = (
            WINDOW_WIDTH / 2 / abs(dx) if abs(dx) > 1e-8 else float("inf")
        )
        distance_y = (
            WINDOW_HEIGHT / 2 / abs(dy) if abs(dy) > 1e-8 else float("inf")
        )
        distance = min(distance_x, distance_y)
        return center_x + dx * distance, center_y + dy * distance

    for index in range(segments):
        angle_a = 2.0 * math.pi * index / segments
        angle_b = 2.0 * math.pi * (index + 1) / segments
        inner_a = (
            center_x + radius * math.cos(angle_a),
            center_y + radius * math.sin(angle_a),
        )
        inner_b = (
            center_x + radius * math.cos(angle_b),
            center_y + radius * math.sin(angle_b),
        )
        outer_a = screen_edge_point(angle_a)
        outer_b = screen_edge_point(angle_b)
        glVertex2f(*inner_a)
        glVertex2f(*inner_b)
        glVertex2f(*outer_b)
        glVertex2f(*outer_a)
    glEnd()

    glColor3f(0.15, 0.15, 0.15)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    for index in range(segments):
        angle = 2.0 * math.pi * index / segments
        glVertex2f(
            center_x + radius * math.cos(angle),
            center_y + radius * math.sin(angle),
        )
    glEnd()

    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_LINES)
    glVertex2f(center_x - 20, center_y)
    glVertex2f(center_x - 5, center_y)
    glVertex2f(center_x + 5, center_y)
    glVertex2f(center_x + 20, center_y)
    glVertex2f(center_x, center_y - 20)
    glVertex2f(center_x, center_y - 5)
    glVertex2f(center_x, center_y + 5)
    glVertex2f(center_x, center_y + 20)
    glEnd()

    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glLineWidth(1.0)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
