import os
import random
import sys
from collections import deque
from pathlib import Path

#"PYGAME_HIDE_SUPPORT_PROMPT": Pygame의 시작 안내 문구 표시 여부 제어하는 환경 변수
# `: 안내 문구 숨기도록 설정`
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
# 현재 파일을 기준으로 상위 폴더 경로 설정
ROOT = Path(__file__).resolve().parents[2]
# Python이 상위 폴더에 있는 모듈도 불러올 수 있도록 경로 추가
sys.path.insert(0, str(ROOT))

import torch
from torch import nn
# 미로 환경, 행동 이름, 전체 행동 개수 불러오기
from maze_env import ACTION_NAMES, MazeEnv, NUM_ACTIONS


# DQN 학습 설정
EPISODES = 600          # 전체 학습 에피소드 수
MAX_STEPS = 40          # 한 에피소드에서 최대 이동할 수 있는 횟수
GAMMA = 0.95            # 할인율: 미래 보상을 현재 가치에 얼마나 반영할지 결정
EPSILON_START = 1.0     # 초기 탐험 확률: 1.0이면 100% 무작위 행동
EPSILON_MIN = 0.05      # 최소 탐험 확률: 학습 후에도 5%는 무작위 행동
EPSILON_DECAY = 0.992   # 에피소드마다 탐험 확률을 감소시키는 비율
LOG_EVERY = 50          # 50에피소드마다 학습 결과 출력
RANDOM_SEED = 1         # 실험 재현성을 위한 랜덤 시드
BATCH_SIZE = 64         # 한 번 학습할 때 사용하는 경험 데이터 개수
MEMORY_SIZE = 4000      # Replay Memory에 저장할 수 있는 최대 경험 개수
LEARNING_RATE = 1e-3    # 학습률: 0.001
HIDDEN_SIZE = 64        # 신경망 은닉층 뉴런 개수
TARGET_UPDATE = 200     # 200번 학습할 때마다 Target Network 가중치 갱신


# 상태를 신경망 입력 형태로 변환하는 함수
# states: 미로에서 에이전트가 위치한 좌표 목록
def encode_batch(states, rows, cols):
    """
        캄 좌표 여러 개를 원-핫 행렬로 만듦
        - 칸(행, 열)은 길이 rows*cols의 벡터에서 한 자리만 1
        - 표에서 상태마다 칸이 따로 있던 것과 같은 대응
    """
    # 상태 개수 × 전체 칸 개수 크기의 0으로 채워진 Tensor 생성
    encoded = torch.zeros(len(states), rows * cols)

    # 각 상태의 현재 위치에 해당하는 값만 1로 설정 (One-Hot Encoding)
    for index, (row, col) in enumerate(states):
        # 2차원 좌표를 1차원 인덱스로 변환
        encoded[index, row * cols + col] = 1.0
    # 변환된 상태 Tensor 반환
    return encoded


# QNetwork: 각 행동의 Q값을 예측하는 신경망
class QNetwork(nn.Module):
    # 신경망 구조 초기화
    def __init__(self, n_inputs, n_actions):
        super().__init__()

        # 입력층 → 은닉층 → 출력층
        self.layers = nn.Sequential(
            # 입력 특성 n_inputs개를 은닉층 뉴런 64개로 변환
            nn.Linear(n_inputs, HIDDEN_SIZE),
            # ReLU 활성화 함수: 음수는 0으로, 양수는 그대로 전달
            nn.ReLU(),
            # 은닉층의 64개 값을 받아 행동별 Q값 출력
            nn.Linear(HIDDEN_SIZE, n_actions),
        )

    # 상태를 신경망에 입력하고 행동별 Q값 반환
    def forward(self, state_batch):
        return self.layers(state_batch)


