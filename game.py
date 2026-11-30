"""카메라·사격·월드 연결. 창과 실행 루프는 main.py에서 관리함."""

from aim import AimController
from camera import Camera
from hud import draw_crosshair, draw_scope_overlay
from input_handler import InputHandler
from settings import (
    MAX_SHOT_DISTANCE, WINDOW_HEIGHT, WINDOW_WIDTH, WEAPONS,
)
from shooting import fire
from target import Target
from tracer import ShotTracer
from world import World
from weapon import draw_weapon


class Game:
    def __init__(self):
        self.camera = Camera()
        self.aim = AimController()
        self.world = World()
        self.input = InputHandler()
        self.tracers = []
        self.weapon_number = 1
        # 무기별로 물리 객체를 만들지 않고 같은 AimController에 계수만 교체함.
        self.weapon = WEAPONS[1]
        self.shot_cooldown = 0.0
        self.apply_weapon_settings()

    def apply_weapon_settings(self):
        """같은 반동 모델에 선택한 무기의 계수를 적용함."""
        self.aim.impulse = self.weapon["impulse"]
        self.aim.stiffness = self.weapon["stiffness"]
        self.aim.damping = self.weapon["damping"]
        self.input.zoom_allowed = self.weapon["zoom"]

    def switch_weapon(self, number):
        if number == self.weapon_number:
            return
        self.weapon_number = number
        self.weapon = WEAPONS[number]
        self.apply_weapon_settings()
        self.aim.reset()
        # 이전 무기의 반동·시각 효과·누른 입력이 새 무기로 이어지지 않게 함.
        self.tracers.clear()
        self.input.zooming = False
        self.input.fire_held = False
        # 무기 전환으로 기존 발사 대기 시간을 우회하지 않음.

    def try_shoot(self):
        """발사 간격이 지났을 때만 한 발을 발사함."""
        if self.shot_cooldown > 1e-9:
            return
        self.shoot()
        self.shot_cooldown = self.weapon["interval"]

    def handle_event(self, event):
        """main.py에서 받은 이벤트 하나를 처리하고 종료 요청 여부를 반환함."""
        action = self.input.handle_event(event)
        if action.quit_requested:
            return True
        if action.mouse_delta != (0, 0):
            self.camera.rotate(*action.mouse_delta, zoomed=self.input.zooming)
        if action.weapon_requested:
            self.switch_weapon(action.weapon_requested)
        if action.fire_requested:
            self.try_shoot()
        return False

    def shoot(self):
        """현재 조준 방향으로 명중을 검사하고 표적과 시각 효과를 갱신함."""
        self.aim.on_shot()
        # 충격은 각속도만 바꾸므로 이번 발은 현재 각도로 판정됨.
        # 이후 시간 갱신에서 반동 각도가 변해 다음 발의 방향에 영향을 줌.
        vertical_offset = self.aim.offset()[1]
        origin = self.camera.position
        direction = self.camera.forward(vertical_offset)
        hit_object, distance = fire(
            origin,
            direction,
            self.world.targets,
            obstacles=self.world.obstacles,
        )
        # 명중은 카메라의 조준선으로 계산하고, 보이는 궤적만 총구에서 연결함.
        # 미충돌 시 궤적 끝은 최대 사거리로 표시함.
        tracer_distance = distance if distance is not None else MAX_SHOT_DISTANCE
        end = tuple(
            origin[index] + direction[index] * tracer_distance
            for index in range(3)
        )
        self.tracers.append(
            ShotTracer(self.camera.muzzle_position(
                vertical_offset, self.weapon["barrel_center"], self.weapon["barrel_size"],
            ), end)
        )
        if isinstance(hit_object, Target):
            self.world.replace_target(hit_object)

    def update(self, delta_time):
        """시간에 따라 변하는 게임 상태를 갱신함."""
        # 발사 시점마다 시간을 나눠, 긴 프레임에서도 AR 발사 간격과 반동을 유지함.
        remaining = max(0.0, delta_time)
        while remaining > 1e-9:
            automatic = self.weapon["automatic"] and self.input.captured and self.input.fire_held
            if automatic and self.shot_cooldown <= 1e-9:
                self.try_shoot()
            # 다음 발사까지의 시간만 진행하고, 프레임 시간이 남으면 반복함.
            step = min(remaining, self.shot_cooldown) if automatic else remaining
            self.update_state(step)
            self.shot_cooldown = max(0.0, self.shot_cooldown - step)
            remaining -= step

    def update_state(self, delta_time):
        """다음 발사까지의 시간만큼 물리와 시각 효과를 갱신함."""
        self.aim.update(delta_time)
        for tracer in self.tracers:
            tracer.update(delta_time)
        self.tracers = [tracer for tracer in self.tracers if tracer.active]
        self.world.update(delta_time)

    def draw(self):
        """3D 월드와 총, HUD를 그림. 화면 지우기와 표시는 main.py가 맡음."""
        vertical_offset = self.aim.offset()[1]
        self.camera.apply(
            WINDOW_WIDTH,
            WINDOW_HEIGHT,
            vertical_offset,
            self.input.zooming,
        )
        self.world.draw()
        # 궤적은 월드 좌표로, 총은 카메라 기준 좌표로, 조준점은 화면 좌표로 그림.
        for tracer in self.tracers:
            tracer.draw()
        if self.input.zooming:
            draw_scope_overlay()
        else:
            draw_weapon(self.weapon_number)
            draw_crosshair()

