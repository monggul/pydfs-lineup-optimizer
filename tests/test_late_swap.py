from __future__ import absolute_import, division
import unittest
from datetime import datetime, timedelta
from pytz import timezone
from unittest.mock import patch, PropertyMock
from pydfs_lineup_optimizer import get_optimizer
from pydfs_lineup_optimizer.constants import Site, Sport
from pydfs_lineup_optimizer.lineup import Lineup
from pydfs_lineup_optimizer.player import LineupPlayer, GameInfo
from pydfs_lineup_optimizer.tz import set_use_clock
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


class RepairLineupsTestCase(unittest.TestCase):
    """repair_lineups (fork addition 2026-10): repair-only late swap."""
    SLOTS = ['PG', 'SG', 'SF', 'PF', 'C', 'G', 'F', 'UTIL']

    def setUp(self):
        future = GameInfo(home_team='H', away_team='A', game_started=False,
                          starts_at=datetime.now(timezone('US/Eastern')) + timedelta(days=1))
        self.started = GameInfo(home_team='H2', away_team='A2', game_started=True, starts_at=None)
        self.optimizer = get_optimizer(Site.DRAFTKINGS, Sport.BASKETBALL)
        self.optimizer.settings.min_games = None
        positions = ['PG', 'SG', 'SF', 'PF', 'C', 'PG/SG', 'SF/PF', 'C']
        self.entry_players = create_players(positions, game_info=future, salary=5000, fppg=20)
        self.started_players = create_players(positions, game_info=self.started, salary=4500, fppg=10)
        self.centers = create_players(['C', 'C'], game_info=future, salary=4000, fppg=30)
        self.centers[1].fppg = 29
        for i, c in enumerate(self.centers):  # UniquePlayerRule groups by full name
            c.first_name, c.last_name = 'Center', str(i)
        self.optimizer.player_pool.load_players(self.entry_players + self.started_players + self.centers)

    def entry(self, players, open_slots=('C',)):
        return Lineup([LineupPlayer(p, slot, keep=slot not in open_slots)
                       for p, slot in zip(players, self.SLOTS)])

    def test_only_open_slots_change(self):
        original = self.entry(self.entry_players)
        _, result, status = next(self.optimizer.repair_lineups([original]))
        self.assertEqual(status, 'repaired')
        for before, after in zip(original, result):
            if before.lineup_position == 'C':
                self.assertEqual(after, self.centers[0])
            else:
                self.assertEqual((before, before.lineup_position), (after, after.lineup_position))

    def test_fully_started_entry_does_not_shift_the_next_entry(self):
        done = Lineup([LineupPlayer(p, slot) for p, slot in zip(self.started_players, self.SLOTS)])
        results = list(self.optimizer.repair_lineups([done, self.entry(self.entry_players)]))
        self.assertEqual(results[0][2], 'unchanged')
        _, result, status = results[1]
        self.assertEqual(status, 'repaired')
        kept = [p for p in self.entry_players if p != self.entry_players[4]]
        for player in kept:
            self.assertIn(player, result)

    def test_replacement_exposure_counts_swaps_only(self):
        self.centers[0].max_exposure = 0.5
        self.centers[1].max_exposure = 0.5
        entries = [self.entry(self.entry_players) for _ in range(4)]
        results = list(self.optimizer.repair_lineups(entries))
        new_c = [r[1].players[4] for r in results]
        self.assertEqual(sum(1 for p in new_c if p == self.centers[0]), 2)
        self.assertEqual(sum(1 for p in new_c if p == self.centers[1]), 2)
        # kept players are in all 4 entries although no cap was raised for them
        for r in results:
            self.assertIn(self.entry_players[0], r[1])

    def test_infeasible_entry_is_returned_unchanged(self):
        for c in self.centers:
            c.salary = 20000
        self.optimizer.player_pool.remove_player(self.entry_players[4])  # dead C
        original = self.entry(self.entry_players)
        before, result, status = next(self.optimizer.repair_lineups([original]))
        self.assertEqual(status, 'infeasible')
        self.assertIs(result, original)

    def test_removed_player_kept_where_kept_never_a_replacement(self):
        removed = self.entry_players[4]
        self.optimizer.player_pool.remove_player(removed)
        keeps_him = self.entry(self.entry_players, open_slots=())
        others = [self.entry(self.entry_players) for _ in range(2)]
        results = list(self.optimizer.repair_lineups([keeps_him] + others))
        self.assertEqual(results[0][2], 'unchanged')
        self.assertIn(removed, results[0][1])
        for _, result, status in results[1:]:
            self.assertEqual(status, 'repaired')
            self.assertNotIn(removed, result)


class ClockTestCase(unittest.TestCase):
    def tearDown(self):
        set_use_clock(True)

    def test_clock_off_uses_game_started_only(self):
        past = GameInfo(home_team='H', away_team='A', game_started=False,
                        starts_at=datetime.now(timezone('US/Eastern')) - timedelta(hours=1))
        player = create_players(['PG'], game_info=past)[0]
        self.assertTrue(player.is_game_started)
        set_use_clock(False)
        self.assertFalse(player.is_game_started)
        past.game_started = True
        self.assertTrue(player.is_game_started)

    def test_now_is_converted_not_relabelled(self):
        soon = GameInfo(home_team='H', away_team='A', game_started=False,
                        starts_at=datetime.now(timezone('US/Eastern')) + timedelta(minutes=30))
        self.assertFalse(create_players(['PG'], game_info=soon)[0].is_game_started)