# ReplayMemory: 에이전트가 경험한 데이터를 저장하는 클래스
# Experience Replay: 과거 경험을 무작위로 추출하여 반복 학습하는 방법
class ReplayMemory:
    # 경험 저장 공간 초기화
    def __init__(self, capacity):
        # deque: 양쪽에서 데이터를 추가하거나 제거할 수 있는 자료 구조
        # maxlen: 저장 개수를 초과하면 가장 오래된 데이터부터 자동 삭제
        self.items = deque(maxlen=capacity)

    # (이미 지나간) 하나의 경험을 저장하는 함수
    # 경험 구성: (현재 상태, 행동, 보상, 다음 상태, 종료 여부)
    def push(self, state, action, reward, next_state, done):
        self.items.append((state, action, reward, next_state, done))

    # 저장된 경험 중 batch_size개를 무작위로 추출
    def sample(self, batch_size):
        return random.sample(self.items, batch_size)

    # 현재 저장된 경험 개수 반환
    def __len__(self):
        return len(self.items)


# DQNAgent: 행동 선택, 경험 저장, 신경망 학습을 담당하는 클래스
class DQNAgent:
    # DQN 에이전트 초기화
    def __init__(self, rows, cols):
        # 미로의 행과 열 개수 저장
        self.rows = rows
        self.cols = cols
        # 전체 미로 칸 개수 = 신경망 입력 특성 개수
        n_inputs = rows * cols
        # Policy Network: 현재 학습 중인 Q값 예측 신경망
        self.policy_net = QNetwork(n_inputs, NUM_ACTIONS)
        # Target Network: 학습 목표 Q값을 계산하는 별도의 신경망
        self.target_net = QNetwork(n_inputs, NUM_ACTIONS)
        # 초기에는 Target Network와 Policy Network의 가중치를 동일하게 설정
        self.target_net.load_state_dict(self.policy_net.state_dict())
        # Adam 옵티마이저: Policy Network의 가중치를 업데이트
        self.optimizer = torch.optim.Adam(self.policy_net.parameters(), lr=LEARNING_RATE)
        # 과거 경험을 저장할 Replay Memory 생성
        self.memory = ReplayMemory(MEMORY_SIZE)
        # 지금까지 신경망을 업데이트한 횟수
        self.learn_steps = 0

    # 상태 좌표를 One-Hot Encoding으로 변환
    def encode(self, states):
        return encode_batch(states, self.rows, self.cols)

    # 현재 상태에서 가능한 모든 행동의 Q값 계산
    def q_values(self, state):
        # Policy Network를 평가 모드로 설정
        self.policy_net.eval()

        # Q값을 확인할 때는 기울기 계산하지 않음
        with torch.no_grad():
            # 상태를 인코딩한 후 신경망에 입력
            values = self.policy_net(self.encode([state]))
        # squeeze(0): 배치 크기 1인 첫 번째 차원 제거
        return values.squeeze(0)

    # Q값이 가장 높은 행동 선택 (Greedy 정책)
    def best_action(self, state):
        # argmax(): 가장 큰 Q값을 가진 행동의 인덱스 반환
        return int(torch.argmax(self.q_values(state)).item())

    # ε-greedy 정책으로 행동 선택
    # epsilon 확률로 무작위 행동, 나머지 확률로 Q값이 가장 높은 행동 선택
    def choose_action(self, state, epsilon):
        # 0~1 사이 난수가 epsilon보다 작으면 탐험
        if random.random() < epsilon:
            # 무작위 행동 선택 / True: 탐험 행동
            return random.randrange(NUM_ACTIONS), True
        # 가장 높은 Q값을 가진 행동 선택 / False: 활용 행동
        return self.best_action(state), False

    # 에이전트가 경험한 데이터를 Replay Memory에 저장
    def remember(self, state, action, reward, next_state, done):
        self.memory.push(state, action, reward, next_state, done)

    # Replay Memory에서 경험을 추출하여 DQN 신경망 학습
    def learn(self, explain=False):
        # 저장된 경험이 배치 크기보다 적으면 학습하지 않음
        if len(self.memory) < BATCH_SIZE:
            return None

        # Replay Memory에서 경험 64개를 무작위 추출
        batch = self.memory.sample(BATCH_SIZE)
        # 각 경험을 상태, 행동, 보상, 다음 상태, 종료 여부로 분리
        states, actions, rewards, next_states, dones = zip(*batch)
        # 현재 상태와 다음 상태를 One-Hot Encoding으로 변환
        state_batch = self.encode(states)
        next_batch = self.encode(next_states)
        # 행동을 정수형 Tensor로 변환
        # unsqueeze(1): gather()에서 사용할 수 있도록 차원 추가
        action_batch = torch.tensor(actions, dtype=torch.int64).unsqueeze(1)
        # 보상과 종료 여부를 실수형 Tensor로 변환
        reward_batch = torch.tensor(rewards, dtype=torch.float32)
        done_batch = torch.tensor(dones, dtype=torch.float32)
        # Policy Network를 학습 모드로 설정
        self.policy_net.train()
        # 현재 상태에서 선택했던 행동의 Q값만 추출
        # gather(1, action_batch): 각 경험에서 실제 선택한 행동의 Q값 선택
        # squeeze(1): 크기 1인 차원 제거
        predicted = self.policy_net(state_batch).gather(1, action_batch).squeeze(1)
        
        # Target Network를 이용하여 학습 목표값 계산
        # Target Network는 이 과정에서 기울기를 계산하지 않음
        with torch.no_grad():
            # 다음 상태에서 가장 높은 Q값 선택
            next_max = self.target_net(next_batch).max(dim=1).values
            # Bellman Target 계산
            # target = reward + gamma × max Q_target(next_state, action)
            # done=True이면 미래 보상을 더하지 않고 현재 보상만 사용
            targets = reward_batch + GAMMA * next_max * (1.0 - done_batch)

        # MSE 손실: 예측 Q값과 목표 Q값의 차이를 제곱한 평균
        loss = nn.functional.mse_loss(predicted, targets)
        # 이전 학습에서 계산한 기울기 초기화
        self.optimizer.zero_grad()
        # 역전파로 손실에 대한 기울기 계산
        loss.backward()
        # 계산된 기울기를 이용하여 Policy Network 가중치 업데이트
        self.optimizer.step()
        # 신경망 학습 횟수 증가
        self.learn_steps += 1

        # TARGET_UPDATE번 학습할 때마다 Target Network 가중치 갱신
        # Target Network를 일정 기간 고정하여 학습 목표가 자주 바뀌지 않도록 함
        if self.learn_steps % TARGET_UPDATE == 0:
            self.target_net.load_state_dict(self.policy_net.state_dict())

        # explain=True이면 경험 하나의 학습 과정을 출력
        if explain:
            print_one_sample(
                states[0], actions[0], rewards[0], next_states[0], dones[0],
                predicted[0].item(), targets[0].item(),
            )
        # 현재 배치의 손실값 반환
        return float(loss.item())


