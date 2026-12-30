from typing import List, Type, Optional
from pydfs_lineup_optimizer.settings import BaseSettings, LineupPosition
from pydfs_lineup_optimizer.constants import Sport, Site
from pydfs_lineup_optimizer.sites.sites_registry import SitesRegistry
from pydfs_lineup_optimizer.lineup_printer import IndividualSportLineupPrinter
from pydfs_lineup_optimizer.rules import OptimizerRule, FanduelBaseballRosterRule
from pydfs_lineup_optimizer.sites.fanduel.classic.importer import FanDuelCSVImporter, FanDuelLOLCSVImporter, \
    FanDuelMVPCSVImporter, FanDuelSingleStatsCSVImporter
from pydfs_lineup_optimizer.lineup_exporter import FanDuelCSVLineupExporter


class FanDuelSettings(BaseSettings):
    site = Site.FANDUEL
    budget = 60000
    max_from_one_team = 4  # type: Optional[int]
    min_teams = 3  # type: Optional[int]
    csv_importer = FanDuelCSVImporter
    csv_exporter = FanDuelCSVLineupExporter


@SitesRegistry.register_settings
class FanDuelBasketballSettings(FanDuelSettings):
    sport = Sport.BASKETBALL
    positions = [
        LineupPosition('PG', ('PG', )),
        LineupPosition('SG', ('SG', )),
        LineupPosition('SF', ('SF', )),
        LineupPosition('PF', ('PF', )),
        LineupPosition('C', ('C', )),
        LineupPosition('G/F', ('PG', 'SG', 'SF', 'PF', )),
        LineupPosition('F/C', ('SF', 'PF', 'C', )),
        LineupPosition('UTIL', ('PG', 'SG', 'SF', 'PF', 'C', )),
        LineupPosition('UTIL', ('PG', 'SG', 'SF', 'PF', 'C', )),
    ]


