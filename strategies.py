import random

def random_strategy(player, game_state):
    """纯随机策略：50%概率拿牌，50%概率停牌"""
    return random.choice(['hit', 'stay'])

def fixed_n_strategy(player, game_state, target_n):
    """固定抽 n 张数字牌策略：只要面前的数字牌不到 n 张，就无脑拿牌"""
    number_cards_count = len([c for c in player['cards'] if c['type'] == 'number'])
    
    if number_cards_count < target_n:
        return 'hit'
    else:
        return 'stay'