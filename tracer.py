"""사격 순간 잠깐 표시되는 직선 총알 궤적을 그림."""

from OpenGL.GL import (
    GL_BLEND, GL_LINES, GL_ONE_MINUS_SRC_ALPHA, GL_SRC_ALPHA,
    glBegin, glBlendFunc, glColor4f, glDisable, glEnable, glEnd,
    glLineWidth, glVertex3f,
)

from settings import TRACER_COLOR, TRACER_DURATION, TRACER_LINE_WIDTH


class ShotTracer:
    """한 발의 총구부터 충돌 지점까지 이어지는 짧은 시각 효과."""

    def __init__(self, start, end):
        # 발사 순간의 월드 좌표를 보관함. 카메라가 돌아도 이미 발사한 선은 따라오지 않음.
        self.start = start
        self.end = end
        self.remaining_seconds = TRACER_DURATION

    @property
    def active(self):
        return self.remaining_seconds > 0.0

    def update(self, delta_time):
        self.remaining_seconds = max(
            0.0,
            self.remaining_seconds - delta_time,
        )

    def draw(self):
        if not self.active:
            return

        # 수명이 줄어들수록 투명해지는 선임. 탄환 위치나 속도를 적분하지 않음.
        alpha = self.remaining_seconds / TRACER_DURATION
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glLineWidth(TRACER_LINE_WIDTH)
        glColor4f(
            TRACER_COLOR[0],
            TRACER_COLOR[1],
            TRACER_COLOR[2],
            alpha,
        )
        glBegin(GL_LINES)
        glVertex3f(*self.start)
        glVertex3f(*self.end)
        glEnd()
        glLineWidth(1.0)
        glDisable(GL_BLEND)
