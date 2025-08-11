from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time
import traceback
import pickle


def betfair_odds_scraper():
    # Chrome Driver setup
    service = Service(executable_path='chromedriver.exe')
    chrome_options = webdriver.ChromeOptions()
    #chrome_options.add_argument("--headless=new")  # Headless Chrome setup
    agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    chrome_options.add_argument(f'user-agent={agent}')
    driver = webdriver.Chrome(service=service, options=chrome_options)

    url = 'https://www.betfair.com.au/exchange/plus/'
    driver.get(url)
    driver.maximize_window()
    driver.implicitly_wait(5)
    time.sleep(5)

    # Parameters
    credentials = ['tomclouston10@gmail.com', '#Tom2005']
    sport_names = ['American Football', 'Australian Rules', 'Basketball', 'Soccer', 'Rugby League']
    league_names = ['NBA', 'NFL', 'AFL', 'NRL', 'English Premier League', 'UEFA Champions League',
                    'Australian A-League Men', 'Spanish La Liga', 'UEFA Europa League']

    # Closing popup
    driver.find_element(By.XPATH, '//*[@id="modal-content-click-target"]/div/div[1]').click()

    # Logging into Betfair

    # Entering in credentials
    entries = driver.find_elements(By.XPATH, '//input[@class="ssc-itx"]')
    for entry, key in zip(entries, credentials):
        entry.send_keys(key)

    # Clicking login
    driver.find_element(By.XPATH, '//input[@id="ssc-lis"]').click()
    time.sleep(3)


    try:
        betfair_sport_names = []
        betfair_sport_links = []
        sport_data = {}

        driver.get(url)
        time.sleep(3)

        sports = driver.find_elements(By.XPATH, '//li[@class="node "]')

        for sport in sports:
            sport_name = sport.text
            link = sport.find_element(By.XPATH, './/a[@href]')
            link = link.get_attribute('href')
            if sport_name in sport_names:
                betfair_sport_names.append(sport_name)
                betfair_sport_links.append(link)
            elif sport_name == 'Football':
                betfair_sport_names.append('Soccer')
                betfair_sport_links.append(link)

        for sport, sport_link in zip(betfair_sport_names, betfair_sport_links):
            try:
                league_data = {}
                betfair_league_links = []
                betfair_league_names = []
                driver.get(sport_link)
                time.sleep(3)
                leagues = driver.find_elements(By.XPATH, "//a[@class='navigation-link    COMP   open ']")

                for league in leagues:
                    link = league.get_attribute('href')
                    league_name = str(league.text)
                    if league_name in league_names:
                        betfair_league_names.append(league_name)
                        betfair_league_links.append(link)

            except Exception:
                print('4', traceback.format_exc())
                continue

            for league, league_link in zip(betfair_league_names, betfair_league_links):
                try:
                    game_data = {}
                    driver.get(league_link)
                    time.sleep(20)
                    games = driver.find_elements(By.XPATH, "//tr[@ng-repeat-start]")

                    for game in games:
                        try:
                            teams_list = []
                            odds_list = []
                            liquidity_list = []

                            start_time = game.find_element(By.XPATH, ".//span[@class='label']").text
                            if start_time != 'In-Play':

                                teams = game.find_elements(By.XPATH, ".//li[@class='name']")
                                for team in teams:
                                    teams_list.append(team.text)

                                odds = game.find_elements(By.XPATH, ".//label[@class='Zs3u5 AUP11 Qe-26']")
                                for odd in odds:
                                    odds_list.append(odd.text)

                                liquidities = game.find_elements(By.XPATH, ".//label[@class='He6+y Qe-26']")
                                for liquidity in liquidities:
                                    liquidity_list.append(liquidity.text)

                                game_name = teams_list[0] + ' v ' + teams_list[1]

                                team1_data = {'name': teams_list[0], 'odds': {'back': odds_list[0], 'lay': odds_list[1]}, 'liquidity': {'back': liquidity_list[0], 'lay': liquidity_list[1]}}
                                if len(odds_list) == 6:
                                    draw_data = {'name': 'draw', 'odds': {'back': odds_list[2], 'lay': odds_list[3]}, 'liquidity': {'back': liquidity_list[2], 'lay': liquidity_list[3]}}
                                    team2_data = {'name': teams_list[1], 'odds': {'back': odds_list[4], 'lay': odds_list[5]}, 'liquidity': {'back': liquidity_list[4], 'lay': liquidity_list[5]}}
                                    game_data[game_name] = {'start': start_time, 'team1_data': team1_data, 'team2_data': team2_data, 'draw_data': draw_data}
                                elif len(odds_list) == 4:
                                    team2_data = {'name': teams_list[1], 'odds': {'back': odds_list[2], 'lay': odds_list[3]}, 'liquidity': {'back': liquidity_list[2], 'lay': liquidity_list[3]}}
                                    game_data[game_name] = {'start': start_time, 'team1_data': team1_data, 'team2_data': team2_data}

                        except Exception:
                            print('3', traceback.format_exc())
                            continue

                    league_data[league] = game_data
                    #print(league_data)

                except Exception:
                    print('2', traceback.format_exc())
                    continue

            sport_data[sport] = league_data

        betfair_data = {'Betfair': sport_data}
        print(betfair_data)
        with open(f'betfair_data.txt', 'wb') as file:
            pickle.dump(betfair_data, file)
            file.close()

    except Exception:
        time.sleep(5)
        print('1', traceback.format_exc())

betfair_odds_scraper()
