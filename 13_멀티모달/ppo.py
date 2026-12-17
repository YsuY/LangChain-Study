import os
import random
import sys
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import torch
from torch import nn
# Categorical: Actor가 출력한 행동별 점수를 확률 분포로 변환하고 행동을 선택할 때 사용
from torch.distributions import Categorical
from maze_env import ACTION_NAMES, MazeEnv, NUM_ACTIONS


# PPO 학습 설정
GAMMA = 0.95            # 할인율: 미래 보상을 현재 가치에 얼마나 반영할지 결정
GAE_LAMBDA = 0.95       # GAE의 lambda: Advantage 계산 시 미래 정보의 반영 정도 조절
MAX_STEPS = 40          # 한 에피소드의 최대 이동 횟수
REWARD_SCALE = 0.01     # 학습에 사용하는 보상을 원래 보상의 0.01배로 조정
ROLLOUT_STEPS = 512     # 정책을 업데이트하기 전에 수집할 최소 경험 개수
UPDATE_EPOCHS = 4      # 수집한 경험으로 정책을 반복 학습하는 횟수
NUM_UPDATES = 80        # 전체 PPO 업데이트 횟수
LEARNING_RATE = 1e-3    # 학습률: 0.001
HIDDEN_SIZE = 64        # 공통 은닉층 뉴런 개수
CLIP_EPS = 0.2          # PPO Clipping 범위: 1 ± 0.2 → 0.8~1.2
VALUE_COEF = 0.5       # Critic 손실에 적용할 가중치
ENTROPY_COEF = 0.01    # 엔트로피 보너스에 적용할 가중치
LOG_EVERY = 5          # 5번 업데이트할 때마다 학습 결과 출력
RANDOM_SEED = 1        # 실험 재현성을 위한 랜덤 시드


def encode_batch(states, rows, cols):
    encoded = torch.zeros(len(states), rows * cols)
    for index, (row, col) in enumerate(states):
        encoded[index, row * cols + col] = 1.0
    return encoded


# Actor-Critic 신경망
# DQN은 행동별 Q값을 출력하지만, PPO는 Actor의 행동 점수와 Critic의 상태 가치를 함께 출력
class ActorCritic(nn.Module):
    def __init__(self, n_inputs, n_actions):
        super().__init__()
        # Actor와 Critic이 공유하는 은닉층
        self.body = nn.Sequential(
            nn.Linear(n_inputs, HIDDEN_SIZE),
            nn.ReLU(),
        )
        # Actor: 행동별 점수(logits) 출력
        self.policy = nn.Linear(HIDDEN_SIZE, n_actions)
        # Critic: 현재 상태의 가치 V(s) 출력
        self.value = nn.Linear(HIDDEN_SIZE, 1)

    def forward(self, state_batch):
        # 입력 상태에서 공통 특징 추출
        hidden = self.body(state_batch)
        # Actor의 행동별 점수 계산
        logits = self.policy(hidden)
        # Critic의 상태 가치 계산
        # squeeze(-1): 마지막 크기 1인 차원 제거
        value = self.value(hidden).squeeze(-1)
        return logits, value


