import cv2
import matplotlib.pyplot as plt

img_gray = cv2.imread('./images/candies.png', cv2.IMREAD_GRAYSCALE)
img_color = cv2.imread('./images/candies.png')

"""

히스토그램
- 이미지 히스토그램은 픽셀 값의 분포를 나타냄
- 그레이스케일 영상 : 0(검정) ~ 255(흰색)의 분포
- 컬러 영상 : B, G, R 각 채널별로 값의 분포

"""

# img_gray : 분석할 이미지 목록(이미지를 여러개 넣을 수 있기 때문에 리스트로 넣어줌)
# 0 : 분석할 채널 번호(이미지 안에 여러 채널이 있을 수 있음 ex. 컬러 / 리스트로 넣어줌)
# None : 특정 영역만 분석할 때 사용 / None이면 전체 이미지 분석 
# [256] : histSize. 구간(bin)의 개수 / 0 ~ 255까지 총 256개
# [0, 256] : range. 분석할 값의 범위
hist_gray = cv2.calcHist([img_gray], [0], None, [256], [0, 256])
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.plot(hist_gray)
plt.title("Grayscale Histogram")
plt.xlabel("Pixel Value")
plt.ylabel("Count")
plt.xlim([0, 256]) # 범위 지정

plt.subplot(1, 2, 2)
channel_indices = [0, 1, 2] # 컬러 이미지이기 때문
channel_names = ["B", "G", "R"]

for channel_index, channel_name in zip(channel_indices, channel_names):
    hist = cv2.calcHist([img_color], [channel_index], None, [256], [0, 256])
    plt.plot(hist, label=channel_name)
    
plt.title("BGR Channel Histogram")
plt.xlabel("Pixel Value")
plt.ylabel("Count")
plt.xlim([0, 256]) # 범위 지정
plt.legend()
plt.tight_layout()
plt.show()

b, g, r = cv2.split(img_color)
cv2.imshow('original', img_color)
cv2.imshow('B', b)
cv2.imshow('G', g)
cv2.imshow('R', r)


cv2.waitKey(0)
cv2.destroyAllWindows()