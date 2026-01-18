import json

import requests

from Constants import parse_jwt, PLAYER_STATUS
from 后端.task.ua_gen import UA


def getProxy(proxy=None):
    if proxy is None or proxy == "":
        return None
    proxy_arr = proxy.split(":")
    ip = proxy_arr[0]
    port = proxy_arr[1]
    username = proxy_arr[2]
    password = proxy_arr[3]
    if not proxy:
        return None
    proxies = {'http': f"socks5://{username}:{password}@{ip}:{port}",
               'https': f"socks5://{username}:{password}@{ip}:{port}"
    }
    return proxies


#STABLE_PROXY = "geo.iproyal.com:12321:mango123:19930712zm_streaming-1_skipispstatic-1"
STABLE_PROXY = None


class Bot:
    def __init__(self, token, user_agent, proxy=None):
        self.user_agent = user_agent
        jwt_decoded_data = parse_jwt(token)
        self.player_address = jwt_decoded_data['payload']['user']['walletAddress']
        self.proxy = proxy
        print(proxy)
        self.token = token

    def getStatus(self):  # 获取用户当前的游戏状态
        url = "https://gigaverse.io/api/game/dungeon/state"
        headers = {
            "Host": "gigaverse.io",
            "Connection": "keep-alive",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}",
            "User-Agent": self.user_agent,
            "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-ch-ua-mobile": "?0",
            "Accept": "*/*",
            "Origin": "https://gigaverse.io",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://gigaverse.io/play",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        response = requests.request("GET", url, headers=headers, timeout=15, proxies=getProxy(self.proxy))

        rspData = response.json()['data']
        playing = False
        if rspData['run'] is None:
            return playing,None, None, response.json()

        playing = True
        lootOptions = rspData['run']['lootOptions']
        under_loot_phase = rspData['run']['lootPhase']
        return playing, under_loot_phase, lootOptions, response.json()

    def getBestCardChoice(self, all_data):  # 获取最优的出招
        # 确认是否在战斗阶段
        if all_data.get("data", {}).get("run", {}).get("lootPhase", True):
            return "不在战斗阶段"

        # 提取玩家和敌人数据
        players = all_data.get("data", {}).get("run", {}).get("players", [])
        if len(players) < 2:
            return "数据错误：找不到足够的玩家数据"

        player = players[0]  # 假设玩家总是第一个
        enemy = players[1]  # 假设敌人总是第二个

        # 提取关键属性
        player_hp = player["health"]["current"]
        player_max_hp = player["health"]["currentMax"]
        player_shd = player["shield"]["current"]
        player_max_shd = player["shield"]["currentMax"]

        enemy_hp = enemy["health"]["current"]
        enemy_max_hp = enemy["health"]["currentMax"]
        enemy_shd = enemy["shield"]["current"]
        enemy_max_shd = enemy["shield"]["currentMax"]

        # 提取各技能数据 (将石头/布/剪刀解读为剑/盾/法术)
        player_sword = player["rock"]  # 剑对应rock
        player_shield = player["paper"]  # 盾对应paper
        player_magic = player["scissor"]  # 法术对应scissor

        enemy_sword = enemy["rock"]
        enemy_shield = enemy["paper"]
        enemy_magic = enemy["scissor"]

        # 打印战斗状态
        # print(f"我方状态 - HP:{player_hp}/{player_max_hp}, SHD:{player_shd}/{player_max_shd}")
        # print(f"敌方状态 - HP:{enemy_hp}/{enemy_max_hp}, SHD:{enemy_shd}/{enemy_max_shd}")
        # print(f"我方技能 - 剑:{player_sword['currentATK']}-{player_sword['currentDEF']}({player_sword['currentCharges']}), "
        # f"盾:{player_shield['currentATK']}-{player_shield['currentDEF']}({player_shield['currentCharges']}), "
        # f"法术:{player_magic['currentATK']}-{player_magic['currentDEF']}({player_magic['currentCharges']})")
        # print(f"敌方技能 - 剑:{enemy_sword['currentATK']}-{enemy_sword['currentDEF']}({enemy_sword['currentCharges']}), "
        # f"盾:{enemy_shield['currentATK']}-{enemy_shield['currentDEF']}({enemy_shield['currentCharges']}), "
        # f"法术:{enemy_magic['currentATK']}-{enemy_magic['currentDEF']}({enemy_magic['currentCharges']})")

        # 检查技能充能和连续使用限制
        player_last_moves = player.get("lastMoves", [])
        if not player_last_moves and "lastMove" in player:
            player_last_moves = [player["lastMove"]] if player["lastMove"] else []

        # 计算每个技能的连续使用次数
        consecutive_sword = 0
        consecutive_shield = 0
        consecutive_magic = 0

        for move in reversed(player_last_moves):
            if move == "rock":  # 剑
                if consecutive_sword > 0 or (consecutive_shield == 0 and consecutive_magic == 0):
                    consecutive_sword += 1
                else:
                    break
            elif move == "paper":  # 盾
                if consecutive_shield > 0 or (consecutive_sword == 0 and consecutive_magic == 0):
                    consecutive_shield += 1
                else:
                    break
            elif move == "scissor":  # 法术
                if consecutive_magic > 0 or (consecutive_sword == 0 and consecutive_shield == 0):
                    consecutive_magic += 1
                else:
                    break

        # 检查是否可以使用各技能
        can_use_sword = player_sword["currentCharges"] > 0 and consecutive_sword < 3
        can_use_shield = player_shield["currentCharges"] > 0 and consecutive_shield < 3
        can_use_magic = player_magic["currentCharges"] > 0 and consecutive_magic < 3

        # print(f"技能使用情况 - 剑连续:{consecutive_sword}, 盾连续:{consecutive_shield}, 法术连续:{consecutive_magic}")
        # print(f"技能可用性 - 剑:{can_use_sword}, 盾:{can_use_shield}, 法术:{can_use_magic}")

        # 预测敌人可能的选择和概率
        enemy_last_moves = enemy.get("lastMoves", [])
        if not enemy_last_moves and "lastMove" in enemy:
            enemy_last_moves = [enemy["lastMove"]] if enemy["lastMove"] else []

        # 根据敌人过去行为和当前状态预测概率
        enemy_probs = {
            "rock": 0.33,  # 剑
            "paper": 0.33,  # 盾
            "scissor": 0.33  # 法术
        }

        # 敌人连续使用次数检查
        enemy_consecutive_sword = 0
        enemy_consecutive_shield = 0
        enemy_consecutive_magic = 0

        for move in reversed(enemy_last_moves):
            if move == "rock":  # 剑
                enemy_consecutive_sword += 1
                enemy_consecutive_shield = 0
                enemy_consecutive_magic = 0
            elif move == "paper":  # 盾
                enemy_consecutive_sword = 0
                enemy_consecutive_shield += 1
                enemy_consecutive_magic = 0
            elif move == "scissor":  # 法术
                enemy_consecutive_sword = 0
                enemy_consecutive_shield = 0
                enemy_consecutive_magic += 1

        # 根据敌人连续使用次数调整概率
        if enemy_consecutive_sword >= 2:
            # 敌人连续使用剑2次，可能会换技能
            enemy_probs["rock"] *= 0.7
            enemy_probs["paper"] *= 1.2
            enemy_probs["scissor"] *= 1.1
        if enemy_consecutive_shield >= 2:
            # 敌人连续使用盾2次，可能会换技能
            enemy_probs["rock"] *= 1.1
            enemy_probs["paper"] *= 0.7
            enemy_probs["scissor"] *= 1.2
        if enemy_consecutive_magic >= 2:
            # 敌人连续使用法术2次，可能会换技能
            enemy_probs["rock"] *= 1.2
            enemy_probs["paper"] *= 1.1
            enemy_probs["scissor"] *= 0.7

        # 根据敌人血量和护盾调整概率
        if enemy_hp <= 3:
            # 生命危险时更倾向于防御或寻找克制
            enemy_probs["paper"] *= 1.3  # 增加使用盾的概率

        if enemy_shd <= 1 and enemy_max_shd > 2:
            # 敌人护盾低且最大护盾高，可能想恢复护盾
            enemy_probs["paper"] *= 1.3  # 增加使用盾的概率

        # 如果敌人某技能充能不足，调整概率
        if enemy_sword["currentCharges"] <= 0:
            enemy_probs["rock"] = 0.01
        if enemy_shield["currentCharges"] <= 0:
            enemy_probs["paper"] = 0.01
        if enemy_magic["currentCharges"] <= 0:
            enemy_probs["scissor"] = 0.01

        # 重新归一化概率
        total_prob = sum(enemy_probs.values())
        if total_prob > 0:
            for move in enemy_probs:
                enemy_probs[move] /= total_prob

        # 打印敌人行动预测
        # print(
        # f"敌人行动预测 - 剑:{enemy_probs['rock']:.2f}, 盾:{enemy_probs['paper']:.2f}, 法术:{enemy_probs['scissor']:.2f}")

        # 为每个技能选择计算期望得分
        move_scores = {
            "rock": 0,  # 剑
            "paper": 0,  # 盾
            "scissor": 0  # 法术
        }

        # 如果技能不能使用，将得分设为极低
        if not can_use_sword:
            move_scores["rock"] = -999
        if not can_use_shield:
            move_scores["paper"] = -999
        if not can_use_magic:
            move_scores["scissor"] = -999

        # 函数：计算某一对战情景的效果
        def calculate_outcome(player_move, enemy_move):
            """计算特定对战的伤害和护盾变化"""
            # 获取我方技能属性
            if player_move == "rock":  # 剑
                my_atk = player_sword["currentATK"]
                my_recovery = player_sword["currentDEF"]
            elif player_move == "paper":  # 盾
                my_atk = player_shield["currentATK"]
                my_recovery = player_shield["currentDEF"]
            else:  # 法术
                my_atk = player_magic["currentATK"]
                my_recovery = player_magic["currentDEF"]

            # 获取敌方技能属性
            if enemy_move == "rock":  # 剑
                enemy_atk = enemy_sword["currentATK"]
                enemy_recovery = enemy_sword["currentDEF"]
            elif enemy_move == "paper":  # 盾
                enemy_atk = enemy_shield["currentATK"]
                enemy_recovery = enemy_shield["currentDEF"]
            else:  # 法术
                enemy_atk = enemy_magic["currentATK"]
                enemy_recovery = enemy_magic["currentDEF"]

            # 初始化结果
            enemy_hp_damage = 0  # 对敌人造成的生命伤害
            enemy_shd_damage = 0  # 对敌人造成的护盾伤害
            player_hp_damage = 0  # 受到的生命伤害
            player_shd_damage = 0  # 受到的护盾伤害
            player_shd_gain = 0  # 恢复的护盾

            # 克制关系判断
            # 剑克制法术，法术克制盾，盾克制剑
            if player_move == "rock" and enemy_move == "scissor":
                # 剑克制法术，攻击直接扣血
                enemy_hp_damage = my_atk
                player_shd_gain = min(my_recovery, player_max_shd - player_shd)
            elif player_move == "paper" and enemy_move == "rock":
                # 盾克制剑，攻击直接扣血
                enemy_hp_damage = my_atk
                player_shd_gain = min(my_recovery, player_max_shd - player_shd)
            elif player_move == "scissor" and enemy_move == "paper":
                # 法术克制盾，攻击直接扣血
                enemy_hp_damage = my_atk
                player_shd_gain = min(my_recovery, player_max_shd - player_shd)
            elif player_move == "rock" and enemy_move == "paper":
                # 剑被盾克制，攻击和恢复无效
                player_hp_damage = enemy_atk
            elif player_move == "paper" and enemy_move == "scissor":
                # 盾被法术克制，攻击和恢复无效
                player_hp_damage = enemy_atk
            elif player_move == "scissor" and enemy_move == "rock":
                # 法术被剑克制，攻击和恢复无效
                player_hp_damage = enemy_atk
            else:
                # 平局，双方先恢复护盾，再计算伤害
                player_shd_gain = min(my_recovery, player_max_shd - player_shd)
                enemy_shd_gain = min(enemy_recovery, enemy_max_shd - enemy_shd)

                # 模拟护盾恢复后的状态
                new_player_shd = player_shd + player_shd_gain
                new_enemy_shd = enemy_shd + enemy_shd_gain

                # 计算伤害效果
                if enemy_atk > new_player_shd:
                    # 敌人攻击超过护盾，造成生命伤害
                    player_shd_damage = new_player_shd
                    player_hp_damage = enemy_atk - new_player_shd
                else:
                    # 敌人攻击未超过护盾
                    player_shd_damage = enemy_atk

                if my_atk > new_enemy_shd:
                    # 我方攻击超过护盾，造成生命伤害
                    enemy_shd_damage = new_enemy_shd
                    enemy_hp_damage = my_atk - new_enemy_shd
                else:
                    # 我方攻击未超过护盾
                    enemy_shd_damage = my_atk

            return {
                "enemy_hp_damage": enemy_hp_damage,
                "enemy_shd_damage": enemy_shd_damage,
                "player_hp_damage": player_hp_damage,
                "player_shd_damage": player_shd_damage,
                "player_shd_gain": player_shd_gain
            }

        # 为每种技能计算对抗每种敌人可能行动的期望效果
        if can_use_sword:
            sword_score = 0
            outcomes = {}

            # 计算对抗每种敌人可能行动的效果
            for enemy_move, prob in enemy_probs.items():
                if prob > 0:
                    outcome = calculate_outcome("rock", enemy_move)
                    outcomes[enemy_move] = outcome

                    # 计算这种情况的得分
                    score = 0

                    # 造成伤害是好的 - 扣血比扣护盾好
                    score += outcome["enemy_hp_damage"] * 2.0
                    score += outcome["enemy_shd_damage"] * 0.8

                    # 受到伤害是坏的 - 掉血比掉护盾严重
                    score -= outcome["player_hp_damage"] * 2.5
                    score -= outcome["player_shd_damage"] * 0.7

                    # 恢复护盾是好的，但价值随当前护盾比例变化
                    shd_ratio = player_shd / player_max_shd if player_max_shd > 0 else 1
                    if shd_ratio <= 0.3:
                        # 护盾很低，恢复非常有价值
                        score += outcome["player_shd_gain"] * 1.8
                    elif shd_ratio <= 0.7:
                        # 护盾适中，恢复有一定价值
                        score += outcome["player_shd_gain"] * 1.3
                    else:
                        # 护盾较高，恢复价值一般
                        score += outcome["player_shd_gain"] * 0.8

                    # 考虑敌人血量 - 如果可以击杀敌人，大幅提高得分
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        score += 20

                    # 将得分乘以该敌人行动的概率
                    sword_score += score * prob

            # 存储剑的总得分和对各种敌人行动的效果
            move_scores["rock"] = sword_score

            # 打印剑的详细分析
        # print(f"剑的分析 - 总得分:{sword_score:.2f}")
        # for enemy_move, outcome in outcomes.items():
        # print(f"  VS {enemy_move}: HP伤害:{outcome['enemy_hp_damage']}, "
        # f"护盾伤害:{outcome['enemy_shd_damage']}, 受到HP伤害:{outcome['player_hp_damage']}")

        if can_use_shield:
            shield_score = 0
            outcomes = {}

            # 计算对抗每种敌人可能行动的效果
            for enemy_move, prob in enemy_probs.items():
                if prob > 0:
                    outcome = calculate_outcome("paper", enemy_move)
                    outcomes[enemy_move] = outcome

                    # 计算这种情况的得分
                    score = 0

                    # 造成伤害是好的 - 扣血比扣护盾好
                    score += outcome["enemy_hp_damage"] * 2.0
                    score += outcome["enemy_shd_damage"] * 0.8

                    # 受到伤害是坏的 - 掉血比掉护盾严重
                    score -= outcome["player_hp_damage"] * 2.5
                    score -= outcome["player_shd_damage"] * 0.7

                    # 恢复护盾是好的，但价值随当前护盾比例变化
                    shd_ratio = player_shd / player_max_shd if player_max_shd > 0 else 1
                    if shd_ratio <= 0.3:
                        # 护盾很低，恢复非常有价值
                        score += outcome["player_shd_gain"] * 2.0
                    elif shd_ratio <= 0.7:
                        # 护盾适中，恢复有一定价值
                        score += outcome["player_shd_gain"] * 1.5
                    else:
                        # 护盾较高，恢复价值一般
                        score += outcome["player_shd_gain"] * 1.0

                    # 考虑敌人血量 - 如果可以击杀敌人，大幅提高得分
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        score += 20

                    # 盾牌额外考虑：当我方生命危险时，回盾更有价值
                    if player_hp <= 3 and outcome["player_shd_gain"] > 0:
                        score += outcome["player_shd_gain"] * 1.5

                    # 将得分乘以该敌人行动的概率
                    shield_score += score * prob

            # 存储盾的总得分和对各种敌人行动的效果
            move_scores["paper"] = shield_score

            # 打印盾的详细分析
            # print(f"盾的分析 - 总得分:{shield_score:.2f}")
        # for enemy_move, outcome in outcomes.items():
        # print(f"  VS {enemy_move}: HP伤害:{outcome['enemy_hp_damage']}, "
        # f"护盾伤害:{outcome['enemy_shd_damage']}, 护盾恢复:{outcome['player_shd_gain']}")

        if can_use_magic:
            magic_score = 0
            outcomes = {}

            # 计算对抗每种敌人可能行动的效果
            for enemy_move, prob in enemy_probs.items():
                if prob > 0:
                    outcome = calculate_outcome("scissor", enemy_move)
                    outcomes[enemy_move] = outcome

                    # 计算这种情况的得分
                    score = 0

                    # 造成伤害是好的 - 扣血比扣护盾好
                    score += outcome["enemy_hp_damage"] * 2.0
                    score += outcome["enemy_shd_damage"] * 0.8

                    # 受到伤害是坏的 - 掉血比掉护盾严重
                    score -= outcome["player_hp_damage"] * 2.5
                    score -= outcome["player_shd_damage"] * 0.7

                    # 恢复护盾是好的，但价值随当前护盾比例变化
                    shd_ratio = player_shd / player_max_shd if player_max_shd > 0 else 1
                    if shd_ratio <= 0.3:
                        # 护盾很低，恢复非常有价值
                        score += outcome["player_shd_gain"] * 1.8
                    elif shd_ratio <= 0.7:
                        # 护盾适中，恢复有一定价值
                        score += outcome["player_shd_gain"] * 1.3
                    else:
                        # 护盾较高，恢复价值一般
                        score += outcome["player_shd_gain"] * 0.8

                    # 考虑敌人血量 - 如果可以击杀敌人，大幅提高得分
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        score += 20

                    # 将得分乘以该敌人行动的概率
                    magic_score += score * prob

            # 存储法术的总得分和对各种敌人行动的效果
            move_scores["scissor"] = magic_score

            # 打印法术的详细分析
            # print(f"法术的分析 - 总得分:{magic_score:.2f}")
            # for enemy_move, outcome in outcomes.items():
            # print(f"  VS {enemy_move}: HP伤害:{outcome['enemy_hp_damage']}, "
            # f"护盾伤害:{outcome['enemy_shd_damage']}, 受到HP伤害:{outcome['player_hp_damage']}")

        # 策略调整 - 根据游戏阶段和状态

        # 1. 如果敌人血量很低，优先考虑可能击杀敌人的选择
        if enemy_hp <= 3:
            # 检查哪个技能最可能击杀敌人
            kill_potential = {}

            if can_use_sword:
                # 剑击杀敌人的概率
                kill_prob = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("rock", enemy_move)
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        kill_prob += prob
                kill_potential["rock"] = kill_prob

            if can_use_shield:
                # 盾击杀敌人的概率
                kill_prob = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("paper", enemy_move)
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        kill_prob += prob
                kill_potential["paper"] = kill_prob

            if can_use_magic:
                # 法术击杀敌人的概率
                kill_prob = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("scissor", enemy_move)
                    if enemy_hp <= outcome["enemy_hp_damage"]:
                        kill_prob += prob
                kill_potential["scissor"] = kill_prob

            # 找出击杀概率最高的技能
            best_kill_move = max(kill_potential.items(), key=lambda x: x[1]) if kill_potential else (None, 0)

            # 如果有较高的击杀概率，增加该技能得分
            if best_kill_move[1] >= 0.3:  # 至少30%的击杀概率
                # print(f"发现高击杀概率技能: {best_kill_move[0]}, 概率: {best_kill_move[1]:.2f}")
                move_scores[best_kill_move[0]] += 10 * best_kill_move[1]

        # 2. 如果我方生命危险，优先考虑防御
        if player_hp <= 3:
            # 检查哪个技能最可能提供良好防御
            defense_potential = {}

            if can_use_sword:
                defense_score = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("rock", enemy_move)
                    # 评估防御效果 - 考虑护盾恢复和受到的伤害
                    defense_value = outcome["player_shd_gain"] * 2 - outcome["player_hp_damage"]
                    defense_score += defense_value * prob
                defense_potential["rock"] = defense_score

            if can_use_shield:
                defense_score = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("paper", enemy_move)
                    # 评估防御效果 - 考虑护盾恢复和受到的伤害
                    defense_value = outcome["player_shd_gain"] * 2 - outcome["player_hp_damage"]
                    defense_score += defense_value * prob
                defense_potential["paper"] = defense_score

            if can_use_magic:
                defense_score = 0
                for enemy_move, prob in enemy_probs.items():
                    outcome = calculate_outcome("scissor", enemy_move)
                    # 评估防御效果 - 考虑护盾恢复和受到的伤害
                    defense_value = outcome["player_shd_gain"] * 2 - outcome["player_hp_damage"]
                    defense_score += defense_value * prob
                defense_potential["scissor"] = defense_score

            # 找出防御效果最好的技能
            best_defense_move = max(defense_potential.items(), key=lambda x: x[1]) if defense_potential else (None, 0)

            # 如果有良好的防御技能，增加其得分
            if best_defense_move[1] > 0:
                # print(f"生命危险，增强防御技能评分: {best_defense_move[0]}")
                move_scores[best_defense_move[0]] += 8

        # 3. 考虑技能轮换策略 - 避免某技能用完充能
        available_moves_count = sum(1 for move in ["rock", "paper", "scissor"] if move_scores[move] > -999)

        if available_moves_count > 1:
            # 有多个可用技能时，考虑充能情况
            charges = {
                "rock": player_sword["currentCharges"],
                "paper": player_shield["currentCharges"],
                "scissor": player_magic["currentCharges"]
            }

            # 为充能较少的技能适度降低得分，鼓励使用其他技能
            for move, charge in charges.items():
                if move_scores[move] > -999:  # 只考虑可用技能
                    if charge == 1:  # 最后一次充能
                        move_scores[move] -= 2  # 轻微降低得分

        # 找出得分最高的技能
        best_move = max(move_scores.items(), key=lambda x: x[1])

        # 如果最佳技能不可用（得分为-999），找次优选择
        if best_move[1] == -999:
            # 移除所有-999的选项
            valid_moves = {k: v for k, v in move_scores.items() if v > -999}
            if not valid_moves:
                return "所有技能都无法使用"
            best_move = max(valid_moves.items(), key=lambda x: x[1])

        # 打印最终决策
        # print(f"最终决策 - 选择:{best_move[0]}, 得分:{best_move[1]:.2f}")
        # print(
        #  f"所有技能得分 - 剑:{move_scores['rock']:.2f}, 盾:{move_scores['paper']:.2f}, 法术:{move_scores['scissor']:.2f}")

        # 将内部技能名称转换为显示名称
        move_display_names = {
            "rock": "rock",  # 剑
            "paper": "paper",  # 盾
            "scissor": "scissor"  # 法术
        }

        return move_display_names[best_move[0]]

    def getBestLootChoice(self, all_data):  # 获取最优的装备选择
        """
            分析战利品选项并选择最优的物品

            Args:
                game_data: 游戏状态数据

            Returns:
                tuple: (最优战利品的标识, 所有战利品的得分字典)
                    - 最优战利品标识为 "loot_one", "loot_two", "loot_three" 之一
                    - 得分字典格式为 {"loot_one": 分数, "loot_two": 分数, "loot_three": 分数}
            """




        # 提取玩家数据和战利品选项
        players = all_data.get("data", {}).get("run", {}).get("players", [])
        if len(players) < 1:
            return "error", {}

        player = players[0]  # 假设玩家总是第一个
        loot_options = all_data.get("data", {}).get("run", {}).get("lootOptions", [])

        if not loot_options:
            return "error", {}

        # 提取玩家当前属性
        player_hp = player["health"]["current"]
        player_max_hp = player["health"]["currentMax"]
        player_shd = player["shield"]["current"]
        player_max_shd = player["shield"]["currentMax"]

        # 将石头/布/剪刀解读为剑/盾/法术
        player_sword = player["rock"]  # 剑对应rock
        player_shield = player["paper"]  # 盾对应paper
        player_magic = player["scissor"]  # 法术对应scissor

        # 计算玩家当前的攻防平均值
        player_avg_atk = (player_sword["currentATK"] + player_shield["currentATK"] + player_magic["currentATK"]) / 3
        player_avg_recovery = (player_sword["currentDEF"] + player_shield["currentDEF"] + player_magic[
            "currentDEF"]) / 3

        # 初始化战利品得分
        loot_scores = {}

        # 打印玩家状态，帮助理解评分过程
        # (f"玩家状态 - 生命: {player_hp}/{player_max_hp}, 护盾: {player_shd}/{player_max_shd}")
        # print(f"剑: ATK={player_sword['currentATK']}, DEF={player_sword['currentDEF']}")
        # print(f"盾: ATK={player_shield['currentATK']}, DEF={player_shield['currentDEF']}")
        # print(f"法术: ATK={player_magic['currentATK']}, DEF={player_magic['currentDEF']}")

        # 评估每个战利品选项
        for i, loot in enumerate(loot_options):
            # 为每个战利品设置基础分数，确保即使类型不匹配也有分数区分
            score = 1.0

            # 调试信息 - 打印战利品详情
            # print(f"分析战利品 {i}: {loot}")

            loot_type = loot.get("type", "")
            # 如果没有type字段，尝试从其他字段推断类型
            if not loot_type and "item" in loot:
                loot_type = loot["item"].get("type", "")

            # 尝试从不同字段获取战利品值
            value = loot.get("value", 0)
            if value == 0 and "item" in loot:
                value = loot["item"].get("value", 0)

            # 默认为每种不同类型的战利品添加基础分值以区分
            if loot_type:
                score += 2.0  # 已知类型加基础分

            # 战利品描述添加分数，确保不同战利品至少有不同分数
            loot_desc = str(loot)
            if "攻击" in loot_desc or "attack" in loot_desc.lower():
                score += 3.0
            if "防御" in loot_desc or "defense" in loot_desc.lower():
                score += 2.5
            if "恢复" in loot_desc or "heal" in loot_desc.lower():
                score += 2.0
            if "护盾" in loot_desc or "shield" in loot_desc.lower():
                score += 1.5

            # 根据战利品类型和玩家状态评分
            # 检查boonTypeString字段的战利品类型
            boon_type = loot.get("boonTypeString", "")

            # 治疗类物品（Heal）
            if boon_type == "Heal" or loot_type == "health":
                heal_amount = loot.get("selectedVal1", 0)
                if heal_amount == 0:
                    heal_amount = value

                # 计算实际有效的治疗量（不会溢出的部分）
                effective_heal = min(heal_amount, player_max_hp - player_hp)
                wasted_heal = heal_amount - effective_heal

                # 计算治疗效率（有效治疗占总治疗的比例）
                if heal_amount > 0:
                    heal_efficiency = effective_heal / heal_amount
                else:
                    heal_efficiency = 0

                # 打印治疗分析
                # print(
                # f"治疗分析 - 总量:{heal_amount}, 有效:{effective_heal}, 浪费:{wasted_heal}, 效率:{heal_efficiency:.2f}")

                # 添加基础分
                score += 5.0

                # 检查玩家当前生命值状态和治疗效率
                health_percent = player_hp / player_max_hp

                if health_percent >= 1.0:  # 玩家生命值已满
                    score = 1.0  # 大幅降低分数，因为治疗完全无效
                    # print(f"玩家生命值已满，治疗战利品评分降低: {score}")
                elif heal_efficiency < 0.3:  # 治疗效率非常低（70%以上浪费）
                    score = 2.0 + effective_heal  # 评分主要基于有效治疗量
                    # print(f"治疗效率过低，大部分浪费，评分降低: {score}")
                elif heal_efficiency < 0.5:  # 治疗效率低（50%以上浪费）
                    score = 3.0 + effective_heal * 1.5
                    # print(f"治疗效率较低，评分适当降低: {score}")
                elif health_percent <= 0.3:  # 生命值非常低
                    score += effective_heal * 3 + 10
                elif health_percent <= 0.5:  # 生命值较低
                    score += effective_heal * 2 + 7
                elif health_percent <= 0.7:  # 生命值中等
                    score += effective_heal * 1 + 5
                else:  # 生命值较高但未满
                    score += effective_heal * 0.8 + 3

                # 额外考虑：如果治疗物品数值特别大，即使效率不高也可能有价值
                if heal_amount > player_max_hp * 0.5 and effective_heal > 3:
                    score += 2  # 大型治疗物品额外加分

            elif loot_type == "maxHealth":
                # 增加最大生命值
                max_health_increase = value
                score += 4.0  # 基础分
                score += max_health_increase * 1.5 + 3

            elif loot_type == "shield":
                # 护盾恢复
                shield_amount = value
                score += 3.5  # 基础分
                # 如果护盾较低，增加得分
                shield_percent = player_shd / player_max_shd
                if shield_percent <= 0.3:  # 护盾非常低
                    score += shield_amount * 2.5 + 8
                elif shield_percent <= 0.5:  # 护盾较低
                    score += shield_amount * 1.8 + 6
                elif shield_percent <= 0.7:  # 护盾中等
                    score += shield_amount * 1 + 4
                else:  # 护盾较高
                    score += shield_amount * 0.5 + 2

            # 增加最大护盾值(AddMaxArmor)
            elif boon_type == "AddMaxArmor" or loot_type == "maxShield":
                max_shield_increase = loot.get("selectedVal1", 0)
                if max_shield_increase == 0:
                    max_shield_increase = value

                score += 6.0  # 基础分，增加以优先考虑最大护盾
                score += max_shield_increase * 1.5 + 3

            elif loot_type == "rockATK" or loot_type == "swordATK":
                # 增加剑攻击力
                atk_increase = loot.get("value", 0)
                # 如果当前剑攻击力较低，增加得分
                if player_sword["currentATK"] <= 3:
                    score += atk_increase * 2
                else:
                    score += atk_increase * 1.5

            elif loot_type == "rockDEF" or loot_type == "swordDEF":
                # 增加剑恢复值
                recovery_increase = loot.get("value", 0)
                # 如果当前剑恢复值较低，增加得分
                if player_sword["currentDEF"] <= 1:
                    score += recovery_increase * 1.8
                else:
                    score += recovery_increase * 1.2

            elif loot_type == "paperATK" or loot_type == "shieldATK":
                # 增加盾攻击力
                atk_increase = loot.get("value", 0)
                # 如果当前盾攻击力较低，增加得分
                if player_shield["currentATK"] <= 2:
                    score += atk_increase * 2
                else:
                    score += atk_increase * 1.5

            elif loot_type == "paperDEF" or loot_type == "shieldDEF":
                # 增加盾恢复值
                recovery_increase = loot.get("value", 0)
                # 如果当前盾恢复值较低，增加得分
                if player_shield["currentDEF"] <= 3:
                    score += recovery_increase * 1.5
                else:
                    score += recovery_increase * 1

            elif loot_type == "scissorATK" or loot_type == "magicATK":
                # 增加法术攻击力
                atk_increase = loot.get("value", 0)
                # 如果当前法术攻击力较低，增加得分
                if player_magic["currentATK"] <= 2:
                    score += atk_increase * 2
                else:
                    score += atk_increase * 1.5

            elif loot_type == "scissorDEF" or loot_type == "magicDEF":
                # 增加法术恢复值
                recovery_increase = loot.get("value", 0)
                # 如果当前法术恢复值较低，增加得分
                if player_magic["currentDEF"] <= 1:
                    score += recovery_increase * 1.8
                else:
                    score += recovery_increase * 1.2

            elif loot_type == "charge":
                # 恢复技能充能
                charge_type = loot.get("chargeType", "")
                charge_amount = loot.get("value", 0)

                if charge_type == "rock" or charge_type == "sword":
                    # 计算剩余充能比例
                    charge_percent = player_sword["currentCharges"] / player_sword["maxCharges"]
                    if charge_percent <= 0.3:  # 充能非常低
                        score += charge_amount * 2.5
                    elif charge_percent <= 0.5:  # 充能较低
                        score += charge_amount * 1.8
                    else:  # 充能中等或较高
                        score += charge_amount * 1

                elif charge_type == "paper" or charge_type == "shield":
                    charge_percent = player_shield["currentCharges"] / player_shield["maxCharges"]
                    if charge_percent <= 0.3:
                        score += charge_amount * 2.5
                    elif charge_percent <= 0.5:
                        score += charge_amount * 1.8
                    else:
                        score += charge_amount * 1

                elif charge_type == "scissor" or charge_type == "magic":
                    charge_percent = player_magic["currentCharges"] / player_magic["maxCharges"]
                    if charge_percent <= 0.3:
                        score += charge_amount * 2.5
                    elif charge_percent <= 0.5:
                        score += charge_amount * 1.8
                    else:
                        score += charge_amount * 1

                elif charge_type == "all":
                    # 恢复所有技能充能
                    sword_charge_percent = player_sword["currentCharges"] / player_sword["maxCharges"]
                    shield_charge_percent = player_shield["currentCharges"] / player_shield["maxCharges"]
                    magic_charge_percent = player_magic["currentCharges"] / player_magic["maxCharges"]

                    avg_charge_percent = (sword_charge_percent + shield_charge_percent + magic_charge_percent) / 3
                    if avg_charge_percent <= 0.3:
                        score += charge_amount * 3
                    elif avg_charge_percent <= 0.5:
                        score += charge_amount * 2
                    else:
                        score += charge_amount * 1.2

            # 通用评分 - 根据boonTypeString进行额外评分
            if boon_type:
                # 为稀有度更高的物品加分
                rarity = loot.get("RARITY_CID", 0)
                score += rarity * 1.5  # 稀有度越高加分越多

                # 根据boonTypeString类型添加特定评分
                if "Upgrade" in boon_type:  # 所有升级类物品
                    score += 3.0
                if "MaxArmor" in boon_type or "Shield" in boon_type:  # 护盾相关
                    # 如果当前护盾较低，增加评分
                    if player_shd < player_max_shd * 0.5:
                        score += 4.0
                if "Heal" in boon_type and player_hp < player_max_hp:  # 治疗物品且生命未满
                    score += (player_max_hp - player_hp) * 0.5  # 缺少的生命值越多，分数越高

            # 嵌套检查item属性
            if "item" in loot and isinstance(loot["item"], dict):
                for key, val in loot["item"].items():
                    if isinstance(val, (int, float)) and val > 0:
                        score += val * 0.5

                    # 为特定关键词加分
                    key_lower = key.lower()
                    if "attack" in key_lower or "atk" in key_lower:
                        score += 4
                    if "defense" in key_lower or "def" in key_lower:
                        score += 3.5
                    if "health" in key_lower or "hp" in key_lower:
                        score += 3
                    if "shield" in key_lower or "shd" in key_lower:
                        score += 2.5

            # 评估玩家当前状态和战利品的匹配度
            # 如果玩家血量很低，优先考虑生命恢复
            if player_hp <= player_max_hp * 0.3:
                if loot_type == "health":
                    score += 10

            # 如果玩家护盾为0，优先考虑护盾恢复
            if player_shd == 0:
                if loot_type == "shield":
                    score += 4

            # 如果玩家攻防平衡，选择平衡提升
            if abs(player_avg_atk - player_avg_recovery) <= 1:
                # 对于提升攻击和恢复都比较均衡的战利品加分
                if ("ATK" in loot_type and "DEF" in loot_type) or (
                        loot_type in ["health", "shield", "maxHealth", "maxShield"]):
                    score += 1
            # 如果玩家攻击较低，优先提升攻击
            elif player_avg_atk < player_avg_recovery:
                if "ATK" in loot_type:
                    score += 1.5
            # 如果玩家恢复较低，优先提升恢复
            else:
                if "DEF" in loot_type or loot_type in ["shield", "maxShield"]:
                    score += 1.5

            # 记录战利品得分
            loot_scores[i] = score

        # 找出得分最高的战利品
        if not loot_scores:
            return -1, {}  # 没有可用的战利品

        best_loot = max(loot_scores.items(), key=lambda x: x[1])

        # 确保所有战利品至少有最小差异的分数
        # 给所有得分完全相同的战利品添加一点随机差异
        if len(set(loot_scores.values())) == 1:
            for i in loot_scores:
                loot_scores[i] += i * 0.1  # 添加微小差异

        # 打印计算出的分数
        # print(f"计算出的战利品得分: {loot_scores}")

        # 找出得分最高的战利品索引
        best_loot_index = -1
        if loot_scores:
            best_loot_index = max(loot_scores.items(), key=lambda x: x[1])[0]

        # 将数字索引转换为字符串格式
        index_to_string = {
            0: "loot_one",
            1: "loot_two",
            2: "loot_three"
        }

        # 转换最佳选择的索引为字符串格式
        best_loot_string = index_to_string.get(best_loot_index, str(best_loot_index))

        # 转换评分字典的键为字符串格式
        string_scores = {}
        for idx, score in sorted(loot_scores.items()):
            string_key = index_to_string.get(idx, str(idx))
            string_scores[string_key] = round(score, 2)

        return best_loot_string  # 返回字符串索引和所有战利品得分

    def enterGame(self):  # 进入游戏
        url = "https://gigaverse.io/api/game/dungeon/action"
        headers = {
            "Host": "gigaverse.io",
            "Connection": "keep-alive",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}",
            "User-Agent": self.user_agent,
            "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-ch-ua-mobile": "?0",
            "Accept": "*/*",
            "Origin": "https://gigaverse.io",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://gigaverse.io/play",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        data = json.dumps({"action": "start_run",
                           "actionToken": "",
                           "dungeonId": 1,
                           "data": {"consumables": [],
                                    "itemId": 0,
                                    "index": 0
                                    }})
        response = requests.request("POST", url, data=data, headers=headers, timeout=15, proxies=getProxy(self.proxy))
        return response.json()['success'], response.json()['actionToken']

    def postCard(self, card, lastActionToken=""):  # 出卡， 石头剪头步什么的
        #print(card)
        url = "https://gigaverse.io/api/game/dungeon/action"
        headers = {
            "Host": "gigaverse.io",
            "Connection": "keep-alive",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-ch-ua-mobile": "?0",
            "Accept": "*/*",
            "Origin": "https://gigaverse.io",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://gigaverse.io/play",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        data = json.dumps({"action": card,
                           "actionToken": str(lastActionToken),
                           "dungeonId": 0,
                           "data": {"consumables": [],
                                    "itemId": 0,
                                    "index": 0
                                    }})
        response = requests.request("POST", url, data=data, headers=headers, timeout=15, proxies=getProxy(self.proxy))
        #print(response.json())

        rspData = response.json()['data']

        loot_phase = rspData['run']['lootPhase']  # 是否到了选关阶段
        actionToken = response.json()['actionToken']

        playerIsDead = False  # 玩家是否死亡
        playerWinThisRound = False  # 玩家这一轮是否胜利
        for operator in rspData['run']['players']:
            if operator['id'].lower() == self.player_address.lower():
                health = operator['health']
                if health['current'] <= 0:
                    playerIsDead = True
                playerWinThisRound = operator['thisPlayerWin']

        return playerWinThisRound, playerIsDead, loot_phase, actionToken

    def chooseReward(self, loot_choice, lastActionToken=""):  # 选取战利品, loot_choice有loot_one, loot_two, loot_three三种
        url = "https://gigaverse.io/api/game/dungeon/action"
        headers = {
            "Host": "gigaverse.io",
            "Connection": "keep-alive",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
            "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Google Chrome\";v=\"134\"",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-ch-ua-mobile": "?0",
            "Accept": "*/*",
            "Origin": "https://gigaverse.io",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://gigaverse.io/play",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        data = json.dumps({"action": loot_choice,
                           "actionToken": str(lastActionToken),
                           "dungeonId": 0,
                           "data": {"consumables": [],
                                    "itemId": 0,
                                    "index": 0
                                    }})
        response = requests.request("POST", url, data=data, headers=headers, timeout=15, proxies=getProxy(self.proxy))

        rspData = response.json()['data']
        loot_phase = rspData['run']['lootPhase']  # 是否到了选关阶段
        actionToken = response.json()['actionToken']

        playerIsDead = False  # 玩家是否死亡
        playerWinThisRound = False  # 玩家这一轮是否胜利
        for operator in rspData['run']['players']:
            if operator['id'].lower() == self.player_address.lower():
                health = operator['health']
                if health['current'] <= 0:
                    playerIsDead = True
                playerWinThisRound = operator['thisPlayerWin']

        return playerWinThisRound, playerIsDead, loot_phase, actionToken


