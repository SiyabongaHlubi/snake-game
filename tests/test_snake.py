"""Deterministic unit checks using a fake event queue; no existing score file read."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

SOURCE = Path(__file__).resolve().parents[1] / 'snake_game.py'

def load_game_with_stub():
    fake = types.ModuleType('pygame')
    fake.mixer = types.ModuleType('pygame.mixer')
    names = 'QUIT VIDEORESIZE KEYDOWN K_UP K_DOWN K_LEFT K_RIGHT K_w K_a K_s K_d K_q K_p K_r K_RETURN K_ESCAPE'.split()
    for i, name in enumerate(names): setattr(fake, name, i)
    fake.event = types.SimpleNamespace(get=lambda: [])
    spec = importlib.util.spec_from_file_location('snake_under_test', SOURCE)
    game = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {'pygame': fake, 'pygame.mixer': fake.mixer}):
        spec.loader.exec_module(game)
    return game, fake

class GameTests(unittest.TestCase):
    def setUp(self):
        self.m, self.fake = load_game_with_stub()
        self.g = self.m.SnakeGame()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.g.high_scoresmanager = self.m.HighScoreManager(Path(self.tmp.name)/'synthetic.json')

    def press(self, name):
        self.fake.event.get = lambda: [types.SimpleNamespace(type=self.fake.KEYDOWN, key=getattr(self.fake, name))]
        return self.g.handle_input()

    def test_menu_settings_start(self):
        self.assertEqual(self.g.difficulty, 'Normal')
        self.press('K_DOWN'); self.press('K_RETURN')
        self.assertEqual(self.g.state, 'settings')
        self.press('K_RETURN'); self.assertEqual(self.g.difficulty, 'Hard')
        self.press('K_ESCAPE'); self.press('K_UP'); self.press('K_RETURN')
        self.assertEqual(self.g.state, 'playing')
        self.assertEqual(self.g.difficulty, 'Hard')

    def test_turn_pause_resume_score_and_wall(self):
        self.press('K_RETURN')
        self.press('K_UP'); self.g.food = {'x':5,'y':4}
        self.g.update(); self.assertEqual(self.g.snake[0], {'x':5,'y':4})
        self.assertEqual(self.g.score, 10)
        self.assertEqual(len(self.g.snake), 4)
        # Opposite turn should be rejected.
        self.press('K_DOWN'); self.assertEqual(self.g.next_direction, {'x':0,'y':-1})
        self.press('K_p'); self.assertEqual(self.g.state, 'paused')
        self.press('K_p'); self.assertEqual(self.g.state, 'playing')
        self.g.snake[0] = {'x':5,'y':0}; self.g.update()
        self.assertTrue(self.g.game_over)
        self.assertEqual(self.g.high_scoresmanager.scores['Normal'], 10)
        self.assertFalse(self.press('K_q'))

    def test_score_invalid_then_save_reload(self):
        path = Path(self.tmp.name) / 'fixture.json'
        path.write_text('{broken')
        hs = self.m.HighScoreManager(path)
        self.assertEqual(hs.scores, {'Easy':0,'Normal':0,'Hard':0})
        path.write_bytes(b'\xff\xfe')
        hs = self.m.HighScoreManager(path)
        self.assertEqual(hs.scores, {'Easy':0,'Normal':0,'Hard':0})
        hs.update_score('Easy', 30)
        hs.update_score('Easy', 20)
        self.assertEqual(self.m.HighScoreManager(path).scores['Easy'], 30)
        self.assertEqual(json.loads(path.read_text())['Easy'], 30)

    def test_food_never_on_snake(self):
        self.g.reset()
        with mock.patch.object(self.m.random, 'randint', side_effect=[5,5,8,8]):
            self.g.spawn_food()
        self.assertEqual(self.g.food, {'x':8,'y':8})

    def test_game_loop_settings_quit(self):
        # A bounded simulated loop enters Settings, draws, and then closes.
        states = iter(['settings', 'settings', 'stop'])
        def handle():
            nxt = next(states)
            if nxt == 'stop': return False
            self.g.state = nxt
            return True
        self.g.handle_input = handle
        self.g.draw_menu = mock.Mock()
        self.g.draw_settings = mock.Mock()
        self.fake.quit = mock.Mock()
        self.g.run()
        self.g.draw_settings.assert_called_once()
        self.fake.quit.assert_called_once()

class RealDummyDisplay(unittest.TestCase):
    def test_optional_smoke(self):
        if importlib.util.find_spec('pygame') is None:
            self.skipTest('Pygame is not installed')
        with mock.patch.dict(os.environ, {'SDL_VIDEODRIVER':'dummy','SDL_AUDIODRIVER':'dummy','PYGAME_HIDE_SUPPORT_PROMPT':'1'}):
            spec = importlib.util.spec_from_file_location('snake_real', SOURCE)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            try:
                m.init_pygame()
                g = m.SnakeGame()
                g.draw_menu(); g.draw_settings()
                with tempfile.TemporaryDirectory() as tmp:
                    g.high_scoresmanager = m.HighScoreManager(Path(tmp)/'scores.json')
                    g.reset(); g.draw(); g.draw_paused()
            finally:
                m.pygame.quit()

if __name__ == '__main__': unittest.main()
