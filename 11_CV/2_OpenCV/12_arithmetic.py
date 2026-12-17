import cv2
import matplotlib.pyplot as plt

img1 = cv2.imread('./images/dog.jpg')
img2 = cv2.imread('./images/square.bmp')

# 1. 단순 덧셈
# 블랜딩해서 이미지 합쳐주기
# 픽셀수 255 제한으로 넘지 않음
dst_add = cv2.add(img1, img2)

# 2. 가중치 합성
# img1 * 0.5 + img2 * 0.5 
# (첫 번째 이미지, 첫 번째 이미지의 비율, 두 번째 이미지, 두 번째 이미지의 비율, 추가로 더할 값)
dst_blend = cv2.addWeighted(img1, 0.5, img2, 0.5, 0)

# 3. 뺄셈
# 음수가 되는 값은 0으로 제한시킴
dst_subtract = cv2.subtract(img1, img2)

# 4. 절대 차이
# |img1 - img2|
# 두 영상에서 픽셀 값이 얼마나 다른지 확인할 때 사용
dst_absdiff = cv2.absdiff(img1, img2)


# 딕셔너리로 넣기
images = {"add":dst_add, "blend": dst_blend, "subtract": dst_subtract, "absdiff": dst_absdiff}


plt.figure(figsize=(10, 8))
for i,(title, image) in enumerate(images.items(), start=1):
    plt.subplot(2, 2, i)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    plt.title(title)
    plt.axis('off')
plt.tight_layout()
plt.show()