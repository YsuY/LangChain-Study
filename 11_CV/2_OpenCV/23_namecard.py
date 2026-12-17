import cv2
import numpy as np

# 꼭지점, 이미지를 전달 받아 이미지 위에 그림 그려주기
def draw_roi(image, corners):
    preview = image.copy()
    point_color = (192, 192, 255)
    line_color = (128, 128, 255)
    
    for pt in corners:
        # circle(원 그릴 이미지, 점의 좌표를 정수로 변환한 뒤 (x,y) 튜플로 변환, 반지름, 원 색상, 원 내부 채움)
        cv2.circle(preview, tuple(pt.astype(int)), 12, point_color, -1)
        
    for i in range(4):
        # i번째 점의 좌표를 가져와 정수로 변환하고 (x, y) 형태 튜플로 만들기
        pt1 = tuple(corners[i].astype(int))
        # 마지막 점에서는 [(i+1)%4]를 사용해 다시 첫 번째 점으로 돌아감
        pt2 = tuple(corners[(i+1)%4].astype(int))
        # line(이미지, 시작점, 끝점, 색상, 두께)
        # 현재 점과 다음 점을 선으로 연결 / 마지막 점은 pt2로 인해 첫 번째 점과 연결되어 사각형이 됨
        cv2.line(preview, pt1, pt2, line_color, 2)
        
    return preview


# 마우스 이벤트 함수
def on_mouse(event, x, y, flages, param):
    
    global src_quad, drag_src
    
    if event == cv2.EVENT_LBUTTONDOWN:
        for i in range(4):
            # norm : 두 점 사이의 거리나 값의 크기를 구할 때 사용하는 함수
            # (꼭지점 좌표 - 현재 좌표)
            distance = cv2.norm(src_quad[i] - np.array([x, y], dtype=np.float32))
            
            # 현재 마우스 좌표와 i번째 꼭짓점 사이 거리가 20픽셀보다 가까우면
            if distance < 20:
                drag_src[i] = True
                break
            
    # 마우스가 움직이는 이벤트가 발생하면
    elif event == cv2.EVENT_MOUSEMOVE:
        for i in range(4):
            if drag_src[i]:
                # 좌표가 이미지 바깥으로 나가지 않도록 제한( 0 ~ 이미지 너비/높이 -1 )
                # clip(값, 최솟값, 최댓값)
                new_x = np.clip(x, 0, w - 1)
                new_y = np.clip(y, 0, h - 1)
                # 드래그 중인 i번째 꼭짓점 좌표를 현재 마우스 위치로 변경
                src_quad[i] = (new_x, new_y)
                 # 변경된 src_quad를 이용해 ROI 점과 선을 다시 그림
                preview = draw_roi(img, src_quad)
                cv2.imshow('img', preview)
                break
            
    elif event == cv2.EVENT_LBUTTONUP:
        drag_src = [False, False, False, False]
    
    
img = cv2.imread("./images/namecard.jpg")

h, w = img.shape[:2]

dst_h = 500
dst_w = round(dst_h * 297 / 210)

src_quad = np.array([
    [30, 30], # 왼쪽 위
    [30, h - 30], # 왼쪽 아래
    [w - 30, h - 30], # 오른쪽 아래
    [w - 30, 30] # 오른쪽 위
], dtype=np.float32)

# src_quad과 dst_quad의 꼭지점 순서는 같아야 함
dst_quad = np.array([
    [0, 0], # 왼쪽 위
    [0, dst_h - 1], # 왼쪽 아래
    [dst_w - 1, dst_h - 1], # 오른쪽 아래
    [dst_w - 1, 0] # 오른쪽 위
], dtype=np.float32)

# 네 꼭지점이 드래그 중인지 리스트 확인(담아두기)
drag_src = [False, False, False, False]

# 원본 이미지, 표시할 4개 좌표
display = draw_roi(img, src_quad)


# 창 크기를 사용자가 조절할 수 있는 형태로 생성
cv2.namedWindow("img", cv2.WINDOW_NORMAL)

# 화면에 보이는 창 크기만 900 x 600으로 조절
cv2.resizeWindow("img", 900, 600)

cv2.imshow("img", display)
# 마우스 이벤트 걸어준 것
cv2.setMouseCallback("img", on_mouse)

print('네 꼭지점을 드래그하여 영역을 맞추세요')
print('Enter: 투시 변환')
print('Esc: 종료')

while True:
    key = cv2.waitKey(0)
    if key == 27:
        cv2.destroyAllWindows()
        raise SystemExit
    # 10, 13 : Enter키
    elif key in(10, 13):
        break

# 원본의 4개 꼭짓점(src_quad)을 변환 후의 4개 꼭짓점(dst_quad)으로 변환하기 위한 원근 변환 행렬을 생성
perspective_matrix = cv2.getPerspectiveTransform(src_quad, dst_quad)

# 원본 이미지(img)에 원근 변환 행렬을 실제로 적용
# 결과 이미지 크기는 (dst_w, dst_h)로 설정하고, INTER_CUBIC 보간법을 사용하여 픽셀값을 계산
# warpPerspective(원본 이미지, 변환 행렬, 결과 크기, 보간법)
dst = cv2.warpPerspective(img, perspective_matrix, (dst_w, dst_h), flags=cv2.INTER_CUBIC)

# 순서 : 원본 꼭짓점 + 원하는 꼭짓점 → 원근 행렬 계산 → 원근 행렬을 이미지 전체에 적용

cv2.imshow("perspective result", dst)
cv2.waitKey(0)
cv2.destroyAllWindows()