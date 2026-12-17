
"""
HSV
- 색을 사람이 느끼는 방식에 조금 더 가깝게 표현하는 색 공간

H : 무슨 색, 색상환 형태(색상 / 0 ~ 197)
S : 얼마나 선명한 색(채도, 0에 가까우면 회색에 가까워짐 / 0 ~ 255)
V : 얼마나 밝은가(명도, 0에 가까우면 어두워짐 / 0 ~ 255)

H 범위
빨간색 : 0부터 시작
노란색 : 약 30부터 시작
초록색 : 약 60부터 시작
청록색 : 약 90부터 시작
파란색 : 약 120부터 시작
보라색 : 약 150부터 시작

"""


import cv2

img = cv2.imread("./images/candies.png")
airplane = cv2.imread("./images/airplane.bmp")
field = cv2.imread("./images/field.bmp")
mask = cv2.imread("./images/mask_plane.bmp", cv2.IMREAD_GRAYSCALE)


hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# 파란색에 해당하는 HSV 범위 지정(청록 ~ 파랑)

# 최솟값
# (색상, 채도, 밝기)
# 실제 영상에서는 조명과 카메라에 따라 범위를 적절하게 조정
lower_blue = (90, 150, 0)
# 최대값 / 이 범위 안에 들어오면 픽셀을 파란색으로 보겠다는 의미
upper_blue = (150, 255, 255)

# cv2.inRange() = 지정한 색상 범위에 들어오는 픽셀만 골라서 흰색(255), 나머지는 검은색(0)으로 만드는 함수
blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

# mask를 이용해 이미지에서 필요한 부분만 복사
# copyTo() : 이미지에서 특정 부분만 복사하는 함수
airplane_only = cv2.copyTo(airplane, mask)
# field 이미지를 그대로 복사해서 composite라는 새로운 이미지 만들기
composite =  field.copy()
# mask에서 선택된 비행기 부분만 composite 위에 복사
cv2.copyTo(airplane, mask, composite)

cv2.imshow("original", img)
cv2.imshow("blue_mask", blue_mask)
cv2.imshow("airplane_only", airplane_only)
cv2.imshow("composite", composite)

cv2.waitKey(0)
cv2.destroyAllWindows()