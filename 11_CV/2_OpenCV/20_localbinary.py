import cv2
import numpy as np

img = cv2.imread("./images/sudoku.png", cv2.IMREAD_GRAYSCALE)

# 전역 otsu 이진화
# otsu가 자동으로 찾아낸 임계값, 이진화 결과 이미지
otsu_threshold, global_otsu = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
print("otsu_threshold: ", otsu_threshold) # 96

# 지역 otsu 이진화
# 지역마다 서로 다른 자동 임계값을 사용함

# 내가 짠 코드 14 ~ 34줄
# # np.zeros_like(img) : img와 같은 크기의 데이터 타입을 가지면서 모든 값을 0(흑백)으로 채운 배열 반환
# local_otsu = np.zeros_like(img)
# # 이미지를 50x50 크기의 영역으로 나눔 => 한 번에 전체 이미지를 이진화하지 않고 50×50 영역마다 따로 이진화
# block_size = 50

# for y in range(0, img.shape[0], block_size): # 세로 이동
#     for x in range(0, img.shape[1], block_size):# 가로 이동

#         # 현재 지역의 끝 좌표 / min : 이미지 크기를 넘어가지 않도록 작은 값 선택
#         y2 = min(y + block_size, img.shape[0])
#         x2 = min(x + block_size, img.shape[1])

#         # (관심 영역)현재 지역(50x50)만 잘라내기
#         roi = img[y:y2, x:x2]

#         # 현재 지역에 Otsu 적용 / 임계값, 이진화 이미지
#         threshold, binary = cv2.threshold(roi, 0, 255,cv2.THRESH_BINARY | cv2.THRESH_OTSU)

#         # 이진화한 지역(50x50 결과 이미지)을 결과 local_otsu에 넣기
#         local_otsu[y:y2, x:x2] = binary

# 강사님이 짠 코드
local_otsu = np.zeros_like(img)
rows = 4
cols = 4

# np.linspace()
# 시작값부터 끝값까지 일정한 간격으로 원하는 개수만큼 숫자를 만들어주는 함수
# np.linspace(start, stop, num)
y_edges = np.linspace(0, img.shape[0], rows+1, dtype=int)
x_edges = np.linspace(0, img.shape[1], rows+1, dtype=int)

for row in range(rows):
    for col in range(cols):
        y1 = y_edges[row]
        y2 = y_edges[row + 1]
        x1 = x_edges[col]
        x2 = x_edges[col + 1]
        block = img[y1:y2, x1:x2]
        _, block_binary = cv2.threshold(block, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        local_otsu[y1:y2, x1:x2] = block_binary


# 적응형 이진화
# adaptiveThreshold() : 픽셀마다 주변 영역을 보고 임계값을 계산
# adaptiveThreshold(img, maxValue, blockSize, C)
# maxValue : 조건을 만족한 픽셀에 넣을 값
# blockSize : 주변 영역의 크기. 3 이상의 홀수여야 함
# C : 계산된 주변 기준값에서 빼는 상수
# T : 주변 평균(또는 가중 평균) - C
# C가 커지면 입계값 T가 낮아지므로 같은 영상에서는 흰색으로 판정되는 픽셀이 더 많아질 수 있음
block_size = 9
C = 5
# 주변 픽셀의 단순 평균을 기준으로 사용
adaptive_mean = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                      cv2.THRESH_BINARY, block_size, C)

# 주변 픽셀에 Gaussian 가중치를 적용한 평균을 기준으로 사용
adaptive_Gaussian = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                      cv2.THRESH_BINARY, block_size, C)


cv2.imshow("original", img)
# 실제 이미지의 밝기 변화가 심하면 객체 일부가 잘리거나 이상하게 보일 수 있음
cv2.imshow("global_otsu", global_otsu) 
cv2.imshow("local_otsu", local_otsu)
cv2.imshow("adaptive_mean", adaptive_mean)
cv2.imshow("adaptive_Gaussian", adaptive_Gaussian)

cv2.waitKey(0)
cv2.destroyAllWindows()