# PPOAgent: 행동 선택, 상태 가치 예측, PPO 정책 업데이트를 담당하는 클래스
class PPOAgent:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        # Actor와 Critic을 하나의 신경망으로 생성
        self.net = ActorCritic(rows * cols, NUM_ACTIONS)
        # Actor와 Critic의 공통 파라미터를 Adam으로 학습
        self.optimizer = torch.optim.Adam(self.net.parameters(), lr=LEARNING_RATE)

    def encode(self, states):
        return encode_batch(states, self.rows, self.cols)

    # 현재 정책의 행동 확률에 따라 행동 선택
    # DQN의 ε-greedy와 달리 PPO는 확률 분포에서 행동을 샘플링
    def act(self, state):
        self.net.eval()
        with torch.no_grad():
            # Actor의 행동 점수와 Critic의 상태 가치 계산
            logits, value = self.net(self.encode([state]))
            # 행동별 점수를 확률 분포로 변환
            distribution = Categorical(logits=logits)
            # 행동 확률에 따라 행동 선택
            action = distribution.sample()
            # 선택한 행동의 로그 확률 저장
            # 이후 PPO에서 기존 정책과 새로운 정책의 확률 비율을 계산할 때 사용
            log_prob = distribution.log_prob(action)
        # 선택한 행동, 로그 확률, 상태 가치 반환
        return int(action.item()), float(log_prob.item()), float(value.item())

    # Critic이 예측한 현재 상태의 가치 V(s) 반환
    # 에피소드가 시간 제한으로 끝났을 때 미래 가치 추정에 사용
    def value_of(self, state):
        self.net.eval()
        with torch.no_grad():
            _logits, value = self.net(self.encode([state]))
        return float(value.item())

    # 가장 높은 행동 점수를 가진 행동 선택
    # 학습할 때는 확률적으로 선택하지만, 평가할 때는 Greedy 정책 사용
    def best_action(self, state):
        self.net.eval()
        with torch.no_grad():
            logits, _value = self.net(self.encode([state]))
        return int(torch.argmax(logits, dim=1).item())

    # 현재 상태에서 행동별 선택 확률과 상태 가치 반환
    # Pygame 화면에 Q값 대신 행동 확률과 V(s)를 표시하기 위해 사용
    def action_probs(self, state):
        self.net.eval()
        with torch.no_grad():
            logits, value = self.net(self.encode([state]))
            # softmax(): 행동별 logits를 합이 1인 확률로 변환
            probabilities = torch.softmax(logits, dim=1).squeeze(0)
        return probabilities, float(value.item())

    # PPO 정책 업데이트
    # 수집한 경험을 사용해 Actor와 Critic을 함께 학습
    def update(self, steps, explain=False):
        # 경험에서 현재 상태, 행동, 기존 정책의 로그 확률 추출
        states = self.encode([step["state"] for step in steps])
        actions = torch.tensor([step["action"] for step in steps], dtype=torch.int64)
        old_log_probs = torch.tensor([step["log_prob"] for step in steps], dtype=torch.float32)

        # Critic 학습에 사용할 Return과 Actor 학습에 사용할 Advantage 추출
        returns = torch.tensor([step["return"] for step in steps], dtype=torch.float32)
        advantages = torch.tensor([step["advantage"] for step in steps], dtype=torch.float32)

        # Advantage 정규화: 평균 0, 표준편차 1에 가깝게 변환
        # Advantage의 크기가 지나치게 달라지는 것을 줄여 학습 안정성 개선
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)

        self.net.train()
        policy_loss_value = 0.0
        value_loss_value = 0.0
        explained = False

        # 같은 Rollout 데이터를 UPDATE_EPOCHS번 반복 학습
        for _epoch in range(UPDATE_EPOCHS):
            # 현재 정책의 행동 점수와 상태 가치 계산
            logits, values = self.net(states)
            distribution = Categorical(logits=logits)

            # 현재 정책에서 실제 선택했던 행동의 로그 확률 계산
            log_probs = distribution.log_prob(actions)

            # Probability Ratio 계산
            # ratio = 새로운 정책의 행동 확률 / 기존 정책의 행동 확률
            # 로그 확률의 차이에 exp()를 적용하여 확률 비율 계산
            ratio = torch.exp(log_probs - old_log_probs)

            # Clipping을 적용하지 않은 원래 PPO 목적함수
            unclipped = ratio * advantages

            # ratio를 0.8~1.2 범위로 제한한 목적함수
            # 좋은 행동의 확률이 지나치게 증가하거나 나쁜 행동의 확률이 지나치게 감소하는 방향의 개선을 제한
            clipped = torch.clamp(ratio, 1.0 - CLIP_EPS, 1.0 + CLIP_EPS) * advantages

            # PPO Clipped Objective
            # 원래 값과 Clipping 값 중 작은 값을 선택
            # PyTorch는 손실을 최소화하므로 앞에 음수(-) 적용
            policy_loss = -torch.min(unclipped, clipped).mean()

            # Critic 손실: 예측한 상태 가치와 Return의 차이를 제곱한 평균
            value_loss = nn.functional.mse_loss(values, returns)

            # 엔트로피: 행동 선택 확률이 얼마나 다양하게 분포되어 있는지 나타내는 값
            # 엔트로피가 높을수록 여러 행동을 탐색하는 경향이 커짐
            entropy = distribution.entropy().mean()

            # 전체 손실 = Actor 손실 + Critic 손실 - 엔트로피 보너스
            # VALUE_COEF: Critic 손실 가중치
            # ENTROPY_COEF: 탐험을 유도하는 엔트로피 보너스 가중치
            loss = policy_loss + VALUE_COEF * value_loss - ENTROPY_COEF * entropy

            self.optimizer.zero_grad()
            loss.backward()

            # Gradient Clipping: 기울기 크기가 0.5를 초과하면 크기를 제한
            nn.utils.clip_grad_norm_(self.net.parameters(), 0.5)
            self.optimizer.step()

            # 현재 업데이트의 Actor, Critic 손실 저장
            policy_loss_value = float(policy_loss.item())
            value_loss_value = float(value_loss.item())

            # 첫 번째 업데이트에서 PPO 확률 비율 계산 예시 출력
            if explain and not explained:
                print_one_ratio(steps[0], ratio[0].item(), advantages[0].item())
                explained = True

        return policy_loss_value, value_loss_value


