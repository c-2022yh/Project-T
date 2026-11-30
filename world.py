"""바닥을 그리고 각 파일의 배치 목록으로 타겟과 엄폐물을 생성·관리함."""

from OpenGL.GL import GL_LINES, glBegin, glColor3f, glEnd, glVertex3f

from Mesh3D import Mesh3D

from obstacle import OBSTACLE_LAYOUT, Obstacle
from target import TARGET_LAYOUT, Target
from settings import (
    GROUND_X_MIN, GROUND_X_MAX, GROUND_Z_MIN, GROUND_Z_MAX,
    TARGET_RESPAWN_SECONDS,
)


class World:
    def __init__(self):
        # 설정은 각 파일에, 실행 중인 객체 목록은 World에 둠.
        # **placement는 사전의 name/center/size를 생성자 인수로 풀어 전달함.
        # 이동한 위치가 아닌 최초 배치에서 다시 생성하도록 설정을 보관함.
        self._target_layout = [dict(placement) for placement in TARGET_LAYOUT]
        self.targets = [Target(**placement) for placement in self._target_layout]
        self.obstacles = [Obstacle(**placement) for placement in OBSTACLE_LAYOUT]
        self._pending_respawns = []
        # 실습 메시 구조를 바닥에도 적용함. 사각형 한 장 = 삼각형 두 개.
        self.floor = Mesh3D(
            vertices=[
                (GROUND_X_MIN, 0, GROUND_Z_MAX),
                (GROUND_X_MAX, 0, GROUND_Z_MAX),
                (GROUND_X_MAX, 0, GROUND_Z_MIN),
                (GROUND_X_MIN, 0, GROUND_Z_MIN),
            ],
            triangles=[0, 1, 2, 0, 2, 3],
        )

    def replace_target(self, hit_target):
        """명중한 표적을 숨기고 5초 뒤 최초 배치 위치에 다시 생성함."""
        if hit_target not in self.targets or not hit_target.active:
            return
        index = self.targets.index(hit_target)
        hit_target.on_hit()
        # 대기 시간과 표적 슬롯만 예약함. 대기 중에는 그리기·명중에서 제외됨.
        self._pending_respawns.append((TARGET_RESPAWN_SECONDS, index))

    def update(self, delta_time):
        """타겟 상태와 예약된 타겟 재생성을 갱신함."""
        for target in self.targets:
            target.update(delta_time)

        # 아직 기다려야 하는 예약만 새 목록에 남겨, 완료된 예약이 반복 실행되지 않게 함.
        pending_respawns = []
        for remaining, index in self._pending_respawns:
            remaining = max(0.0, remaining - delta_time)
            if remaining > 1e-9:
                pending_respawns.append((remaining, index))
                continue

            self.targets[index] = Target(**self._target_layout[index])
        self._pending_respawns = pending_respawns

    def draw(self):
        """바닥, 격자, 엄폐물과 타겟을 그림. 가림은 깊이 검사로 처리함."""
        self.floor.draw(color=(0.18, 0.24, 0.20))

        glColor3f(0.30, 0.38, 0.32)
        glBegin(GL_LINES)
        # 바닥과 겹쳐 깜박이지 않도록 격자를 조금 높게 그림.
        for x in range(GROUND_X_MIN, GROUND_X_MAX + 1, 5):
            glVertex3f(x, 0.01, GROUND_Z_MAX)
            glVertex3f(x, 0.01, GROUND_Z_MIN)
        for z in range(GROUND_Z_MIN, GROUND_Z_MAX + 1, 5):
            glVertex3f(GROUND_X_MIN, 0.01, z)
            glVertex3f(GROUND_X_MAX, 0.01, z)
        glEnd()
        for obstacle in self.obstacles:
            obstacle.draw()
        for target in self.targets:
            if target.active:
                target.draw()
