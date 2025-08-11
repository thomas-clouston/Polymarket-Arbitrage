from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time
import traceback
import pickle


def polymarket_price_scraper():
    # Chrome Driver setup
    service = Service(executable_path='chromedriver.exe')
    chrome_options = webdriver.ChromeOptions()
    #chrome_options.add_argument("--headless=new")  # Headless Chrome setup
    agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    chrome_options.add_argument(f'user-agent={agent}')
    driver = webdriver.Chrome(service=service, options=chrome_options)

    sport_info = {'Hockey': {'NHL': 'https://polymarket.com/sports/nhl/games'}}

    url = 'https://polymarket.com'
    driver.get(url)
    driver.maximize_window()
    driver.implicitly_wait(5)
    time.sleep(5)

    # Web Scraping
    while True:
        sport_data = {}
        for sport in sport_info:
            league_data = {}
            for league in sport_info[sport]:
                try:
                    link = sport_info[sport][league]
                    driver.get(link)
                    time.sleep(3)

                    game_data = {}

                    games = driver.find_elements(By.XPATH,'//div[@class="c-dhzjXW c-hCsHLZ"]')
                    for game in games:
                        try:
                            try:
                                game.find_element(By.XPATH, './/div[@class="c-PJLV c-eOOZkc"]')
                                continue
                            except Exception:
                                teams = game.find_elements(By.XPATH,'.//div[@class="c-PJLV c-PJLV-ibSnlih-css"]')
                                start_time = game.find_element(By.XPATH,'.//div[@class="c-dhzjXW c-cMVHcm c-cMVHcm-kkubVV-live-false"]').text
                                odds = game.find_elements(By.XPATH, './/span[@class="c-PJLV c-PJLV-iWOUFP-css"]')

                                if len(teams) == 2:
                                    team1_name = teams[0].text
                                    team2_name = teams[1].text
                                    match_name = team1_name + ' v ' + team2_name
                                    team1_odds = odds[0].text
                                    team1_odds = float(team1_odds.replace('¢', '')) / 100
                                    team2_odds = odds[1].text
                                    team2_odds = float(team2_odds.replace('¢', '')) / 100
                                    team1_data = {'name': team1_name, 'odds': team1_odds}
                                    team2_data = {'name': team2_name, 'odds': team2_odds}
                                    game_data[match_name] = {'start': start_time, 'team1_data': team1_data,
                                                             'team2_data': team2_data}
                                elif len(teams) == 3:
                                    team1_name = teams[0].text
                                    team2_name = teams[2].text
                                    match_name = team1_name + ' v ' + team2_name
                                    team1_odds = odds[0].text
                                    team1_odds = float(team1_odds.replace('¢', '')) / 100
                                    draw_odds = odds[1].text
                                    draw_odds = float(draw_odds.replace('¢', '')) / 100
                                    team2_odds = odds[2].text
                                    team2_odds = float(team2_odds.replace('¢', '')) / 100
                                    team1_data = {'name': team1_name, 'odds': team1_odds}
                                    team2_data = {'name': team2_name, 'odds': team2_odds}
                                    draw_data = {'name': 'Draw', 'odds': draw_odds}
                                    game_data[match_name] = {'start': start_time, 'team1_data': team1_data,
                                                             'team2_data': team2_data, 'draw_data': draw_data}

                        except Exception:
                            print('2', traceback.format_exc())
                            continue

                    league_data[league] = game_data
                    print(league_data)

                except Exception:
                    print('1', traceback.format_exc())
                    continue

            sport_data[sport] = league_data

        polymarket_data = {'Polymarket': sport_data}
        print(polymarket_data)
        #with open(f'polymarket_data.txt', 'wb') as file:
            #pickle.dump(polymarket_data, file)
            #file.close()

polymarket_price_scraper()
