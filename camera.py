#마우스 회전과 OpenGL 카메라 설정을 담당

import math

from OpenGL.GL import GL_MODELVIEW, GL_PROJECTION, glLoadIdentity, glMatrixMode
from OpenGL.GLU import gluLookAt, gluPerspective

from settings import (
    CAMERA_POSITION, FAR_CLIP, FIELD_OF_VIEW, MAX_PITCH,
    MOUSE_SENSITIVITY, NEAR_CLIP, WEAPON_BARREL_CENTER,
    WEAPON_BARREL_SIZE, ZOOM_FIELD_OF_VIEW,
    ZOOM_MOUSE_SENSITIVITY,
)

class Camera:
    def __init__(self):
        self.position = CAMERA_POSITION
        self.yaw = 0.0  # 좌우 회전
        self.pitch = 0.0  # 상하 회전

    # 마우스 이동량을 각도로 바꾸고 상하 회전 범위를 제한
    def rotate(self, mouse_dx, mouse_dy, zoomed=False):
        # 이동량 자체가 프레임 사이의 변화이므로 delta_time을 곱하지 않음.
        sensitivity = ZOOM_MOUSE_SENSITIVITY if zoomed else MOUSE_SENSITIVITY
        self.yaw = (self.yaw + mouse_dx * sensitivity) % 360.0
        self.pitch -= mouse_dy * sensitivity
        # 마우스 Y는 아래로 증가하므로 빼 줌. 시선이 수직으로 뒤집히지 않게 제한함.
        self.pitch = max(-MAX_PITCH, min(MAX_PITCH, self.pitch))

    #화면 중앙이 향하는 길이 1의 방향 벡터를 반환
    def forward(self, vertical_offset=0.0):
        # 저장한 도 단위 각도를 삼각함수에 필요한 라디안으로 변환함.
        # 마우스 상하 각도에 반동을 더해 렌더링과 명중 판정이 같은 방향을 사용함.
        yaw = math.radians(self.yaw)
        pitch = math.radians(self.pitch + vertical_offset)
        return (
            math.sin(yaw) * math.cos(pitch),
            math.sin(pitch),
            -math.cos(yaw) * math.cos(pitch),
        )

    def muzzle_position(self, vertical_offset=0.0, barrel_center=WEAPON_BARREL_CENTER,
                        barrel_size=WEAPON_BARREL_SIZE):
        """화면에 그린 총열 끝을 월드 좌표로 변환함."""
        yaw = math.radians(self.yaw)
        pitch = math.radians(self.pitch + vertical_offset)
        right = (math.cos(yaw), 0.0, math.sin(yaw))
        up = (
            -math.sin(yaw) * math.sin(pitch),
            math.cos(pitch),
            math.cos(yaw) * math.sin(pitch),
        )
        forward = self.forward(vertical_offset)
        # 카메라 기준 좌표를 right·up·forward 축에 나누어 월드 좌표로 옮김.
        x, y, z = barrel_center
        # 총열은 -Z 방향으로 뻗으므로 중심에서 길이의 절반을 빼면 총구 위치가 됨.
        z -= barrel_size[2] / 2
        return tuple(
            self.position[index]
            + right[index] * x
            + up[index] * y
            - forward[index] * z
            for index in range(3)
        )

    def apply(self, width, height, vertical_offset=0.0, zoomed=False):
        #3D 물체를 그리기 전에 원근 투영과 시점을 적용
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        field_of_view = ZOOM_FIELD_OF_VIEW if zoomed else FIELD_OF_VIEW
        # 시야각만 줄이므로 줌 전후 조준 중심 방향은 바뀌지 않음.
        gluPerspective(field_of_view, width / height, NEAR_CLIP, FAR_CLIP)
        glMatrixMode(GL_MODELVIEW)
        # 매 프레임 초기화해 이전 프레임의 카메라 변환이 누적되지 않게 함.
        glLoadIdentity()
        x, y, z = self.position
        dx, dy, dz = self.forward(vertical_offset)
        # 카메라 위치, 바라볼 지점, 위쪽 방향 순서
        gluLookAt(x, y, z, x + dx, y + dy, z + dz, 0.0, 1.0, 0.0)