# 실제 경험 하나를 예시로 Q값 학습 과정을 출력하는 함수
def print_one_sample(state, action, reward, next_state, done, predicted, target):
    print()
    print("----- 신경망 업데이트 한 건 -----")
    print(f"상태 s = {state}")
    print(f"행동 a = {ACTION_NAMES[action]}")
    print(f"보상 r = {reward}")
    print(f"다음 상태 s' = {next_state}")
    print(f"종료 = {done}")

    # 종료 상태에서는 다음 상태의 미래 가치를 계산하지 않음
    if done:
        print("종료 상태라 미래 가치는 0이고, target은 보상 자체다.")
    else:
        print("target = r + gamma * max Q_target(s', a')")

    # 신경망이 예측한 Q값과 학습 목표값 비교
    print(f"신경망이 예측한 Q(s, a) = {predicted:.4f}")
    print(f"target = {target:.4f}")
    print(f"차이 = target - 예측 = {target - predicted:.4f}")
    # 실제 학습에서는 여러 경험의 제곱 오차를 평균하여 손실 계산
    print("이 차이를 제곱한 것이 이 경험의 손실이다.")
    print("backward()가 그 손실을 줄이는 쪽으로 가중치를 고친다.")
    print("--------------------------------")
    print()


# 학습된 Greedy 정책으로 미로를 이동했을 때의 경로 확인
# 탐험 없이 Q가 가장 큰 걸로 움직여 목표까지 감
def follow_policy(agent):
    # 미로 환경 생성
    env = MazeEnv()
    # 미로 초기화 및 시작 상태 반환
    state = env.reset()
    # 이동 경로 저장
    path = [state]
    # 이미 방문한 위치 저장
    seen = {state}
    # 누적 보상
    total_reward = 0

    # 최대 MAX_STEPS번 이동
    for _ in range(MAX_STEPS):
        # 현재 상태에서 Q값이 가장 높은 행동 선택
        action = agent.best_action(state)
        # 선택한 행동을 환경에 적용
        next_state, reward, done = env.step(action)
        # 누적 보상 및 이동 경로 업데이트
        total_reward += reward
        path.append(next_state)

        # 목표에 도착하면 경로, 보상, 성공 여부 반환
        if done:
            return path, total_reward, True

        # 이동하지 못했거나 이미 방문한 위치로 돌아오면 실패 처리
        if next_state == state or next_state in seen:
            return path, total_reward, False

        # 방문 위치 기록 및 현재 상태 변경
        seen.add(next_state)
        state = next_state
    # 최대 이동 횟수에 도달하면 실패 처리
    return path, total_reward, False