if __name__ == '__main__':
    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJhZGRyZXNzIjoiMHhGMkMxNDU2NUI5MzYyY2QzRmM2RTgxNzIxZkZDQTY2MTEyQTUxRTQ3IiwidXNlciI6eyJfaWQiOiI2N2QyYTRkN2E2ZWE2MTIxNTY3MzY0NDIiLCJ3YWxsZXRBZGRyZXNzIjoiMHhmMmMxNDU2NWI5MzYyY2QzZmM2ZTgxNzIxZmZjYTY2MTEyYTUxZTQ3IiwidXNlcm5hbWUiOiIweEYyQzE0NTY1QjkzNjJjZDNGYzZFODE3MjFmRkNBNjYxMTJBNTFFNDciLCJjYXNlU2Vuc2l0aXZlQWRkcmVzcyI6IjB4RjJDMTQ1NjVCOTM2MmNkM0ZjNkU4MTcyMWZGQ0E2NjExMkE1MUU0NyIsIl9fdiI6MH0sImdhbWVBY2NvdW50Ijp7Im5vb2IiOnsiQ09OU1VNQUJMRVNfQ0lEIjpbXSwiX2lkIjoiNjdkMmE1MDVmY2VmODE1YmY3MzBlOTE5IiwiZG9jSWQiOiI0NjY5OCIsInRhYmxlTmFtZSI6IkdpZ2FOb29iTkZUIiwidGFibGVJZCI6IjB4YjBjYjlkNWJhYzdiYjk2MTAyYzFhMGNlYzEyYTU3ZTk2ZTg2MDM0Yjk3MTZiOTljYTJlZDlkODFlNjFiYjlkYiIsImNvbFNldERhdGEiOnsiT1dORVJfQ0lEIjp7ImJsb2NrX251bWJlciI6NDAyMzM1MCwibG9nX2luZGV4IjoxOCwidHJhbnNhY3Rpb25faW5kZXgiOjN9LCJMQVNUX1RSQU5TRkVSX1RJTUVfQ0lEIjp7ImJsb2NrX251bWJlciI6NDAyMzM1MCwibG9nX2luZGV4IjoxNSwidHJhbnNhY3Rpb25faW5kZXgiOjN9LCJJU19OT09CX0NJRCI6eyJibG9ja19udW1iZXIiOjQwMjMzNTAsImxvZ19pbmRleCI6MjAsInRyYW5zYWN0aW9uX2luZGV4IjozfSwiTEVWRUxfQ0lEIjp7ImJsb2NrX251bWJlciI6NDAyMzM1MCwibG9nX2luZGV4IjoyMSwidHJhbnNhY3Rpb25faW5kZXgiOjN9LCJJTklUSUFMSVpFRF9DSUQiOnsiYmxvY2tfbnVtYmVyIjo0MDIzMzUwLCJsb2dfaW5kZXgiOjIyLCJ0cmFuc2FjdGlvbl9pbmRleCI6M319LCJPV05FUl9DSUQiOiIweGYyYzE0NTY1YjkzNjJjZDNmYzZlODE3MjFmZmNhNjYxMTJhNTFlNDciLCJjcmVhdGVkQXQiOiIyMDI1LTAzLTEzVDA5OjI3OjMzLjQwM1oiLCJ1cGRhdGVkQXQiOiIyMDI1LTAzLTEzVDA5OjI3OjM1LjQ5N1oiLCJfX3YiOjAsIkxBU1RfVFJBTlNGRVJfVElNRV9DSUQiOjE3NDE4NTgwNDcsIklTX05PT0JfQ0lEIjp0cnVlLCJMRVZFTF9DSUQiOjEsIklOSVRJQUxJWkVEX0NJRCI6dHJ1ZX0sImFsbG93ZWRUb0NyZWF0ZUFjY291bnQiOnRydWUsImNhbkVudGVyR2FtZSI6dHJ1ZSwibm9vYlBhc3NCYWxhbmNlIjowLCJsYXN0Tm9vYklkIjo0ODQyOSwibWF4Tm9vYklkIjoxMDAwMH0sImV4cCI6MTc0MjExNjIxOH0.l3nKLID1f38fQqnvmDxy53QrogUbU9_gleIKKyxyuBA"
    bot = Bot(token=jwt, user_agent=UA.new(), proxy=STABLE_PROXY)
    bot.chooseReward(loot_choice="loot_one")
    #print(parse_jwt(jwt))