# GAE(Generalized Advantage Estimation) 계산
# 각 행동이 Critic의 예상보다 얼마나 좋은 결과를 만들었는지 계산
def returns_for_episode(episode_steps, bootstrap):
    # 마지막 단계부터 역순으로 Advantage 계산
    advantage = 0.0
    # 에피소드 마지막 상태의 추정 가치
    next_value = bootstrap
    computed = []

    for step in reversed(episode_steps):
        # TD Error 계산
        # delta = 실제 보상 + 할인된 다음 상태 가치 - 현재 상태 가치
        delta = step["reward"] + GAMMA * next_value - step["value"]

        # GAE 계산
        # A_t = delta_t + gamma * lambda * A_(t+1)
        # 현재 TD Error와 미래 Advantage를 결합
        advantage = delta + GAMMA * GAE_LAMBDA * advantage
        computed.append(advantage)

        # 이전 시점의 계산에 사용할 다음 상태 가치 갱신
        next_value = step["value"]

    # 역순으로 계산한 Advantage를 원래 시간 순서로 변경
    computed.reverse()

    for step, advantage in zip(episode_steps, computed):
        # Actor 학습에 사용할 Advantage 저장
        step["advantage"] = advantage
        # Critic 학습에 사용할 Return 계산
        # Return = Advantage + 현재 상태 가치
        step["return"] = advantage + step["value"]

    return episode_steps


# 하나의 에피소드를 실행하여 PPO 학습에 사용할 경험 수집
def run_episode(agent, env):
    state = env.reset()
    episode_steps = []
    total_reward = 0.0
    reached = False

    for _step in range(MAX_STEPS):
        # 현재 정책에 따라 행동 선택
        # 행동과 함께 기존 정책의 로그 확률, Critic의 상태 가치 수집
        action, log_prob, value = agent.act(state)
        next_state, reward, done = env.step(action)

        # PPO는 기존 정책의 행동 확률이 필요하므로 log_prob도 저장
        episode_steps.append({
            "state": state,
            "action": action,
            "log_prob": log_prob,
            "reward": reward * REWARD_SCALE,
            "value": value,
        })

        # 출력용 보상은 원래 크기로 누적
        total_reward += reward
        state = next_state

        if done:
            reached = True
            break

    # 목표에 도착했다면 더 이상 미래 보상이 없으므로 bootstrap=0
    if reached:
        bootstrap = 0.0
    else:
        # 최대 이동 횟수로 종료됐다면 Critic의 상태 가치로 미래 보상 추정
        bootstrap = agent.value_of(state)

    # 수집한 경험으로 GAE와 Return 계산
    returns_for_episode(episode_steps, bootstrap)

    return episode_steps, total_reward, reached


# PPO의 확률 비율과 Advantage 계산 과정을 예시로 출력
def print_one_ratio(step, ratio, advantage):
    print()
    print("----- PPO 업데이트 한 건 -----")
    print(f"상태 s = {step['state']}")
    print(f"행동 a = {ACTION_NAMES[step['action']]}")
    print(f"보상 r = {step['reward'] / REWARD_SCALE:.0f}")
    print("학습할 때는 이 보상을 100으로 나눈 값을 쓴다.")
    print(f"가치 목표 = {step['return'] / REWARD_SCALE:.4f}")
    print(f"수집할 때의 V(s) = {step['value'] / REWARD_SCALE:.4f}")
    print(f"이득 A = {step['advantage'] / REWARD_SCALE:.4f}")
    print("학습 전에 이득은 평균 0, 표준편차 1로 맞춘다.")
    print(f"맞춘 뒤의 이득 = {advantage:.4f}")
    print(f"ratio = π_new / π_old = {ratio:.4f}")
    print(f"clip 구간 = {1.0 - CLIP_EPS:.2f} ~ {1.0 + CLIP_EPS:.2f}")

    # Advantage가 양수이면 좋은 행동이므로 선택 확률 증가 방향으로 학습
    if advantage > 0:
        print("이득이 양수이므로 이 행동의 확률을 올리되, ratio가 상한을 넘으면 더 올리지 않는다.")
    else:
        # Advantage가 음수이면 나쁜 행동이므로 선택 확률 감소 방향으로 학습
        print("이득이 음수이므로 이 행동의 확률을 내리되, ratio가 하한보다 작으면 더 내리지 않는다.")

    print("------------------------------")
    print()


