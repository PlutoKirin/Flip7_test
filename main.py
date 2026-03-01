from game_engine import Flip7Engine
from strategies import random_strategy, fixed_n_strategy

# 测试参数配置
SIMULATION_COUNT = 10000
TARGET_N = 7 # 观测玩家固定抽 TARGET_N 张数字牌

def main():
    # 初始化玩家配置
    players_config = [
        {
            'id': 'Player 1 (Fixed N)',
            'strategy': lambda p, state: fixed_n_strategy(p, state, TARGET_N)
        },
        {
            'id': 'Player 2 (Random)',
            'strategy': random_strategy
        },
        {
            'id': 'Player 3 (Random)',
            'strategy': random_strategy
        }
    ]

    engine = Flip7Engine(players_config)
    
    wins = {p['id']: 0 for p in players_config}
    total_rounds = 0
    
    print(f"开始 {SIMULATION_COUNT} 局蒙特卡洛模拟...")
    print(f"Player 1 策略：固定目标 {TARGET_N} 张数字牌\n")

    for _ in range(SIMULATION_COUNT):
        winner_id, rounds_played = engine.play_game()
        wins[winner_id] += 1
        total_rounds += rounds_played

    # 打印统计结果
    print("=== 测试结果 ===")
    for p_id, win_count in wins.items():
        win_rate = (win_count / SIMULATION_COUNT) * 100
        print(f"{p_id} 胜场: {win_count} | 胜率: {win_rate:.2f}%")
        
    avg_rounds = total_rounds / SIMULATION_COUNT
    print(f"\n平均每局游戏回合数: {avg_rounds:.1f} 回合")

if __name__ == "__main__":
    main()