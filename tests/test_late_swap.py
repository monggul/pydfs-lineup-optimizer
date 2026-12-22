from __future__ import absolute_import, division
import unittest
from datetime import datetime, timedelta
from pytz import timezone
from unittest.mock import patch, PropertyMock
from pydfs_lineup_optimizer import get_optimizer
from pydfs_lineup_optimizer.constants import Site, Sport
from pydfs_lineup_optimizer.lineup import Lineup
from pydfs_lineup_optimizer.player import LineupPlayer, GameInfo
from .utils import create_players


class LateSwapTestCase(unittest.TestCase):
    def setUp(self):
        self.future_game_info = GameInfo(home_team='H', away_team='A', game_started=False,
                                         starts_at=datetime.now(timezone('EST')) + timedelta(days=1))
        self.finished_game_info = GameInfo(home_team='H2', away_team='A2', game_started=False,
                                           starts_at=datetime.now(timezone('EST')) - timedelta(days=1))
        self.lineup_optimizer = get_optimizer(Site.DRAFTKINGS, Sport.BASKETBALL)
        self.lineup_optimizer.settings.min_games = None
        positions = ['PG', 'SG', 'SF', 'PF', 'C', 'PG/SG', 'SF/PF', 'C']
        self.active_players = create_players(positions, game_info=self.future_game_info, salary=5000, fppg=20)
        self.inactive_players = create_players(positions, game_info=self.finished_game_info, salary=4500, fppg=10)
        self.lineup_optimizer.player_pool.load_players(self.active_players + self.inactive_players)
        self.lineup = Lineup([
            LineupPlayer(self.active_players[0], 'PG'),
            LineupPlayer(self.inactive_players[1], 'SG'),
            LineupPlayer(self.active_players[2], 'SF'),
            LineupPlayer(self.inactive_players[3], 'PF'),
            LineupPlayer(self.active_players[4], 'C'),
            LineupPlayer(self.inactive_players[5], 'G'),
            LineupPlayer(self.active_players[6], 'F'),
            LineupPlayer(self.inactive_players[7], 'UTIL'),
        ])

    def test_late_swap_optimize(self):
        players_in_action = {player: player.lineup_position for player in self.lineup if player.is_game_started}
        lineup = next(self.lineup_optimizer.optimize_lineups([self.lineup]))
        for player in lineup:
            if not player.is_game_started:
                continue
            self.assertIn(player, players_in_action)
            position = players_in_action[player]
            self.assertEqual(position, player.lineup_position)

    def test_late_swap_optimize_with_all_inactive_players(self):
        with patch('pydfs_lineup_optimizer.player.Player.is_game_started', new_callable=PropertyMock) as \
                mock_is_game_started:
            mock_is_game_started.return_value = False
            lineup = next(self.lineup_optimizer.optimize_lineups([self.lineup]))
            for player in lineup:
                self.assertNotIn(player, self.inactive_players)

    def test_late_swap_optimize_with_all_active_players(self):
        with patch('pydfs_lineup_optimizer.player.Player.is_game_started', new_callable=PropertyMock) as \
                mock_is_game_started:
            mock_is_game_started.return_value = True
            lineup = next(self.lineup_optimizer.optimize_lineups([self.lineup]))
            for player, new_lineup_player in zip(self.lineup, lineup):
                self.assertEqual(player, new_lineup_player)

    def test_set_use_clock_false_ignores_wall_clock(self):
        from pydfs_lineup_optimizer.tz import set_use_clock, get_use_clock
        old_player = self.inactive_players[0]
        try:
            set_use_clock(True)
            self.assertTrue(get_use_clock())
            self.assertTrue(old_player.is_game_started)
            set_use_clock(False)
            self.assertFalse(get_use_clock())
            self.assertFalse(old_player.is_game_started)
            old_player.game_info.game_started = True
            self.assertTrue(old_player.is_game_started)
        finally:
            old_player.game_info.game_started = False
            set_use_clock(True)

    def test_repair_lineups_keep_removed_player_and_caps_and_exclude(self):
        from pydfs_lineup_optimizer.tz import set_use_clock
        from pydfs_lineup_optimizer.player import Player
        set_use_clock(False)
        try:
            opt = get_optimizer(Site.DRAFTKINGS, Sport.BASKETBALL)
            opt.settings.min_games = None
            g_fut = GameInfo(home_team='H1', away_team='A1', starts_at=datetime.now(timezone('EST')) + timedelta(days=1))
            g_fut2 = GameInfo(home_team='H2', away_team='A2', starts_at=datetime.now(timezone('EST')) + timedelta(days=1))
            kept_dead = Player('k1', 'Kept', 'Dead', ['PG'], 'A1', 5000, 0.0, game_info=g_fut)
            pool = [
                Player('p1', 'Sg', 'One', ['SG'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p2', 'Sf', 'One', ['SF'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p3', 'Pf', 'One', ['PF'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p4', 'C', 'One', ['C'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p5', 'Pg', 'Alt', ['PG'], 'A2', 5000, 35.0, game_info=g_fut2),
                Player('p6', 'Sg', 'Alt', ['SG'], 'A2', 5000, 20.0, game_info=g_fut2),
                Player('p7', 'Sf', 'Alt', ['SF'], 'A2', 5000, 27.0, game_info=g_fut2),
                Player('p8', 'C', 'Alt', ['C'], 'A2', 5000, 29.0, game_info=g_fut2),
                Player('p9', 'C', 'Alt2', ['C'], 'A2', 5000, 22.0, game_info=g_fut2),
                kept_dead,
            ]
            opt.player_pool.load_players(pool)
            opt.player_pool.remove_player(kept_dead)
            dead_swappable = Player('d1', 'Dead', 'Util', ['C'], 'A1', 5000, 0.0, game_info=g_fut)
            lu1 = Lineup([
                LineupPlayer(kept_dead, 'PG', keep=True),
                LineupPlayer(pool[0], 'SG', keep=True),
                LineupPlayer(pool[1], 'SF', keep=True),
                LineupPlayer(pool[2], 'PF', keep=True),
                LineupPlayer(pool[3], 'C', keep=True),
                LineupPlayer(pool[4], 'G', keep=True),
                LineupPlayer(pool[6], 'F', keep=True),
                LineupPlayer(dead_swappable, 'UTIL', keep=False),
            ])
            lu2 = Lineup([
                LineupPlayer(pool[4], 'PG', keep=True),
                LineupPlayer(pool[0], 'SG', keep=True),
                LineupPlayer(pool[1], 'SF', keep=True),
                LineupPlayer(pool[2], 'PF', keep=True),
                LineupPlayer(pool[3], 'C', keep=True),
                LineupPlayer(pool[5], 'G', keep=True),
                LineupPlayer(pool[6], 'F', keep=True),
                LineupPlayer(dead_swappable, 'UTIL', keep=False),
            ])
            # First run: lu1 keeps removed kept_dead; lu2 cannot pick kept_dead; cap forces diversity
            res = list(opt.repair_lineups([lu1, lu2], replacement_max_exposure=0.5))
            self.assertEqual(len(res), 2)
            self.assertEqual(res[0][2], 'repaired')
            self.assertEqual(res[1][2], 'repaired')
            self.assertIn(kept_dead, res[0][1])
            self.assertNotIn(kept_dead, res[1][1])
            lu1_ids = {p.id for p in res[0][1]}
            lu2_ids = {p.id for p in res[1][1]}
            self.assertIn('p8', lu1_ids)
            self.assertIn('p9', lu2_ids)
            # Exclude best solution on lu1 -> forces p9 instead of p8
            res_ex = list(opt.repair_lineups([lu1], exclude_lineups=[res[0][1]]))
            self.assertEqual(res_ex[0][2], 'repaired')
            self.assertIn('p9', {p.id for p in res_ex[0][1]})
            self.assertNotIn('p8', {p.id for p in res_ex[0][1]})
            # Exhaust all feasible solutions (p8, p9, p6) -> returns 'infeasible' without raising
            res_p6 = list(opt.repair_lineups([lu1], exclude_lineups=[res[0][1], res_ex[0][1]]))
            self.assertEqual(res_p6[0][2], 'repaired')
            res_inf = list(opt.repair_lineups([lu1], exclude_lineups=[res[0][1], res_ex[0][1], res_p6[0][1]]))
            self.assertEqual(res_inf[0][2], 'infeasible')
        finally:
            set_use_clock(True)

    def test_repair_lineups_unique_prevents_intra_batch_duplicates(self):
        from pydfs_lineup_optimizer.tz import set_use_clock
        from pydfs_lineup_optimizer.player import Player
        set_use_clock(False)
        try:
            opt = get_optimizer(Site.DRAFTKINGS, Sport.BASKETBALL)
            opt.settings.min_games = None
            g_fut = GameInfo(home_team='H1', away_team='A1', starts_at=datetime.now(timezone('EST')) + timedelta(days=1))
            g_fut2 = GameInfo(home_team='H2', away_team='A2', starts_at=datetime.now(timezone('EST')) + timedelta(days=1))
            pool = [
                Player('p1', 'Pg', 'One', ['PG'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p2', 'Sg', 'One', ['SG'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p3', 'Sf', 'One', ['SF'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p4', 'Pf', 'One', ['PF'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p5', 'C', 'One', ['C'], 'A1', 5000, 30.0, game_info=g_fut),
                Player('p6', 'Pg', 'Alt', ['PG'], 'A2', 5000, 35.0, game_info=g_fut2),
                Player('p7', 'Sf', 'Alt', ['SF'], 'A2', 5000, 27.0, game_info=g_fut2),
                Player('p8', 'C', 'Alt', ['C'], 'A2', 5000, 29.0, game_info=g_fut2),
                Player('p9', 'C', 'Alt2', ['C'], 'A2', 5000, 24.0, game_info=g_fut2),
            ]
            opt.player_pool.load_players(pool)
            dead_swappable = Player('d1', 'Dead', 'Util', ['C'], 'A1', 5000, 0.0, game_info=g_fut)
            def _make_lu():
                return Lineup([
                    LineupPlayer(pool[0], 'PG', keep=True),
                    LineupPlayer(pool[1], 'SG', keep=True),
                    LineupPlayer(pool[2], 'SF', keep=True),
                    LineupPlayer(pool[3], 'PF', keep=True),
                    LineupPlayer(pool[4], 'C', keep=True),
                    LineupPlayer(pool[5], 'G', keep=True),
                    LineupPlayer(pool[6], 'F', keep=True),
                    LineupPlayer(dead_swappable, 'UTIL', keep=False),
                ])
            res_default = list(opt.repair_lineups([_make_lu(), _make_lu()], unique=False))
            self.assertEqual({p.id for p in res_default[0][1]}, {p.id for p in res_default[1][1]})
            res_unique = list(opt.repair_lineups([_make_lu(), _make_lu()], unique=True))
            self.assertEqual(res_unique[0][2], 'repaired')
            self.assertEqual(res_unique[1][2], 'repaired')
            self.assertNotEqual({p.id for p in res_unique[0][1]}, {p.id for p in res_unique[1][1]})
        finally:
            set_use_clock(True)
