import cv2
import numpy as np

img_gray = cv2.imread("./images/dog.bmp", cv2.IMREAD_GRAYSCALE) # 해상도 크기만큼의 용량 차지(548 X 364 X 3)
img_color = cv2.imread("./images/dog.bmp", cv2.IMREAD_COLOR) # 기본값은 컬러이기 때문에 cv2.IMREAD_COLOR 생략 가능
img_original = cv2.imread("./images/dog.bmp", cv2.IMREAD_COLOR)

print('img_gray type: ', type(img_gray)) # <class 'numpy.ndarray'>
print('img_gray shape: ', img_gray.shape) # (364, 548)
print('img_gray dtype: ', img_gray.dtype) # uint8

print('img_color type: ', type(img_color)) # <class 'numpy.ndarray'>
print('img_color shape: ', img_color.shape) # (364, 548, 3)
print('img_color dtype: ', img_color.dtype) # uint8

h, w = img_color.shape[:2] # (364, 548, 3)에서 [:2] 는 (364, 548)
print(f"이미지 크기: {w} * {h}")

if img_color.ndim == 3: # 컬러 : 3차원 배열
    print('img_color는 컬러 이미지입니다.')
elif img_color.ndim == 2: # 그레이스케일 : 2차원 배열
    print('img_color는 그레이스케일 이미지입니다.')


# np.zeros() : 0으로 채워진 배열(이미지)을 만드는 코드
# 3은 컬러 이미지 이지만 모두 0으로 채워지는 zeros()를 사용하기 때문에 (0, 0, 0)이라 검정색 화면이 띄워짐
img1 = np.zeros((240, 320, 3), dtype=np.uint8) # (가로 320, 세로 240), 컬러(검은색)

# np.empty() : 메모리 공간만 할당하고 예측할 수 없는 값을 저장함
img2 = np.empty((240, 320), dtype=np.uint8) # (240, 320) : 그레이스케일

# np.full() : 지정한 값으로 배열 전체를 채움
# 120 : 배열의 모든 값을 120으로 채움(각 픽셀의 밝기값이 120)
img3 = np.full((240, 320), 120, dtype=np.uint8)

# 컬러 (240, 320, 3)
# 색상 (255, 102, 255)
img4 = np.full((240, 320, 3), (255, 102, 255), dtype=np.uint8)

# img_color의 이미지의 색상을 (255, 102, 255)로 바꾸기

# full_like 사용 방법
# 원본 이미지가 아닌 복사본 변경
# img5 = np.full_like(img_color, (255, 102, 255))

# 중첩 for문 사용 방법
# 원본 이미지 색 자체를 수정
# height, width = img_color.shape[:2]
# for y in range(height):
#     for x in range(width):
#         img_color[y, x] = (255, 102, 255)

# 슬라이싱 사용 방법
height, width = img_color.shape[:2]
img_color[:, :] = (255, 102, 255)


cv2.imshow('original', img_original)
cv2.imshow('img_color', img_color)
cv2.imshow('zeros', img1)  # (240, 320) 크기의 검정색 화면
cv2.imshow('empty', img2) # (240, 320) 크기의 그레이스케일 화면
cv2.imshow('full_120', img3) # (240, 320) 크기의 회색 화면
cv2.imshow('full_color', img4)
# cv2.imshow('full_like', img5)

# cv2.waitKey(0)
# i, I 키를 누르면 img_original의 이미지의 컬러가 반전됨
while True:
    key = cv2.waitKey(0)
    # ord : 아스키코드 값을 반환시켜줌
    if key in (ord("i"), ord("I")):
        # 반전 시켜줌
        # unit8 이미지에서 ~(반전)은 각 픽셀에 대해 255-값과 같은 결과를 만듦
        img_original = ~img_original
        cv2.imshow("original", img_original)
    elif key == 27:
        break
    
    
cv2.destroyAllWindows()