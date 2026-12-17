import cv2
import sys


# 카메라(또는 영상)를 연결할 준비
# () 안에 경로 입력 시 해당 카메라(영상) 가져옴
# (0) 기본 카메라 사용 
cap = cv2.VideoCapture("./movies/232538_tiny.mp4")

# 해당 영상을 열 수 없으면
if not cap.isOpened():
    print('동영상을 불러올 수 없습니다.')
    # 파일 종료
    sys.exit() 

print('동영상 로드 성공')

# 가로, 세로, 픽셀 수, 초당 프레임
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)

print('너비: ', width) # 640
print('높이: ', height) # 360
print('프레임 수: ', frame_count) # 304
print('FPS: ', fps) # 25.0


# 1초(1000ms)를 FPS로 나눠서 프레임 간 대기시간을 구하고, 최소 1ms로 설정(FPS가 0이면 40ms)
# 1000 : 1초
delay = max(1, round(1000 / fps)) if fps > 0 else 40

# 이 동영상에서 이미지 한 장 꺼내기
while True:
    # ret : 프레임을 정상적으로 읽었는지 여부
    # frame : 읽어온 한 장의 영상 프레임을 numpy 배열로 뽑아옴
    ret, frame = cap.read()
    if not ret: # ret : return
        break
    cv2.imshow("frame", frame)
    # 27 : Esc 키 
    # 영상 출력 동안 Esc 키가 눌린다면 그 창을 빠져나옴
    if cv2.waitKey(delay) == 27:
        break

# 카메라나 영상 연결을 종료
cap.release()
cv2.destroyAllWindows()