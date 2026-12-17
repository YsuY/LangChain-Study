import cv2
import numpy as np



oldx = 0
oldy = 0

def on_mouse(event, x, y, flags, param):
    """
    event: 발생한 마우스 이벤트 종류 객체
    x, y : 현재 마우스 좌표
    flags : 마우스 버튼/키 상태(ex.눌렸는지 안 눌렸는지 등)
    param : setMouseCallback()에서 전달할 추가 데이터
    """
    # oldx, oldy가 이전 좌표를 기억, 사용해야 하므로 global 사용
    global oldx, oldy
    
    # 마우스 왼쪽 버튼이 눌렸을 때
    if event == cv2.EVENT_LBUTTONDOWN:
        print(f'왼쪽 버튼 DOWN: ({x}, {y})')
        oldx, oldy = x, y
    elif event == cv2.EVENT_LBUTTONUP:
        print(f'왼쪽 버튼 UP: ({x}, {y})')
    # 마우스 왼쪽 버튼 드래그 했을 때
    elif event == cv2.EVENT_MOUSEMOVE:
        # 마우스 왼쪽 버튼을 누르고 있는지 확인
        if flags & cv2.EVENT_FLAG_LBUTTON:
            print(f'드래그 중: ({x}, {y})')
            # 이전 좌표에서 드래그 한 곳까지의 부분 선을 그어줌
            cv2.line(img, (oldx, oldy), (x, y), (255, 51, 255), 3)
            # 변경된 좌표 업데이트
            oldx, oldy = x, y
            # 실시간으로 canvas 창에 띄워줌
            cv2.imshow("canvas", img)



# (500, 500) 사이즈의 흰색 이미지 생성
img = np.full((500, 500, 3), 255, dtype=np.uint8)

# 컬러 채널이 있어야 컬러 색상을 바꿀 수 있음
# 그레이스케일일 시 그레이스케일에 있는 색상이 아닌 다른 색깔로 바꾸지 못함

# 이미지 위에 사각형 그리기
# 안이 빈 사각형
# (50, 200) : 시작점 위치
# (200, 300) : 끝점 위치
# (0, 255, 0) : 색상
# 3 : 선 두께 
cv2.rectangle(img, (50, 200), (200, 300), (0, 255, 0), 3)

# 안이 채워진 사각형
# -1 : 사각형 내부까지 전부 채움
cv2.rectangle(img, (300, 200), (400, 300), (0, 255, 0), -1)

# 이미지 위에 동그라미 그리기
# (150, 400) : 원의 중심 좌표
# 50 : 원의 반지름
# (255, 0, 0) : 색상
# 3 : 원 두께
cv2.circle(img, (150, 400), 50, (255, 0, 0), 3)

# 이미지 위에 글씨 쓰기
# (50, 100) : 글자 쓸 위치
# cv2.FONT_HERSHEY_COMPLEX : 폰트
# 0.8 : 크기
# (0, 0, 0) : 글자 색상
# 1 : 글자 두께
cv2.putText(img, "Hello", (50, 100), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 0, 0), 1)




cv2.imshow("canvas", img)
# canvas 창에서 on_mouse 함수 계속 콜백하기
cv2.setMouseCallback("canvas", on_mouse)
cv2.waitKey(0)
cv2.destroyAllWindows()