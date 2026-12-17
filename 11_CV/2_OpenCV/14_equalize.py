import cv2
import matplotlib.pyplot as plt

img_gray = cv2.imread("./images/Hawkes.jpg", cv2.IMREAD_GRAYSCALE)
img_color = cv2.imread("./images/field.bmp")

"""

색을 표현하는 방법: RGB, YCrCb, HSV

YCrCb
- 컬러 이미지를 표현하는 또 다른 색 공간
- 밝기와 색상 정보를 분리해서 저장
- Y(밝기), Cr(빨간색 성분 차이), Cb(파란색 성분 차이)

"""

# 색을 표현하는 방법 중 하나인 YCrCb
# COLOR_BGR2YCrCb : BGR -> YCrCb로 변경
ycrcb = cv2.cvtColor(img_color, cv2.COLOR_BGR2YCrCb)
# 모든 행과 모든 열의 0번 채널(Y = 밝기)만 가져와서 히스토그램 평활화를 적용
# [행, 열, 색 정보] / 0 = 밝기 정보
ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
# 평활화된 YCrCb 이미지를 다시 BGR 컬러 이미지로 변환
equalized_color = cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)

# cv2.imshow("gray original", img_gray)
# cv2.imshow("color original", img_color)

# cv2.waitKey(0)
# cv2.destroyAllWindows()


"""

normalize()
- 정규화
- 값의 범위 조정
- 최솟값/최댓값
- 기본적으로 비율을 유지하며 변화
- 대비 개서니 주목적은 아님
- 데이터 범위를 통일 시킬 때, 시각화 시킬 때, 전처리 시킬 때 사용

"""

# normalize(정규화할 이미지, 결과를 배열로 따로 저장하지 않음, 최솟값, 최댓값, 이미지의 범위 0~255)
normalized_gray = cv2.normalize(img_gray, None, 0, 255, cv2.NORM_MINMAX)

# cv2.imshow("gray original", img_gray)
# cv2.imshow("color original", img_color)
# cv2.imshow("gray_normalized", normalized_gray)

# cv2.waitKey(0)
# cv2.destroyAllWindows()


"""

equalizeHist()
- 히스토그램 평활화(사진의 밝기 분포를 골고루 퍼뜨려서 어두운 부분과 밝은 부분의 차이를 더 잘 보이게 함)
- 대비 향상
- 픽셀들의 분포
- 일반적으로 0 ~ 255
- 대비 개선에 특화

"""

equalized_gray = cv2.equalizeHist(img_gray)

# 히스토그램 3개 그리기 / 오리지널, 이퀄라이즈, 노멀라이즈
# ( 이미지, 0번 채널 사용-밝기, 이미지 전체 계산, 밝기값을 0~256 설정, 픽셀값 범위 0~256 설정)
hist_original = cv2.calcHist([img_gray], [0], None, [256], [0, 256])
hist_equalized = cv2.calcHist([equalized_gray], [0], None, [256], [0, 256])
hist_normalized = cv2.calcHist([normalized_gray], [0], None, [256], [0, 256])

cv2.imshow("gray original", img_gray)
cv2.imshow("color original", img_color)
cv2.imshow("gray normalized", normalized_gray)
cv2.imshow("gray equalized", equalized_gray)
cv2.imshow("color equalized", equalized_color)

# 가로 12, 세로 4 크기의 그래프 만들기
plt.figure(figsize=(12, 4))
# 3개의 히스토그램을 하나의 딕셔너리에 저장
histograms = {'original': hist_original, 'equalized': hist_equalized, 'normalized': hist_normalized}

for i, (title, hist) in enumerate(histograms.items(), start=1):
    # 전체 그래프를 1행 3열로 나누고, 현재 i번째 위치에 그래프를 만든다
    plt.subplot(1, 3, i)
    # 히스토그램 데이터를 선 그래프로 그리기
    plt.plot(hist)
    plt.title(title)
    # x축의 범위를 픽셀 밝기값 0 ~ 256으로 설정
    plt.xlim([0, 256])
# 그래프가 겹치지 않게 간격 자동 조정.
plt.tight_layout()
plt.show()    
    
    
cv2.waitKey(0)
cv2.destroyAllWindows()