# DQN 전체 학습 함수
def train():
    # 실험 재현성을 위한 랜덤 시드 설정
    random.seed(RANDOM_SEED)
    torch.manual_seed(RANDOM_SEED)
    # 미로 환경 생성
    env = MazeEnv()
    # 미로 크기에 맞는 DQN 에이전트 생성
    agent = DQNAgent(env.rows, env.cols)
    # 초기 탐험 확률
    epsilon = EPSILON_START

    # 에피소드별 보상, 성공 여부, 손실 저장
    rewards = []
    successes = []
    losses = []
    # 학습 과정의 예시를 이미 출력했는지 확인
    explained = False

    # 학습 설정 출력
    print("DQN으로 같은 미로를 학습합니다.")
    print("target = r + gamma * max Q_target(s', a')")
    print("손실 = (예측 Q(s, a) - target)^2 의 평균")

    # 신경망 입력 크기 계산
    n_inputs = env.rows * env.cols
    print(f"입력 {n_inputs} -> 은닉 {HIDDEN_SIZE} -> 출력 {NUM_ACTIONS}")
    print(f"gamma={GAMMA}, 학습률={LEARNING_RATE}, 배치={BATCH_SIZE}, 에피소드={EPISODES}")
    print()

    # 지정한 에피소드 수만큼 반복 학습
    for episode in range(1, EPISODES + 1):
        # 현재 에피소드에서 사용할 탐험 확률
        current_epsilon = epsilon
        # 미로 초기화
        state = env.reset()
        # 현재 에피소드의 누적 보상
        total_reward = 0.0
        # 목표 도착 여부
        reached_goal = False
        # 현재 에피소드에서 발생한 손실값 저장
        episode_losses = []

        # 한 에피소드에서 최대 MAX_STEPS번 행동
        for _step in range(1, MAX_STEPS + 1):
            # ε-greedy 정책으로 행동 선택
            action, _explored = agent.choose_action(state, current_epsilon)
            # 선택한 행동을 환경에 적용
            next_state, reward, done = env.step(action)
            # 현재 경험을 Replay Memory에 저장
            agent.remember(state, action, reward, next_state, done)
            # 경험이 충분히 쌓였고 아직 설명을 출력하지 않았다면 예시 출력
            explain = (not explained) and len(agent.memory) >= BATCH_SIZE
            # Replay Memory에서 경험을 추출하여 신경망 학습
            loss = agent.learn(explain=explain)

            # 학습 과정 설명을 출력했다면 다시 출력하지 않도록 설정
            if explain:
                explained = True

            # 학습이 진행되었다면 손실값 저장
            if loss is not None:
                episode_losses.append(loss)

            # 누적 보상 계산
            total_reward += reward
            # 현재 상태를 다음 상태로 변경
            state = next_state
            # 목표에 도착하면 에피소드 종료
            if done:
                reached_goal = True
                break

        # 에피소드의 누적 보상 저장
        rewards.append(total_reward)
        # 성공하면 1, 실패하면 0 저장
        successes.append(1 if reached_goal else 0)

        # 현재 에피소드의 평균 손실 저장
        if episode_losses:
            losses.append(sum(episode_losses) / len(episode_losses))

        # 탐험 확률 감소
        # epsilon이 EPSILON_MIN보다 작아지지 않도록 제한
        epsilon = max(EPSILON_MIN, current_epsilon * EPSILON_DECAY)

        # 50에피소드마다 최근 학습 결과 출력
        if episode % LOG_EVERY == 0:
            # 최근 50개 에피소드의 평균 보상
            recent_reward = sum(rewards[-LOG_EVERY:]) / LOG_EVERY
            # 최근 50개 에피소드의 성공률
            recent_success = sum(successes[-LOG_EVERY:]) / LOG_EVERY

            # 최근 손실값의 평균
            if losses:
                recent_loss = sum(losses[-LOG_EVERY:]) / min(LOG_EVERY, len(losses))
            else:
                recent_loss = 0.0

            # 학습 진행 상황 출력
            print(
                f"에피소드 {episode:4d} | "
                f"최근 평균 보상 {recent_reward:7.1f} | "
                f"성공률 {recent_success * 100:5.1f}% | "
                f"평균 손실 {recent_loss:7.3f} | "
                f"엡실론 {current_epsilon:.3f}"
            )

    # 학습된 Greedy 정책으로 실제 목표 도착 여부 확인
    path, total_reward, reached = follow_policy(agent)

    print()
    # Replay Memory에 저장된 경험 개수 출력
    print(f"경험 버퍼에 남은 걸음: {len(agent.memory)}개")

    # 목표 도착 여부에 따른 결과 출력
    if reached:
        print(f"탐욕 정책은 목표까지 {len(path) - 1}걸음, 보상 합 {total_reward} 입니다.")
    else:
        print("탐욕 정책이 목표에 도착하지 못했습니다.")
        print("EPISODES를 늘리거나 EPSILON_DECAY를 1에 더 가깝게 바꿔 보세요.")
    # 학습된 에이전트와 학습 기록 반환
    return agent, rewards, successes


