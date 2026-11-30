"""엄폐물 배치 설정과 정적인 엄폐물 하나의 충돌 영역·그리기."""

from dataclasses import dataclass

from box_geometry import box_bounds, draw_box


# 타겟과 동일하게 중심 좌표와 전체 크기로 배치함.
# 바닥에 세우려면 center의 Y를 size의 높이 / 2로 지정함.
# name은 식별용 이름임. 실제 위치와 높이는 center·size 값으로 결정됨.
# 이 목록을 비우면 엄폐물 없이 실행할 수 있음.
OBSTACLE_LAYOUT = [

    {"name": "Wall-Left", "center": (-20.0, 3.0, -20.0), "size": (1.0, 6.0, 50.0)},
    {"name": "Wall-Right", "center": (20.0, 3.0, -20.0), "size": (1.0, 6.0, 50.0)},

    {"name": "Wall-A", "center": (-4.0, 1.5, -19.0), "size": (3.0, 3.0, 1.0)},
    {"name": "Wall-B", "center": (-14.0, 1.5, -19.0), "size": (10.0, 6, 1.0)},

    {"name": "Range-Left", "center": (-3.5, 3.0, 5.0), "size": (1.0, 6.0, 2.0)},
    {"name": "Range-Right", "center": (3.5, 3.0, 5.0), "size": (1.0, 6.0, 2.0)},
    
    {"name": "Low-C", "center": (5.0, 0.5, -10.0), "size": (5.0, 6, 1.0)},
]


@dataclass
class Obstacle:
    name: str
    center: tuple
    size: tuple

    def bounds(self):
        """화면에 보이는 상자와 동일한 충돌 영역을 반환함."""
        # 엄폐물은 회전하지 않아 축에 나란한 상자(AABB)로 검사할 수 있음.
        return box_bounds(self.center, self.size)

    def draw(self):
        """엄폐물은 회색으로 표시하며 명중해도 색이 바뀌지 않음."""
        minimum, maximum = self.bounds()
        draw_box(minimum, maximum, (0.55, 0.60, 0.65))
