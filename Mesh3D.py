"""수업 Mesh3D.py 기반: 삼각형 인덱스 그리기에 위치·크기·색상을 추가함."""

from OpenGL.GL import (
    GL_TRIANGLES, glBegin, glColor3f, glEnd, glPopMatrix, glPushMatrix,
    glScalef, glTranslatef, glVertex3fv,
)


class Mesh3D:
    def __init__(self, vertices=None, triangles=None):
        self.vertices = vertices if vertices is not None else [
            (0.5, -0.5, 0.5), (-0.5, -0.5, 0.5),
            (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5),
            (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5),
        ]
        # 실습의 traingles 오타는 triangles로 정리함.
        self.triangles = triangles if triangles is not None else [0, 2, 3, 0, 3, 1]
        self.face_shades = ()

    def draw(self, position=(0, 0, 0), size=(1, 1, 1), color=(1, 1, 1)):
        """기본 메시를 확대·축소하고 이동한 뒤 삼각형 면으로 채움."""
        glPushMatrix()
        # 정점에는 크기 조절이 먼저 적용되고, 이후 지정한 위치로 이동함.
        glTranslatef(*position)
        glScalef(*size)
        # 실습의 GL_LINE_LOOP 대신 GL_TRIANGLES로 면을 채움.
        glBegin(GL_TRIANGLES)
        for t in range(0, len(self.triangles), 3):
            # 인덱스 3개가 삼각형 하나이고, 큐브에서는 삼각형 2개가 한 면임.
            shade = self.face_shades[t // 6] if self.face_shades else 1.0
            glColor3f(*(component * shade for component in color))
            glVertex3fv(self.vertices[self.triangles[t]])
            glVertex3fv(self.vertices[self.triangles[t + 1]])
            glVertex3fv(self.vertices[self.triangles[t + 2]])
        glEnd()
        # 이 물체의 위치·크기 변환이 다음 물체에 적용되지 않도록 복원함.
        glPopMatrix()
