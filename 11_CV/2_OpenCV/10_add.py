import cv2

"""
OpenCV의 산술 연산
이미지의 각 픽셀 값에 일정한 값을 더하거나 빼는 방식으로 밝기를 조절할 수 있음

"""

img_gray = cv2.imread("./images/dog.bmp", cv2.IMREAD_GRAYSCALE) # 해상도 크기만큼의 용량 차지(548 X 364 X 3)
img_color = cv2.imread("./images/dog.bmp", cv2.IMREAD_COLOR) # 기본값은 컬러이기 때문에 cv2.IMREAD_COLOR 생략 가능
# 더하기 : add(그레이스케일 이미지의 각 픽셀 밝기를 100만큼 올림)
bright_gray = cv2.add(img_gray, 100)
# 더하기 : add(컬러/BGR 각 채널에 100씩 더하는 것)
bright_color = cv2.add(img_color, (100, 100, 100))
# 빼기 : subtract(모든 픽셀에서 100을 뺌)
dark_gray = cv2.subtract(img_gray, 100)
# 곱하기 : multiply(숫자가 커짐 > 밝아짐)
multiply_gray = cv2.multiply(img_gray, 2)
# 나누기 : divide(숫자가 작아짐 > 어두워짐)
divide_gray = cv2.divide(img_gray, 2)
# 픽셀값의 범위가 0 ~ 255이기 때문에 더하기, 곱하기 시 255를 초과하면 무조건 255로 제한되서 출력됨 


cv2.imshow('gray', img_gray)
cv2.imshow('color', img_color)
cv2.imshow('bright_gray', bright_gray)
cv2.imshow('bright_color', bright_color)
cv2.imshow('dark_gray', dark_gray)
cv2.imshow('divide_gray', divide_gray)
cv2.waitKey(0)
cv2.destroyAllWindows()