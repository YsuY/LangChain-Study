"""
ROI(Region of Interest/관심영역)
- 이미지 전체가 아닌 특정 관심 영역만 선택해서 처리

"""

import cv2

img = cv2.imread("./images/sun.jpg")

# 좌표
x = 180
y = 17
# 가로 폭
w = 120
# 세로 폭
h = 110

# 좌표로 직사각형 모양 잘라옴 / 세로 방향 범위, 가로 방향 범위
# 이미지 배열의 순서는 [행, 열]이기 때문에 y가 먼저 나오고 x가 나옴
roi = img[y:y+h, x:x+w]
roi_copy = roi.copy()

# 원래 ROI의 오른쪽 끝 위치를 계산해서 복사할 영역의 시작 x 좌표로 사용
dst_x1 = x + w
# 복사할 영역의 끝 x 좌표를 계산
dst_x2 = dst_x1 + w

# roi_copy를 원본 이미지의 오른쪽 영역에 붙여넣기
img[y:y+h, dst_x1:dst_x2] = roi_copy
# 원래 ROI부터 복사된 영역까지 포함하도록 초록색 사각형 테두리를 그리기
cv2.rectangle(img, (x, y), (dst_x2, y+h), (0, 255, 0), 3)

cv2.imshow("result", img)
cv2.imshow("ROI result", roi)
cv2.waitKey(0)
cv2.destroyAllWindows()


#