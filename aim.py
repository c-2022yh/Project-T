"""사격 반동과 복귀를 스프링 감쇠 모델로 계산함."""

import math

from settings import RECOIL_MAX_STEP, WEAPONS


class AimController:
    """상하 반동 각도와 각속도를 관리함."""

    def __init__(self):
        # 시작 무기의 반동 값을 사용함. 계수는 WEAPONS 한 곳에서만 관리함.
        self.impulse = WEAPONS[1]["impulse"]
        self.stiffness = WEAPONS[1]["stiffness"]
        self.damping = WEAPONS[1]["damping"]
        # 마우스의 기본 시선과 별도로 보관하는 반동 각도(도)와 각속도(도/초).
        # 무기 전환 시 Game이 선택한 무기의 계수를 적용함.
        self._vertical_angle = 0.0
        self._vertical_velocity = 0.0

    def on_shot(self):
        """발사할 때 위쪽 반동 각속도를 순간적으로 더함."""
        # 각도를 바로 바꾸지 않고 속도에 충격을 더함. 이후 적분에서 화면이 움직임.
        self._vertical_velocity += self.impulse

    def update(self, delta_time):
        """스프링 복원력과 감쇠력을 작은 시간 간격으로 적분함."""
        if delta_time <= 0.0:
            return

        # 프레임이 길어져도 한 번의 적분 간격이 RECOIL_MAX_STEP을 넘지 않도록 나눔.
        steps = max(1, int(math.ceil(delta_time / RECOIL_MAX_STEP)))
        step_time = delta_time / steps
        for _ in range(steps):
            # 관성항을 1로 정규화한 각가속도: a = -k * 각도 - c * 각속도.
            # 복원 항은 원래 각도로, 감쇠 항은 현재 각속도의 반대 방향으로 작용함.
            acceleration = (
                -self.stiffness * self._vertical_angle
                - self.damping * self._vertical_velocity
            )
            # 반암시적 오일러: 새 각속도를 먼저 구하고 그 값으로 각도를 갱신함.
            self._vertical_velocity += acceleration * step_time
            self._vertical_angle += self._vertical_velocity * step_time

        # 충분히 작은 잔여 움직임은 0으로 맞춰 미세한 값이 계속 남지 않게 함.
        if (
            abs(self._vertical_angle) < 1e-4
            and abs(self._vertical_velocity) < 1e-3
        ):
            self._vertical_angle = 0.0
            self._vertical_velocity = 0.0

    def offset(self):
        """(좌우, 상하) 조준 보정 각도를 도 단위로 반환함."""
        return 0.0, self._vertical_angle

    def reset(self):
        """반동 각도와 속도를 초기화함."""
        self._vertical_angle = 0.0
        self._vertical_velocity = 0.0