def follow_policy(agent):
    env = MazeEnv()
    state = env.reset()
    path = [state]
    seen = {state}
    total_reward = 0

    for _ in range(MAX_STEPS):
        action = agent.best_action(state)
        next_state, reward, done = env.step(action)
        total_reward += reward
        path.append(next_state)

        if done:
            return path, total_reward, True
        if next_state == state or next_state in seen:
            return path, total_reward, False

        seen.add(next_state)
        state = next_state

    return path, total_reward, False


# PPO 전체 학습 함수
def train():
    random.seed(RANDOM_SEED)
    torch.manual_seed(RANDOM_SEED)
    env = MazeEnv()
    agent = PPOAgent(env.rows, env.cols)

    explained = False
    finished_updates = 0
    recent_rewards = []
    recent_successes = []

    print("PPO로 같은 미로를 학습합니다.")
    print("한 걸음의 차이 delta = r + gamma * V(s') - V(s)")
    print("이득 A = delta + gamma * lambda * 다음 이득")
    print("ratio = π_new(a|s) / π_old(a|s)")
    print("정책 손실 = -min(ratio * A, clip(ratio) * A)")
    print(f"입력 {env.rows * env.cols} -> 은닉 {HIDDEN_SIZE} -> 정책 {NUM_ACTIONS}개, 가치 1개")
    print(
        f"gamma={GAMMA}, lambda={GAE_LAMBDA}, clip={CLIP_EPS}, 학습률={LEARNING_RATE}, "
        f"보상 배율={REWARD_SCALE}, 수집={ROLLOUT_STEPS}걸음, 업데이트={NUM_UPDATES}회"
    )
    print()

    # DQN은 에피소드마다 학습하지만, 이 PPO는 일정량의 경험을 수집한 뒤 정책 업데이트
    for update_index in range(1, NUM_UPDATES + 1):
        # 이번 업데이트에 사용할 Rollout 데이터
        steps = []
        rollout_rewards = []
        rollout_successes = []

        # 경험이 최소 ROLLOUT_STEPS개 쌓일 때까지 에피소드 반복 실행
        while len(steps) < ROLLOUT_STEPS:
            episode_steps, total_reward, reached = run_episode(agent, env)
            steps.extend(episode_steps)
            rollout_rewards.append(total_reward)
            rollout_successes.append(1 if reached else 0)

        # 수집한 경험으로 PPO 정책과 가치함수 업데이트
        policy_loss, value_loss = agent.update(steps, explain=not explained)
        explained = True
        finished_updates = update_index

        # 최근 학습 결과 저장
        recent_rewards.extend(rollout_rewards)
        recent_successes.extend(rollout_successes)

        # 5번 업데이트할 때마다 최근 20개 에피소드의 학습 결과 출력
        if update_index % LOG_EVERY == 0:
            window = recent_rewards[-20:]
            success_window = recent_successes[-20:]

            print(
                f"업데이트 {update_index:3d} | "
                f"최근 평균 보상 {sum(window) / len(window):7.1f} | "
                f"성공률 {sum(success_window) / len(success_window) * 100:5.1f}% | "
                f"정책 손실 {policy_loss:7.3f} | "
                f"가치 손실 {value_loss:7.3f}"
            )

    # 학습된 정책에서 가장 확률이 높은 행동만 선택해 목표 도착 여부 확인
    path, total_reward, reached = follow_policy(agent)

    print()
    print(f"업데이트 횟수: {finished_updates}")

    if reached:
        print(f"확률이 가장 큰 행동만 고르면 목표까지 {len(path) - 1}걸음, 보상 합 {total_reward} 입니다.")
    else:
        print("학습된 정책이 목표에 도착하지 못했습니다.")
        print("NUM_UPDATES를 늘리거나 ENTROPY_COEF를 조금 키워 보세요.")

    return agent


