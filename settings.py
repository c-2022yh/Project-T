# 화면, 카메라, 사격에서 함께 사용하는 설정값

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
TARGET_FPS = 60
BACKGROUND_COLOR = (0.08, 0.12, 0.18, 1.0)

# 월드 한 칸은 1m, Y축은 위쪽, 초기 시선은 -Z 방향으로 정함.
CAMERA_POSITION = (0.0, 5.0, 5.0)
FIELD_OF_VIEW = 60.0
ZOOM_FIELD_OF_VIEW = 12.0
RECOIL_MAX_STEP = 1.0 / 120.0
TRACER_DURATION = 0.12
# 궤적의 수명은 초, 선 굵기는 픽셀, 색상 성분은 0~1 범위를 사용함.
TRACER_LINE_WIDTH = 2.0
TRACER_COLOR = (1.0, 0.72, 0.24)
# 카메라 기준 총열 중심과 크기. 총 모양과 궤적 시작점이 함께 사용함.
WEAPON_BARREL_CENTER = (0.28, -0.21, -1.30)
WEAPON_BARREL_SIZE = (0.045, 0.045, 0.50)
# 시연용 무기 설정. 충격은 도/초, 간격은 초이며 실제 총기 제원은 아님.
# 관성항을 1로 정규화해 stiffness는 1/초², damping은 1/초임.
# 1: 스나이퍼, 2: AR, 3: 권총.
WEAPONS = {
    1: dict(automatic=False, interval=0.9, impulse=240.0,
            stiffness=100.0, damping=18.0, zoom=True,
            barrel_center=WEAPON_BARREL_CENTER, barrel_size=WEAPON_BARREL_SIZE),
    2: dict(automatic=True, interval=0.1, impulse=45.0,
            stiffness=80.0, damping=14.0, zoom=False,
            barrel_center=(0.28, -0.21, -1.05), barrel_size=(0.05, 0.05, 0.30)),
    3: dict(automatic=False, interval=0.22, impulse=90.0,
            stiffness=140.0, damping=22.0, zoom=False,
            barrel_center=(0.28, -0.21, -0.62), barrel_size=(0.07, 0.07, 0.22)),
}
# 투영에 보이는 앞·뒤 거리 범위와 사격 최대 거리는 서로 다른 설정임.
NEAR_CLIP = 0.1
FAR_CLIP = 200.0
MOUSE_SENSITIVITY = 0.12  # 마우스 이동 1픽셀당 회전 각도(도)
ZOOM_MOUSE_SENSITIVITY = 0.04
MAX_PITCH = 89.0
MAX_SHOT_DISTANCE = 150.0
# 표적의 재생성 대기 시간(초).
TARGET_RESPAWN_SECONDS = 5.0
GROUND_X_MIN = -50
GROUND_X_MAX = 50
GROUND_Z_MIN = -150
GROUND_Z_MAX = 10
