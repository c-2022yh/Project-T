"""OpenGL 없이 좌표만으로 직선 히트스캔 명중을 계산함."""

import math
from itertools import chain

from settings import (
    GROUND_X_MIN, GROUND_X_MAX, GROUND_Z_MIN, GROUND_Z_MAX, MAX_SHOT_DISTANCE,
)


def ray_box_distance(origin, direction, minimum, maximum, max_distance):
    """길이 1인 방향으로 쏜 광선이 상자에 닿는 거리. 미명중은 None.

    각 축에서 상자 내부를 통과하는 거리 구간을 구한 뒤 세 구간이
    겹치는지 검사하는 slab 방식임. 총알 이동은 시뮬레이션하지 않음.
    """
    near = 0.0
    far = max_distance
    for start, step, low, high in zip(origin, direction, minimum, maximum):
        # 이 축으로 이동하지 않으면 시작점이 해당 축의 범위 안이어야 함.
        if abs(step) < 1e-12:
            if start < low or start > high:
                return None
            continue
        entry = (low - start) / step
        leave = (high - start) / step
        # 광선이 음의 방향으로 진행하면 진입·이탈 순서가 뒤집힐 수 있음.
        if entry > leave:
            entry, leave = leave, entry
        # 세 축의 공통 구간만 남김. 진입이 이탈보다 늦으면 상자와 만나지 않음.
        near = max(near, entry)
        far = min(far, leave)
        if near > far:
            return None
    return near


def fire(origin, direction, targets, max_distance=MAX_SHOT_DISTANCE, *, obstacles=()):
    """가장 가까운 타겟 또는 엄폐물과 거리. 미충돌이면 (None, None).

    두 종류를 함께 검사하므로 앞의 엄폐물을 통과해 타겟을 맞히지 않음.
    같은 거리에 겹친 경우에는 엄폐물을 우선함. 명중 반응은 호출자가 처리함.
    """
    length = math.sqrt(sum(component * component for component in direction))
    if length == 0:
        return None, None
    # 방향 벡터를 단위 길이로 만들면 광선 매개변수를 거리(m)로 해석할 수 있음.
    direction = tuple(component / length for component in direction)

    # 바닥에 먼저 닿으면 그 뒤에 있는 표적을 맞힐 수 없도록 검사 거리를 줄임.
    if direction[1] < 0 and origin[1] >= 0:
        ground_distance = -origin[1] / direction[1]
        x = origin[0] + direction[0] * ground_distance
        z = origin[2] + direction[2] * ground_distance
        if GROUND_X_MIN <= x <= GROUND_X_MAX and GROUND_Z_MIN <= z <= GROUND_Z_MAX:
            max_distance = min(max_distance, ground_distance)

    closest_object = None
    closest_distance = max_distance
    active_targets = (
        target for target in targets
        if getattr(target, "active", True)
    )
    # 더 가까운 충돌을 찾을 때마다 검사 상한을 줄임.
    # 표적 뒤에 엄폐물을 검사하므로 같은 거리라면 엄폐물이 최종 선택됨.
    for obj in chain(active_targets, obstacles):
        minimum, maximum = obj.bounds()
        distance = ray_box_distance(origin, direction, minimum, maximum, closest_distance)
        if distance is not None:
            closest_object = obj
            closest_distance = distance
    if closest_object is None:
        return None, None
    return closest_object, closest_distance
