"""타겟과 엄폐물이 공통으로 사용하는 상자 좌표 계산과 그리기."""

from Cube import Cube

# 같은 기본 큐브를 재사용하고, 그릴 때마다 위치와 크기만 바꿈.
_cube = Cube()


def box_bounds(center, size):
    """중심과 전체 크기로 축에 나란한 상자의 최소·최대 좌표를 구함."""
    # size는 반지름이 아닌 전체 길이이므로 각 축에서 절반씩 빼고 더함.
    minimum = tuple(c - s / 2 for c, s in zip(center, size))
    maximum = tuple(c + s / 2 for c, s in zip(center, size))
    return minimum, maximum


def draw_box(minimum, maximum, color):
    """충돌 경계로 위치·크기를 구하고, 실습 기반 Cube로 상자를 그림."""
    center = tuple((low + high) / 2 for low, high in zip(minimum, maximum))
    size = tuple(high - low for low, high in zip(minimum, maximum))
    # 충돌 경계로부터 그릴 위치·크기를 구해 렌더링과 판정의 상자 크기를 맞춤.
    _cube.draw(center, size, color)
