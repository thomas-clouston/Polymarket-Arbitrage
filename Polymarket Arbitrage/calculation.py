# Imports
import pickle


# Bookmaker data searcher
def data_searcher(data, bookmaker, sport, league, main_game):
    price_odds = {}
    for game in data[bookmaker][sport][league]:
        pass1 = False
        pass2 = False
        pass3 = False
        pass4 = False

        main_game_split_words1 = []
        main_game_split_words2 = []
        game_split_words1 = []
        game_split_words2 = []

        game_split = game.split(' v ')
        main_game_split = main_game.split(' v ')

        main_game_split1 = main_game_split[0].split(' ')
        main_game_split2 = main_game_split[1].split(' ')
        game_split1 = game_split[0].split(' ')
        game_split2 = game_split[1].split(' ')

        main_game_split_words1.extend(main_game_split1)
        main_game_split_words2.extend(main_game_split2)
        game_split_words1.extend(game_split1)
        game_split_words2.extend(game_split2)

        check1 = [i for i in main_game_split_words1 if i in game_split_words1]
        check2 = [i for i in main_game_split_words2 if i in game_split_words2]
        check3 = [i for i in main_game_split_words1 if i in game_split_words2]
        check4 = [i for i in main_game_split_words2 if i in game_split_words1]

        if len(check1) > 0:
            pass1 = True
        if len(check2) > 0:
            pass2 = True
        if len(check3) > 0:
            pass3 = True
        if len(check4) > 0:
            pass4 = True

        if pass1 and pass2 is True:
            info = data[bookmaker][sport][league][game]
            if 'draw_data' in info:
                team1_name = info['team1_data']['name']
                team2_name = info['team2_data']['name']
                team1_odds = info['team1_data']['odds']
                team2_odds = info['team2_data']['odds']
                draw_odds = info['draw_data']['odds']
                price_odds[bookmaker] = {'team1_name': team1_name, 'team1_odds': team1_odds,
                                         'team2_name': team2_name, 'team2_odds': team2_odds, 'draw_odds': draw_odds}

            else:
                team1_name = info['team1_data']['name']
                team2_name = info['team2_data']['name']
                team1_odds = info['team1_data']['odds']
                team2_odds = info['team2_data']['odds']
                price_odds[bookmaker] = {'team1_name': team1_name, 'team1_odds': team1_odds,
                                         'team2_name': team2_name, 'team2_odds': team2_odds}

        # If match name is worded other way around
        elif pass3 and pass4 is True:
            info = data[bookmaker][sport][league][game]
            if 'draw_data' in info:
                team1_name = info['team2_data']['name']
                team2_name = info['team1_data']['name']
                team1_odds = info['team2_data']['odds']
                team2_odds = info['team1_data']['odds']
                draw_odds = info['draw_data']['odds']
                price_odds[bookmaker] = {'team1_name': team1_name, 'team1_odds': team1_odds,
                                         'team2_name': team2_name, 'team2_odds': team2_odds, 'draw_odds': draw_odds}

            else:
                team1_name = info['team2_data']['name']
                team2_name = info['team1_data']['name']
                team1_odds = info['team2_data']['odds']
                team2_odds = info['team1_data']['odds']
                price_odds[bookmaker] = {'team1_name': team1_name, 'team1_odds': team1_odds,
                                         'team2_name': team2_name, 'team2_odds': team2_odds}

    return price_odds


def calculate_arbitrage(outcome_name, team_a_price, team_b_odds, liquidity, total_investment):
    team_b_cost = team_b_odds - 1

    # Conversion factor between bets
    multiplier = team_b_odds / team_b_cost
    cost = total_investment / (multiplier * team_a_price + 1)
    shares = multiplier * cost

    # Final payouts
    payout_a = shares * 1
    payout_b = cost * (team_b_odds / team_b_cost)
    total_cost = shares * team_a_price + cost
    profit = min(payout_a, payout_b) - total_cost
    backers_stake = cost / team_b_cost

    # Output
    if profit > 0 and liquidity >= backers_stake:
        print(f"Buy {shares:.2f} shares of {outcome_name} at ${team_a_price} each")
        print(f"Stake ${backers_stake:.2f} on {outcome_name} at odds of {team_b_odds}")
        print(f"Total cost: ${total_cost:.2f}")
        print(f"Guaranteed payout: ${min(payout_a, payout_b):.2f}")
        print(f"Profit: ${profit:.2f}")


def run():
    # Loading data
    with open(f'betfair_data.txt', 'rb') as file:
        betfair_data = pickle.load(file)
        file.close()
        print(betfair_data)

    with open(f'polymarket_data.txt', 'rb') as file:
        polymarket_data = pickle.load(file)
        file.close()
        print(polymarket_data)

    for betfair_sport in betfair_data['Betfair']:
        for betfair_league in betfair_data['Betfair'][betfair_sport]:
            for betfair_game in betfair_data['Betfair'][betfair_sport][betfair_league]:
                betfair_info = betfair_data['Betfair'][betfair_sport][betfair_league][betfair_game]

                # Betfair
                start_time = betfair_info['start']
                betfair_team1_name = betfair_info['team1_data']['name']
                betfair_team2_name = betfair_info['team2_data']['name']
                if 'draw_data' in betfair_info:
                    betfair_draw_odds = betfair_info['draw_data']['odds']['lay']
                    betfair_draw_liquidity = betfair_info['draw_data']['liquidity']['lay']
                betfair_team1_odds = betfair_info['team1_data']['odds']['lay']

                betfair_team2_odds = betfair_info['team2_data']['odds']['lay']
                betfair_team1_liquidity = betfair_info['team1_data']['liquidity']['lay']
                betfair_team2_liquidity = betfair_info['team2_data']['liquidity']['lay']

                # Fetching correctly matched polymarket prices
                price_odds = data_searcher(polymarket_data, 'Polymarket', betfair_sport, betfair_league, betfair_game)

                for bookmaker1 in price_odds:
                    try:
                        back_price = float(price_odds[bookmaker1]['team1_odds'])

                        lay_price = float(betfair_team1_odds)
                        liquidity = betfair_team1_liquidity
                        liquidity = float(liquidity.split('$')[1])
                        calculate_arbitrage(betfair_team1_name, back_price, lay_price, liquidity, 100)


                    except Exception:
                        continue

                for bookmaker2 in price_odds:
                    try:

                        back_price = float(price_odds[bookmaker2]['team2_odds'])
                        lay_price = float(betfair_team2_odds)
                        liquidity = betfair_team2_liquidity
                        liquidity = float(liquidity.split('$')[1])
                        calculate_arbitrage(betfair_team2_name, back_price, lay_price, liquidity, 100)

                    except Exception:
                        continue

                if 'draw_data' in betfair_info:
                    for bookmaker3 in price_odds:
                        try:
                            if 'draw_odds' in price_odds[bookmaker3]:
                                back_price = float(price_odds[bookmaker3]['draw_odds'])
                                lay_price = float(betfair_draw_odds)
                                liquidity = betfair_draw_liquidity
                                liquidity = float(liquidity.split('$')[1])
                                calculate_arbitrage('Draw', back_price, lay_price, liquidity, 100)

                        except Exception:
                            continue


run()
