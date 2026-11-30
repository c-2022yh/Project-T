"""작은 상자들을 조합해 화면에 고정된 1인칭 총을 그림."""

from OpenGL.GL import (
    GL_DEPTH_BUFFER_BIT, GL_MODELVIEW, GL_PROJECTION,
    glClear, glLoadIdentity, glMatrixMode, glPopMatrix, glPushMatrix,
)
from OpenGL.GLU import gluPerspective

from box_geometry import box_bounds, draw_box
from settings import (
    FIELD_OF_VIEW, WINDOW_HEIGHT, WINDOW_WIDTH,
    WEAPONS,
)


def draw_weapon(weapon_number=1):
    """카메라 회전을 적용하지 않은 좌표에서 총몸, 총열, 스코프를 그림."""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluPerspective(FIELD_OF_VIEW, WINDOW_WIDTH / WINDOW_HEIGHT, 0.01, 10.0)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    # 월드의 카메라 이동·회전을 지우면 총이 항상 화면의 같은 위치에 보임.
    # 여기서는 눈이 원점이고, -Z가 앞쪽임. X는 오른쪽, Y는 위쪽임.
    glLoadIdentity()
    # 월드의 깊이만 지워 벽에 가까워져도 총이 벽 속으로 가려지지 않게 함.
    # 색상은 지우지 않으므로 이미 그린 사격장 화면은 그대로 남음.
    glClear(GL_DEPTH_BUFFER_BIT)

    # (중심, 전체 크기, 색상). 총은 장식이므로 월드 충돌 목록에 추가하지 않음.
    weapon = WEAPONS[weapon_number]
    # camera.py도 같은 총열 설정에서 끝점을 구하므로 궤적 시작점과 모델을 맞출 수 있음.
    barrel = (weapon["barrel_center"], weapon["barrel_size"], (0.16, 0.17, 0.18))
    parts = [
        ((0.28, -0.25, -0.60), (0.15, 0.18, 0.48), (0.22, 0.25, 0.20)),  # 총몸
        ((0.28, -0.25, -0.95), (0.12, 0.12, 0.30), (0.18, 0.20, 0.17)),  # 앞 손잡이
        barrel,  # 총열
        ((0.28, -0.37, -0.48), (0.09, 0.22, 0.12), (0.13, 0.14, 0.13)),  # 손잡이
        ((0.28, -0.13, -0.65), (0.05, 0.08, 0.12), (0.12, 0.13, 0.14)),  # 스코프 받침
        ((0.28, -0.065, -0.70), (0.12, 0.10, 0.32), (0.12, 0.13, 0.14)),  # 스코프
        ((0.28, -0.065, -0.535), (0.085, 0.065, 0.012), (0.13, 0.26, 0.30)),  # 렌즈
    ]
    if weapon_number == 2:
        # AR: 스코프를 빼고 아래로 긴 탄창을 추가함.
        parts = parts[:4] + [
            ((0.28, -0.39, -0.72), (0.09, 0.23, 0.15), (0.20, 0.21, 0.23)),
            ((0.28, -0.13, -0.85), (0.04, 0.07, 0.04), (0.15, 0.15, 0.15)),
        ]
    elif weapon_number == 3:
        # 권총: 짧은 슬라이드와 손잡이, 총열만 사용함.
        parts = [
            ((0.28, -0.23, -0.49), (0.12, 0.12, 0.30), (0.30, 0.31, 0.33)),
            ((0.28, -0.36, -0.40), (0.10, 0.23, 0.12), (0.15, 0.14, 0.13)),
            barrel,
        ]
    for center, size, color in parts:
        # 모델 파일 없이 같은 큐브를 위치·크기·색상만 바꾸어 조합함.
        minimum, maximum = box_bounds(center, size)
        draw_box(minimum, maximum, color)

    # 다음 HUD 그리기에 영향을 주지 않도록 저장한 행렬을 복원함.
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
