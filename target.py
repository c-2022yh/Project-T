# 타겟 배치 설정과 타겟 하나의 상태/명중 반응/그리기

from dataclasses import dataclass

from box_geometry import box_bounds, draw_box


# 배치를 바꾸려면 이 목록을 수정한 뒤 게임을 다시 실행함.
# center = (좌우 X, 높이 Y, 앞뒤 Z), size = (폭, 높이, 두께).
# 카메라의 초기 정면은 -Z 방향임. 크기는 모두 양수로 지정함.
TARGET_LAYOUT = [
    {
        "name": "Patrol_A",
        "center": (0.0, 1.6, -25.0),
        "size": (1.0, 2.0, 0.5),
        "patrol": (-3.0, 3.0, 1.5),
    },
    {
        "name": "Patrol_B",
        "center": (-6.0, 1.6, -20.0),
        "size": (1.0, 2.0, 0.5),
        "patrol": (-10.0, -5.0, 3.5),
    },
    {
        "name": "Patrol_C", 
        "center": (15.0, 1.6, -12.0),
        "size": (1.0, 2.0, 0.5),
        "patrol": (3.0, 8.0, 2.5),
    },
    {
        "name": "Patrol_D", 
        "center": (7.0, 1.6, -40.0), "size": (1.0, 2.0, 0.5)
    }
]


@dataclass
class Target:
    name: str
    center: tuple
    size: tuple
    active: bool = True
    patrol: tuple = None
    patrol_direction: float = 1.0

    def bounds(self):
        """그리기와 명중 판정이 공유하는 충돌 영역을 반환함."""
        return box_bounds(self.center, self.size)

    def update(self, delta_time):
        """초 단위 경과 시간만큼 활성 표적을 좌우로 이동함."""
        if not self.active or self.patrol is None:
            return

        minimum_x, maximum_x, speed = self.patrol
        x, y, z = self.center
        # 속도(m/초)에 경과 시간(초)을 곱해 프레임당 이동 거리를 구함.
        x += speed * self.patrol_direction * delta_time
        if x >= maximum_x:
            x = maximum_x
            self.patrol_direction = -1.0
        elif x <= minimum_x:
            x = minimum_x
            self.patrol_direction = 1.0
        self.center = (x, y, z)
        # 그리기와 bounds()가 이 center를 공유하므로 보이는 위치와 충돌 위치가 함께 이동함.

    def on_hit(self):
        """맞은 표적을 숨기고 추가 명중 판정에서 제외함."""
        self.active = False

    def draw(self):
        minimum, maximum = self.bounds()
        draw_box(minimum, maximum, (1.0, 0.3, 0.2))