# 학습된 DQN 에이전트의 이동 과정을 Pygame으로 시각화
def watch(agent):
    import pygame

    # 미로 화면을 구성하는 색상, 함수, 이동 시간 설정 불러오기
    from maze_game import (
        COLOR_AGENT,
        COLOR_BG,
        COLOR_GOOD,
        COLOR_MUTED,
        COLOR_PANEL,
        COLOR_TEXT,
        MOVE_DELAY_MS,
        STAGE_HOLD_MS,
        blit_lines,
        draw_maze,
        make_font,
        panel_rect,
        window_size,
    )

    # Pygame 초기화
    pygame.init()

    try:
        # 미로 환경 생성
        env = MazeEnv()
        # 미로 크기에 맞게 화면 생성
        screen = pygame.display.set_mode(window_size(env, 760))
        # 게임 창 제목 설정
        pygame.display.set_caption("DQN 미로 에이전트")
        # 화면 갱신 속도 관리
        clock = pygame.time.Clock()
        # 화면에 사용할 글꼴 설정
        body_font = make_font(17)
        cell_font = make_font(16, bold=True)

        # 시각화 시작 또는 재시작 시 사용할 상태 초기화 함수
        def begin():
            # 미로 초기화
            env.reset()
            return {
                "trail": [env.pos],             # 에이전트가 지나온 경로
                "seen": {env.pos},              # 이미 방문한 위치
                "steps": 0,                     # 현재까지 이동한 횟수
                "total_reward": 0,              # 누적 보상
                "finished": False,              # 이동 종료 여부
                "paused": False,                # 일시정지 여부
                "elapsed": 0,                   # 마지막 이동 이후 경과 시간
                "hold": 0,                      # 종료 후 화면 유지 시간
                "message": "학습된 정책으로 이동합니다.",
            }

        # 시각화 상태 초기화
        play_state = begin()
        # 게임 실행 여부
        running = True

        # 사용자가 종료할 때까지 반복
        while running:
            # 초당 최대 60프레임으로 제한하고 경과 시간(ms) 계산
            dt = clock.tick(60)

            # 키보드 및 창 닫기 이벤트 처리
            for event in pygame.event.get():
                # 창 닫기 버튼을 누르면 종료
                if event.type == pygame.QUIT:
                    running = False

                # 키보드 입력 처리
                elif event.type == pygame.KEYDOWN:
                    # ESC: 프로그램 종료
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    # R: 미로 이동 과정 처음부터 다시 시작
                    elif event.key == pygame.K_r:
                        play_state = begin()
                    # SPACE: 일시정지 또는 재개
                    elif event.key == pygame.K_SPACE:
                        play_state["paused"] = not play_state["paused"]

            # 미로의 각 이동 가능한 칸에서 에이전트가 선택할 행동 계산
            # 화면에 행동 방향을 화살표로 표시하기 위해 사용
            arrows = {}
            for cell in env.walkable_cells():
                arrows[cell] = agent.best_action(cell)

            # 이동이 끝나지 않았고 일시정지 상태가 아니라면 에이전트 이동
            if not play_state["finished"] and not play_state["paused"]:
                # 이전 프레임부터 경과한 시간 누적
                play_state["elapsed"] += dt

                # 지정한 이동 간격에 도달하면 한 칸 이동
                if play_state["elapsed"] >= MOVE_DELAY_MS:
                    # 경과 시간 초기화
                    play_state["elapsed"] = 0
                    # 이동 전 위치 저장
                    before = env.pos
                    # 현재 위치에서 Q값이 가장 높은 행동 선택
                    action = agent.best_action(before)
                    # 선택한 행동을 환경에 적용
                    _state, reward, done = env.step(action)
                    # 이동 경로 기록
                    play_state["trail"].append(env.pos)
                    # 이동 횟수 증가
                    play_state["steps"] += 1
                    # 누적 보상 계산
                    play_state["total_reward"] += reward

                    # 목표에 도착하면 이동 종료
                    if done:
                        play_state["finished"] = True
                        play_state["message"] = "목표에 도착했습니다."

                    # 이동 전후 위치가 같다면 벽에 막힌 것으로 처리
                    elif env.pos == before:
                        play_state["finished"] = True
                        play_state["message"] = "벽에 막혔습니다."

                    # 이미 방문한 위치로 돌아오면 반복 경로로 판단
                    elif env.pos in play_state["seen"]:
                        play_state["finished"] = True
                        play_state["message"] = "같은 길로 돌아왔습니다."

                    # 최대 이동 횟수에 도달하면 종료
                    elif play_state["steps"] >= MAX_STEPS:
                        play_state["finished"] = True
                        play_state["message"] = "걸음 제한에 도달했습니다."

                    # 정상적으로 이동했다면 방문 위치 기록
                    else:
                        play_state["seen"].add(env.pos)

            # 이동이 종료되었고 일시정지 상태가 아니라면 종료 화면 유지
            elif play_state["finished"] and not play_state["paused"]:
                # 종료 후 경과 시간 누적
                play_state["hold"] += dt

                # 지정한 시간이 지나면 미로 이동 다시 시작
                if play_state["hold"] >= STAGE_HOLD_MS:
                    play_state = begin()

            # 현재 위치에서 가능한 모든 행동의 Q값 계산
            values = agent.q_values(env.pos)
            # 목표에 도착하지 않았다면 Q값이 가장 높은 행동 선택
            planned = None if env.pos == env.goal else agent.best_action(env.pos)
            # 화면에 표시할 행동별 Q값 정보 저장
            q_lines = []

            # 모든 행동의 Q값을 확인
            for action in range(NUM_ACTIONS):
                # 현재 행동의 Q값
                value = float(values[action].item())
                # 현재 행동이 가장 높은 Q값을 가진 행동인지 확인
                chosen = action == planned
                # 선택한 행동은 강조 색상으로 표시
                color = COLOR_GOOD if chosen else COLOR_TEXT
                # 선택한 행동에는 '선택' 문구 추가
                mark = "  선택" if chosen else ""
                # 행동 이름, Q값, 선택 여부를 화면 출력용 리스트에 저장
                q_lines.append((f"{ACTION_NAMES[action]}  {value:8.2f}{mark}", color))

            # 현재 시각화 상태에 따른 안내 문구 설정
            if play_state["finished"]:
                pause_text = "잠시 후 다시 재생"
            elif play_state["paused"]:
                pause_text = "일시정지 중"
            else:
                pause_text = "재생 중"

            # 화면 배경색 설정
            screen.fill(COLOR_BG)
            # 오른쪽 정보 패널의 위치와 크기 계산
            panel = panel_rect(screen, env)
            # 정보 패널 배경 그리기
            pygame.draw.rect(screen, COLOR_PANEL, panel, border_radius=10)
            # 목표에 도착하면 에이전트 색상을 변경
            agent_color = COLOR_GOOD if env.pos == env.goal else COLOR_AGENT
            # 미로, 이동 경로, 행동 방향, 에이전트 그리기
            draw_maze(screen, env, play_state["trail"], arrows, agent_color, cell_font)

            # 정보 패널에 표시할 기본 내용
            lines = [
                "DQN 학습 결과",
                "",
                f"상태  {env.pos}",
                f"걸음  {play_state['steps']}",
                f"보상 합  {play_state['total_reward']}",
                "",
                ("지금 칸의 Q값", COLOR_MUTED),
            ]

            # 행동별 Q값 정보 추가
            lines.extend(q_lines)
            # 이동 상태 및 키보드 조작 안내 추가
            lines.extend([
                "",
                play_state["message"],
                (pause_text, COLOR_MUTED),
                "",
                ("스페이스  일시정지", COLOR_MUTED),
                ("R  이 판 다시", COLOR_MUTED),
                ("ESC  종료", COLOR_MUTED),
            ])

            # 정보 패널에 텍스트 출력
            blit_lines(screen, body_font, lines, panel.x + 16, panel.y + 14)
            # 지금까지 그린 화면을 실제 게임 창에 표시
            pygame.display.flip()

    finally:
        # 시각화 종료 시 Pygame 자원 정리
        pygame.quit()


# 전체 프로그램 실행 함수
def main():
    # DQN 학습 실행
    # agent: 학습된 에이전트
    # _rewards, _successes: 학습 기록 (현재 main에서는 별도로 사용하지 않음)
    agent, _rewards, _successes = train()

    print()
    print("학습이 끝났습니다. 창에는 학습된 정책만 보여 줍니다.")
    print("스페이스로 멈추고, R로 다시 보고, ESC로 닫습니다.")

    # 학습된 에이전트의 이동 과정을 Pygame으로 시각화
    try:
        watch(agent)

    # Pygame 또는 시각화에 필요한 모듈을 불러오지 못한 경우
    except ImportError:
        print("pygame이 없어 화면 재생을 열지 못했습니다.")


# 현재 파일을 직접 실행했을 때만 main() 실행
if __name__ == "__main__":
    main()