"""수업 OpenGLStarter.py의 실행 구조에 사격장 기능을 연결한 진입점."""

import pygame
from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST,
    glClear, glClearColor, glEnable, glViewport,
)

from game import Game
from settings import BACKGROUND_COLOR, TARGET_FPS, WINDOW_HEIGHT, WINDOW_WIDTH


def main():
    # 초기화 → 창 생성 → 이벤트 반복 → 화면 갱신 → 종료.
    pygame.init()
    try:
        screen_width = WINDOW_WIDTH
        screen_height = WINDOW_HEIGHT
        pygame.display.set_mode(
            (screen_width, screen_height), pygame.DOUBLEBUF | pygame.OPENGL,
        )
        pygame.display.set_caption("Project-T")
        done = False

        # 실습에서 확장한 부분: 깊이 검사, 배경색, 게임 객체와 프레임 시간.
        glViewport(0, 0, screen_width, screen_height)
        glClearColor(*BACKGROUND_COLOR)
        glEnable(GL_DEPTH_TEST)
        game = Game()
        game.input.set_mouse_capture(True)
        clock = pygame.time.Clock()

        while not done:
            # tick()의 밀리초를 초로 바꿔 이동·반동·발사 간격에 같은 시간 단위를 씀.
            delta_time = clock.tick(TARGET_FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    done = True
                elif game.handle_event(event):
                    done = True
                if done:
                    break
            if done:
                break

            # 마우스를 놓거나 포커스를 잃은 입력을 먼저 반영한 뒤 연사를 갱신함.
            game.update(delta_time)
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            # 실습의 빈 화면에 월드·카메라·총·조준점 그리기를 추가함.
            game.draw()
            # DOUBLEBUF의 뒷 버퍼에 완성한 화면을 표시함.
            pygame.display.flip()
    finally:
        # 실행 중 오류가 나도 창과 입력 고정을 해제함.
        pygame.quit()


if __name__ == "__main__":
    main()
