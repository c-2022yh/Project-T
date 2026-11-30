"""Pygame 이벤트를 게임이 사용할 입력 요청으로 변환함."""

from dataclasses import dataclass

import pygame


@dataclass
class InputAction:
    """이벤트 하나의 결과. 이동과 사격 순서를 그대로 유지하기 위해 따로 전달함."""

    quit_requested: bool = False
    mouse_delta: tuple = (0, 0)
    fire_requested: bool = False
    weapon_requested: int = 0


class InputHandler:
    def __init__(self):
        self.captured = False
        self.zooming = False
        self.zoom_allowed = True
        # 클릭 이벤트는 단발 요청, 누른 상태는 AR 연사 판단에 각각 사용함.
        self.fire_held = False

    def set_mouse_capture(self, captured):
        """조준 중에는 마우스를 창에 고정하고 커서를 숨김."""
        self.captured = captured
        if not captured:
            self.zooming = False
            self.fire_held = False
        pygame.event.set_grab(captured)
        pygame.mouse.set_visible(not captured)
        # 누적 상대 이동량을 초기화함. 큐에 있는 이벤트를 지우지는 않음.
        pygame.mouse.get_rel()

    def handle_event(self, event):
        """입력만 해석함. 카메라 회전이나 실제 사격은 Game에서 연결함."""
        action = InputAction()

        if event.type == pygame.QUIT:
            action.quit_requested = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                action.quit_requested = True
            elif event.key == pygame.K_TAB:
                self.set_mouse_capture(not self.captured)
            elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                action.weapon_requested = event.key - pygame.K_1 + 1
        elif event.type == pygame.WINDOWFOCUSLOST:
            # 버튼을 놓은 이벤트가 다른 창에 전달돼도 연사가 계속되지 않게 해제함.
            self.zooming = False
            self.set_mouse_capture(False)
        elif event.type == pygame.MOUSEMOTION and self.captured:
            action.mouse_delta = event.rel
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            # 누르는 동안 유지하는 방식이 아니라 클릭할 때마다 줌 상태를 바꿈.
            if self.captured and self.zoom_allowed:
                self.zooming = not self.zooming
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.fire_held = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.captured:
                # 커서 해제 후 첫 클릭은 조준 모드 복귀에만 사용함.
                self.set_mouse_capture(True)
            else:
                self.fire_held = True
                action.fire_requested = True
        return action
