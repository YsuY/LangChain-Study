"""
cv2.imread9)
- 이미지 파일을 Numpy 배열 형태로 읽어오는 함수

cv2.IMREAD_GRAYSCALE
- 이미지를 그레이스케일로 읽어옴
- 배열의 형태는 (높이, 너비) 순서로 읽어옴

cv2.IMREAD_COLOR
- 이미지를 컬러로 읽어옴
- 배열의 형태는 (높이, 너비, 3(채널))가 됨
- OpenCV의 컬러 채널 순서는 BGR임(파, 초, 빨)

"""

import cv2

img_gray = cv2.imread("./images/dog.bmp", cv2.IMREAD_GRAYSCALE) # 해상도 크기만큼의 용량 차지(548 X 364 X 3)
img_color = cv2.imread("./images/dog.bmp", cv2.IMREAD_COLOR) # 기본값은 컬러이기 때문에 cv2.IMREAD_COLOR 생략 가능

print('그레이스케일 이미지 배열: ')
print(img_gray)

print('컬러 이미지 배열: ')
print(img_color)

cv2.imshow('gray', img_gray)

cv2.waitKey(0)
cv2.destroyAllWindows()