# 학습된 PPO 에이전트의 이동 과정을 Pygame으로 시각화
def watch(agent):
    import pygame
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

    pygame.init()

    try:
        env = MazeEnv()
        screen = pygame.display.set_mode(window_size(env))
        pygame.display.set_caption("PPO 미로 에이전트")
        clock = pygame.time.Clock()
        body_font = make_font(17)
        cell_font = make_font(16, bold=True)

        def begin():
            env.reset()
            return {
                "trail": [env.pos],
                "seen": {env.pos},
                "steps": 0,
                "total_reward": 0,
                "finished": False,
                "paused": False,
                "elapsed": 0,
                "hold": 0,
                "message": "학습된 정책으로 이동합니다.",
            }

        play_state = begin()
        running = True

        while running:
            dt = clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        play_state = begin()
                    elif event.key == pygame.K_SPACE:
                        play_state["paused"] = not play_state["paused"]

            arrows = {cell: agent.best_action(cell) for cell in env.walkable_cells()}

            if not play_state["finished"] and not play_state["paused"]:
                play_state["elapsed"] += dt

                if play_state["elapsed"] >= MOVE_DELAY_MS:
                    play_state["elapsed"] = 0
                    before = env.pos
                    action = agent.best_action(before)
                    _state, reward, done = env.step(action)
                    play_state["trail"].append(env.pos)
                    play_state["steps"] += 1
                    play_state["total_reward"] += reward

                    if done:
                        play_state["finished"] = True
                        play_state["message"] = "목표에 도착했습니다."
                    elif env.pos == before:
                        play_state["finished"] = True
                        play_state["message"] = "벽에 막혔습니다."
                    elif env.pos in play_state["seen"]:
                        play_state["finished"] = True
                        play_state["message"] = "같은 길로 돌아왔습니다."
                    elif play_state["steps"] >= MAX_STEPS:
                        play_state["finished"] = True
                        play_state["message"] = "걸음 제한에 도달했습니다."
                    else:
                        play_state["seen"].add(env.pos)

            elif play_state["finished"] and not play_state["paused"]:
                play_state["hold"] += dt
                if play_state["hold"] >= STAGE_HOLD_MS:
                    play_state = begin()

            # DQN에서는 Q값을 표시했지만, PPO에서는 행동별 선택 확률과 상태 가치를 표시
            probabilities, state_value = agent.action_probs(env.pos)
            planned = None if env.pos == env.goal else agent.best_action(env.pos)
            prob_lines = []

            # 각 행동의 선택 확률을 화면에 표시할 문자열로 변환
            for action in range(NUM_ACTIONS):
                probability = float(probabilities[action].item())
                chosen = action == planned
                color = COLOR_GOOD if chosen else COLOR_TEXT
                mark = "  선택" if chosen else ""
                prob_lines.append((f"{ACTION_NAMES[action]}  {probability:6.2f}{mark}", color))

            if play_state["finished"]:
                pause_text = "잠시 후 다시 재생"
            elif play_state["paused"]:
                pause_text = "일시정지 중"
            else:
                pause_text = "재생 중"

            screen.fill(COLOR_BG)
            panel = panel_rect(screen, env)
            pygame.draw.rect(screen, COLOR_PANEL, panel, border_radius=10)
            agent_color = COLOR_GOOD if env.pos == env.goal else COLOR_AGENT
            draw_maze(screen, env, play_state["trail"], arrows, agent_color, cell_font)

            lines = [
                "PPO 학습 결과",
                "",
                f"상태  {env.pos}",
                f"걸음  {play_state['steps']}",
                f"보상 합  {play_state['total_reward']}",
                # Critic의 상태 가치 V(s)를 원래 보상 크기로 환산해 표시
                f"가치 V  {state_value / REWARD_SCALE:8.2f}",
                "",
                ("지금 칸의 행동 확률", COLOR_MUTED),
            ]

            lines.extend(prob_lines)
            lines.extend([
                "",
                play_state["message"],
                (pause_text, COLOR_MUTED),
                "",
                ("스페이스  일시정지", COLOR_MUTED),
                ("R  이 판 다시", COLOR_MUTED),
                ("ESC  종료", COLOR_MUTED),
            ])

            blit_lines(screen, body_font, lines, panel.x + 16, panel.y + 14)
            pygame.display.flip()

    finally:
        pygame.quit()

def main():
    agent = train()
    print()
    print("학습이 끝났습니다. 창에는 학습된 정책만 보여 줍니다.")
    print("스페이스로 멈추고, R로 다시 보고, ESC로 닫습니다.")

    try:
        watch(agent)
    except ImportError:
        print("pygame이 없어 화면 재생을 열지 못했습니다.")

if __name__ == "__main__":
    main()