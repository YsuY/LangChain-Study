import cv2
import numpy as np

"""
추시 변환(Perspective Transform)
- 원근감 때문에 기울어져 보이는 사각형 영역을 정면에서 바라본 것처럼 펴는 데 사용

- 문서 스캔, 명함 보정, 책 페이지 등 사용

"""

img = cv2.imread("./images/pic.png")

# 출력될 화면 크기 정하기
dst_w = 600 # 너비
dst_h = 400 # 높이

# 네 점의 순서는 왼쪽 위 > 오른쪽 위 > 오른쪽 아래 > 왼쪽 아래
# 좌표(x,y)
src_quad = np.array([
    [371, 172],
    [1228, 158],
    [1421, 843],
    [209, 852]
], dtype=np.float32)

# 위에서 정한 화면 크기에 srd_suad 대입(좌표 설정)
dst_quad = np.array([
    [0,0], # [371, 172]
    [dst_w - 1, 0], # [1228, 158]
    [dst_w - 1, dst_h - 1], # [1421, 843]
    [0, dst_h - 1] # [209, 852]
], dtype=np.float32)

# 원근 변환에 사용할 변환 행렬 만들기
# getPerspectiveTransform(원본, 변환 후) : 4개의 점을 기준으로 원근 변환 행렬을 계산해주는 함수
perspective_matrix = cv2.getPerspectiveTransform(src_quad, dst_quad)
print(perspective_matrix)

# 원근 변환 행렬 이미지에 적용하기
# warpPerspective() : 원근 변환 행렬을 이미지에 적용하는 함수
dst = cv2.warpPerspective(img, perspective_matrix, (dst_w, dst_h))

preview = img.copy()
# src_quad의 4개 좌표를 정수형으로 변환하여 하나씩 반복
for pt in src_quad.astype(int):
    # (원 그릴 이미지, 원 그릴 중심 좌표, 반지름, 원 색상, 원 내부를 채울지 안 채울지(채움))
    cv2.circle(preview, tuple(pt), 8, (0, 0, 255), -1)

# polylines() : 4개의 점을 선으로 연결하는 함수
# (선 그릴 이미지, 연결할 4개의 좌표를 정수형으로 변환, 마지막 점과 첫 번째 점을 연결할지, 선 색상, 선 두께)
cv2.polylines(preview, [src_quad.astype(np.int32)], True, (0, 255, 0), 3)

cv2.imshow("preview", preview)
cv2.imshow("perspective", dst)
cv2.waitKey(0)
cv2.destroyAllWindows()