import random

class Flip7Engine:
    def __init__(self, players_config):
        self.players = players_config
        self.deck = []
        self.reset_game()

    def reset_game(self):
        """重置整局游戏状态"""
        for p in self.players:
            p['total_score'] = 0
        self.build_deck()

    def build_deck(self):
        """构建 94 张的牌库"""
        self.deck = []
        # 添加数字牌 (12张12，11张11... 1张1，1张0)
        for i in range(1, 13):
            self.deck.extend([{'type': 'number', 'value': i}] * i)
        self.deck.append({'type': 'number', 'value': 0})
        
        # 添加修饰牌
        for val in [2, 4, 6, 8, 10]:
            self.deck.append({'type': 'modifier', 'value': val})
        self.deck.append({'type': 'modifier', 'value': 'x2'})
        
        # 添加行动牌
        self.deck.extend([{'type': 'action', 'name': 'second_chance'}] * 3)
        self.deck.extend([{'type': 'action', 'name': 'freeze'}] * 3)
        self.deck.extend([{'type': 'action', 'name': 'flip_three'}] * 3) # 为简化V1，flip_three 暂作普通发牌处理或跳过
        
        random.shuffle(self.deck)

    def draw_card(self):
        """抽牌，如果牌堆空了需要重新洗牌（这里为了简化模拟，牌库空了直接重置）"""
        if not self.deck:
            self.build_deck()
        return self.deck.pop()

    def calculate_round_score(self, cards):
        """计算单轮得分"""
        num_sum = sum([c['value'] for c in cards if c['type'] == 'number'])
        
        # 处理 x2 和加分修饰牌
        has_x2 = any(c['type'] == 'modifier' and c['value'] == 'x2' for c in cards)
        if has_x2:
            num_sum *= 2
            
        modifier_sum = sum([c['value'] for c in cards if c['type'] == 'modifier' and isinstance(c['value'], int)])
        total = num_sum + modifier_sum
        
        # 判断 Flip 7 奖励
        unique_numbers = set([c['value'] for c in cards if c['type'] == 'number'])
        if len(unique_numbers) >= 7:
            total += 15
            
        return total

    def play_round(self):
        """运行一个回合"""
        for p in self.players:
            p['cards'] = []
            p['active'] = True
            p['busted'] = False
            p['has_second_chance'] = False
            # 初始发一张牌
            p['cards'].append(self.draw_card())

        round_active = True
        
        while round_active:
            round_active = False
            for p in self.players:
                if not p['active']:
                    continue
                
                # 调用玩家策略
                action = p['strategy'](p, self)
                
                if action == 'hit':
                    round_active = True
                    new_card = self.draw_card()
                    
                    # 结算特殊行动牌
                    if new_card['type'] == 'action':
                        if new_card['name'] == 'second_chance':
                            p['has_second_chance'] = True
                        elif new_card['name'] == 'freeze':
                            p['active'] = False # 被冻结，强制停牌
                        p['cards'].append(new_card)
                        continue

                    # 检查是否爆牌 (抽到重复的数字牌)
                    if new_card['type'] == 'number':
                        existing_numbers = [c['value'] for c in p['cards'] if c['type'] == 'number']
                        if new_card['value'] in existing_numbers:
                            if p['has_second_chance']:
                                # 消耗第二次机会，不爆牌
                                p['has_second_chance'] = False
                            else:
                                # 爆牌出局
                                p['busted'] = True
                                p['active'] = False
                                p['cards'].append(new_card)
                                continue
                                
                    p['cards'].append(new_card)
                    
                    # 检查是否达成 Flip 7
                    unique_numbers = set([c['value'] for c in p['cards'] if c['type'] == 'number'])
                    if len(unique_numbers) >= 7:
                        p['active'] = False # 达成 Flip 7 自动结束本轮
                        
                elif action == 'stay':
                    p['active'] = False

        # 回合结束，结算分数
        for p in self.players:
            if not p['busted']:
                p['total_score'] += self.calculate_round_score(p['cards'])

    def play_game(self):
        """运行一局完整游戏，直到有人达到 200 分"""
        self.reset_game()
        rounds = 0
        while all(p['total_score'] < 200 for p in self.players):
            self.play_round()
            rounds += 1
            # 防止死循环（如果有极端策略）
            if rounds > 100: break 
            
        winner = max(self.players, key=lambda x: x['total_score'])
        return winner['id'], rounds