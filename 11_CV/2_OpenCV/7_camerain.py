import cv2
import sys

# 카메라 연결
# (0) : 기본 웹캠 / 카메라가 많다면 1, 2, 3 등으로 확인 후 사용
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print('카메라를 열 수 없습니다.')
    sys.exit() # 종료
    
print('카메라 연결 성공')

# 가로, 세로, 초당 프레임
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

print('너비: ', width) # 640
print('높이: ', height) # 480
print('FPS: ', fps) # 30.0


while True:
    # 카메라에서 현재 프레임 한 장을 가져오는 것
    ret, frame = cap.read()
    if not ret:
        print('카메라 프레임을 읽지 못했습니다.')
        break
    # 카메라 창 띄우기
    cv2.imshow('camera', frame)
    # 1ms 동안 키 입력을 확인
    # Esc키 누를 시 종료됨
    if cv2.waitKey(1) == 27:
        break


# 카메라 연결을 해제
cap.release()
# 창 닫기   
cv2.destroyAllWindows()