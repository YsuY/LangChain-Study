# 이진화

import cv2
import matplotlib.pyplot as plt

"""

이진화
- 픽셀 값을 두 그룹으로 나누는 영상 처리 기법

- 일반적인 8비트 이진 영상 > 검정(0), 흰색(255)

자주 쓰이는 곳
- OCR, 문서 스캔, 윤곽선 검출, 객체 분리 등의 전처리에서 자주 사용됨

"""

img = cv2.imread("./images/cells.png", cv2.IMREAD_GRAYSCALE)

hist = cv2.calcHist([img], [0], None, [256], [0, 256])

# threshold() : 이진화를 할 수 있게 해주는 함수/ (이미지, 임계값, 조건 만족시 설정할 픽셀값, THRESH_BINARY)
# cv2.THRESH_BINARY : 픽셀값이 threshold보다 크다면 최대값 사용 / 픽셀 값이 threshold보다 작거나 같으면 0 사용
threshold1, dst1 = cv2.threshold(img, 100, 255, cv2.THRESH_BINARY)
# 100보다 조금만 밝아도 흰색이 됨
print("임계값 1: ", threshold1) # 내가 설정한 임계값

threshold2, dst2 = cv2.threshold(img, 210, 255, cv2.THRESH_BINARY)
# 210 : 검정이 조금이라도 들어가면 검정색으로 처리 / 아주 밝은 부분만 흰색 처리 됨
print("임계값 2: ", threshold2)


"""
Otsu 자동 임계값
THRESH_OTSU를 사용하면 임계값을 사람이 직접 정하지 않고 영상의 히스토그램을 이용해 OpenCV가 임계값을 자동으로 선택
"""
# 0 : 자동으로 임게값을 선택하기 때문에 0 입력
# cv2.THRESH_BINARY | cv2.THRESH_OTSU : BINARY 방식으로 이진화하고 + 임계값은 Otsu가 자동으로 결정
otsu_threshold, dst_otsu = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
print("임계값 otsu: ", otsu_threshold)

cv2.imshow("original", img)
cv2.imshow("threshold 100", dst1)
cv2.imshow("threshold 210", dst2) 
cv2.imshow("threshold otsu", otsu_threshold) 

plt.plot(hist)
plt.title("Grayscale Histogram")
plt.xlabel("Pixel Value")
plt.ylabel("Count")
plt.xlim([0, 256])
plt.show()

cv2.waitKey(0)
cv2.destroyAllWindows()