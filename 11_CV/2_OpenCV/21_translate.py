import cv2
import numpy as np

img = cv2.imread("./images/dog.bmp")

# 높이, 너비
# [:2] : 흑백은 상관 없지만, 컬러는 (높이, 너비, 채널)로 총 3개가 나오기 때문에 [:2]를 사용해 앞 2개인 높이, 너비만 가져옴
h, w = img.shape[:2]


# 이동(translation)
"""
2 * 3 이동 변환 행렬

[ 1 0 tx ]
[ 0 1 ty ]
tx = x축 이동 거리
ty = y축 이동 거리
"""
aff_translate = np.array([
    [1, 0, 150], # x출 150만큼 이동
    [0, 1, 100] # y츅 100만큼 이동
], dtype=np.float32)

# 이미지에 적용
# warpAffine() : 실제 이미지를 가져다 어떤 행렬을 적용할 것인지
dst_translate = cv2.warpAffine(img, aff_translate, (w, h))


# 크기 변경
# 픽셀의 갯수가 늘어감
# 보간(interpolation) : 이미 알고 있는 주변 값들을 이용해서 중간에 필요한 값을 추정하는 것
# INTER_NEAREST : 최근접 이웃. 가장 가까운 픽셀 사용
# INTER_LINEAR : 선형 보간. 주변 픽셀을 이용해서 계산
# 위 2가지는 => 속도가 빠르다는 장점 / 단점 : 주변 걸 그냥 복사해서 사용하기 때문에 계단 현상이 생김
# INTER_CUBIC : 3차 보간. 더 넓은 주변 픽셀을 이용해 부드럽게 계산
# INTER_AREA : 영역 보간. 축소할 때 주로 사용
dst_nearest = cv2.resize(img, (1280, 1024), interpolation=cv2.INTER_NEAREST)
dst_cubic = cv2.resize(img, (1280, 1024), interpolation=cv2.INTER_CUBIC)


# 회전(Rotation)
center = (w / 2, h / 2) # 중심(센터) 좌표
# getRotationMatrix2D : 회전 행렬을 만들어주는 함수
# getRotationMatrix2D : (회전 중심 좌표, 회전 각도, 확대/축소 비율)
# 회전 각도는 양수일 경우 반시계 방향, 음수일 경우 시계 방향으로 돈다.
rot_matrix = cv2.getRotationMatrix2D(center, 30, 0.7) # 이미지의 중심에서 30도 반시계 방향으로 회전하고 70%로 축소 
#  회전 행렬을 이미지에 적용하여 변환
dst_rotate = cv2.warpAffine(img, rot_matrix, (w,h))


cv2.imshow("original", img)
cv2.imshow("translate", dst_translate)
cv2.imshow("dst_nearest", dst_nearest) # 계단 현상이 나타남
cv2.imshow("dst_cubic", dst_cubic) # dst_nearest에 비해 계단 현상이 없음 
cv2.imshow("dst_rotate", dst_rotate)

cv2.waitKey(0)
cv2.destroyAllWindows()