@SitesRegistry.register_settings
class FanDuelFootballSettings(FanDuelSettings):
    sport = Sport.FOOTBALL
    positions = [
        LineupPosition('QB', ('QB', )),
        LineupPosition('RB', ('RB', )),
        LineupPosition('RB', ('RB', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('TE', ('TE', )),
        LineupPosition('FLEX', ('RB','WR','TE',)),
        LineupPosition('DEF', ('D', )),
    ]


@SitesRegistry.register_settings
class FanDuelHockeySettings(FanDuelSettings):
    sport = Sport.HOCKEY
    budget = 55000
    positions = [
        LineupPosition('C', ('C', )),
        LineupPosition('C', ('C', )),
        LineupPosition('W', ('W', )),
        LineupPosition('W', ('W', )),
        LineupPosition('D', ('D', )),
        LineupPosition('D', ('D', )),
        LineupPosition('UTIL', ('C', 'W', 'D')),
        LineupPosition('UTIL', ('C', 'W', 'D')),
        LineupPosition('G', ('G', )),
    ]


@SitesRegistry.register_settings
class FanDuelBaseballSettings(FanDuelSettings):
    max_from_one_team = 5
    sport = Sport.BASEBALL
    budget = 35000
    extra_rules = [FanduelBaseballRosterRule]
    positions = [
        LineupPosition('P', ('P',)),
        LineupPosition('C/1B', ('C', '1B')),
        LineupPosition('2B', ('2B',)),
        LineupPosition('3B', ('3B',)),
        LineupPosition('SS', ('SS',)),
        LineupPosition('OF', ('OF',)),
        LineupPosition('OF', ('OF',)),
        LineupPosition('OF', ('OF',)),
        LineupPosition('UTIL', ('1B', '2B', '3B', 'SS', 'C', 'OF')),
    ]


@SitesRegistry.register_settings
class FanDuelWnbaSettings(FanDuelSettings):
    sport = Sport.WNBA
    budget = 40000
    extra_rules = []  # type: List[Type[OptimizerRule]]
    positions = [
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
    ]


@SitesRegistry.register_settings
class FanDuelGolfSettings(FanDuelSettings):
    sport = Sport.GOLF
    max_from_one_team = None
    min_teams = None
    extra_rules = []  # type: List[Type[OptimizerRule]]
    lineup_printer = IndividualSportLineupPrinter
    positions = [
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
    ]


@SitesRegistry.register_settings
class FanDuelLOLSettings(FanDuelSettings):
    sport = Sport.LEAGUE_OF_LEGENDS
    max_from_one_team = 4
    min_teams = 3
    csv_importer = FanDuelLOLCSVImporter
    positions = [
        LineupPosition('STAR', ('STAR', )),
        LineupPosition('TOP', ('TOP',)),
        LineupPosition('JNG', ('JNG',)),
        LineupPosition('MID', ('MID',)),
        LineupPosition('ADC', ('ADC',)),
        LineupPosition('SUP', ('SUP',)),
        LineupPosition('TEAM', ('TEAM',)),
    ]


@SitesRegistry.register_settings
class FanDuelNascarSettings(FanDuelSettings):
    sport = Sport.NASCAR
    budget = 50000
    max_from_one_team = None
    min_teams = None
    lineup_printer = IndividualSportLineupPrinter
    positions = [
        LineupPosition('D', ('D', )),
        LineupPosition('D', ('D', )),
        LineupPosition('D', ('D', )),
        LineupPosition('D', ('D', )),
        LineupPosition('D', ('D', )),
    ]


@SitesRegistry.register_settings
class FanDuelMMASettings(FanDuelSettings):
    sport = Sport.MMA
    max_from_one_team = None
    min_teams = None
    budget = 100
    csv_importer = FanDuelMVPCSVImporter
    lineup_printer = IndividualSportLineupPrinter
    positions = [
        LineupPosition('MVP', ('MVP', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
    ]

@SitesRegistry.register_settings
class FanDuelSOCCERSettings(FanDuelSettings):
    sport = Sport.SOCCER
    budget = 100
    positions = [
        LineupPosition('F/M', ('FWD','MID', )),
        LineupPosition('F/M', ('FWD','MID', )),
        LineupPosition('F/M', ('FWD','MID', )),
        LineupPosition('F/M', ('FWD','MID', )),
        LineupPosition('D', ('DEF', )),
        LineupPosition('D', ('DEF', )),
        LineupPosition('G', ('GK', )),
    ]

@SitesRegistry.register_settings
class FanDuelCBBSettings(FanDuelSettings):
    sport = Sport.CBB
    budget = 50000
    positions = [
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('G', ('G', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('F', ('F', )),
        LineupPosition('UTIL', ('G','F',)),
    ]

@SitesRegistry.register_settings
class FanDuelCollegeFootballSettings(FanDuelSettings):
    sport = Sport.COLLEGE_FOOTBALL
    budget = 60000
    min_games = 2
    positions = [
        LineupPosition('QB', ('QB', )),
        LineupPosition('RB', ('RB', )),
        LineupPosition('RB', ('RB', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('WR', ('WR', )),
        LineupPosition('SUPER FLEX', ('QB', 'RB', 'WR', )),
    ]

@SitesRegistry.register_settings
class FanDuelBaseballSingleStatsSettings(FanDuelSettings):
    csv_importer = FanDuelSingleStatsCSVImporter
    sport = Sport.BASEBALLSS
    max_from_one_team = 2
    min_teams = None
    positions = [
        LineupPosition('UTIL', ('1B', '2B', '3B', 'SS', 'C', 'OF')),
        LineupPosition('UTIL', ('1B', '2B', '3B', 'SS', 'C', 'OF')),
        LineupPosition('UTIL', ('1B', '2B', '3B', 'SS', 'C', 'OF')),
    ]

@SitesRegistry.register_settings
class FanDuelFootballSingleStatsSettings(FanDuelSettings):
    budget = None
    max_from_one_team = 2
    min_teams = None  # type: Optional[int]
    csv_importer = FanDuelSingleStatsCSVImporter
    sport = Sport.FOOTBALLSS
    positions = [
        LineupPosition('UTIL', ('UTIL','QB','RB','WR','TE',)),
        LineupPosition('UTIL', ('UTIL','QB','RB','WR','TE',)),
        LineupPosition('UTIL', ('UTIL','QB','RB','WR','TE',)),
    ]
