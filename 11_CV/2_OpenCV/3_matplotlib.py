import cv2
import matplotlib.pyplot as plt

img_gray = cv2.imread("./images/dog.bmp", cv2.IMREAD_GRAYSCALE) # 해상도 크기만큼의 용량 차지(548 X 364 X 3)
img_color = cv2.imread("./images/dog.bmp", cv2.IMREAD_COLOR) # 기본값은 컬러이기 때문에 cv2.IMREAD_COLOR 생략 가능

"""
OpenCV의 RGB 색상 채널 순서 : BGR
Matplotlib RGB 색상 채널 순서: RGB
"""

# cv2.cvtColor(cv2.COLOR_BGR2RGB) : BGR 이미지를 RGB로 바꿔줌
img_color_rgb = cv2.cvtColor(img_color, cv2.COLOR_BGR2RGB)


plt.subplot(1, 2, 1) # (행, 열, 현재 위치)
plt.axis("off")
plt.title("Grayscale")
plt.imshow(img_gray, cmap="gray")


plt.subplot(1, 2, 2) # (행, 열, 현재 위치)
plt.axis("off")
plt.title("color")
plt.imshow(img_color)


plt.tight_layout()
plt.show()