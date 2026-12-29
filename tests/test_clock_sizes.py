import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from timy_cli.settings import DEFAULT_SETTINGS

with patch.object(sys, 'argv', ['timy']):
    from timy_cli import timy


class ClockSizeTests(unittest.TestCase):
    def render(self, *options, columns=220, **settings):
        output = io.StringIO()
        config = {**DEFAULT_SETTINGS, **settings}
        with patch.object(timy, 'args', timy.parser.parse_args(options)), \
                patch.object(timy, 'load_or_create_settings', return_value=config), \
                patch.dict(os.environ, COLUMNS=str(columns)), redirect_stdout(output):
            timy.cli()
        return output.getvalue().lstrip('\n').splitlines()

    def test_defaults(self):
        single = self.render()
        self.assertEqual((len(single), len(single[1])), (27, 50))
        multiple = self.render('-m', columns=80)
        self.assertEqual((len(multiple), len(multiple[1])), (13, 116))

    def test_single_sizes(self):
        for size, height, width in [('s', 11, 26), ('M', 17, 34), ('L', 25, 50)]:
            with self.subTest(size=size):
                lines = self.render('--size', size, MainZone='UTC')
                self.assertEqual(lines[0].strip(), 'UTC')
                self.assertEqual(len(lines), height + 2)
                self.assertTrue(all(len(line) == width for line in lines[1:-1]))
                self.assertRegex(lines[-1].strip(), r'^\d\d:\d\d$')

    def test_multiple_sizes_without_stretch(self):
        for size, width in [('S', 13), ('M', 17), ('L', 25)]:
            with self.subTest(size=size):
                lines = self.render('-m', '--size', size, stretch_x=False)
                self.assertTrue(all(len(line) == 4 * width + 12 for line in lines))

    def test_wrap_whole_clocks_at_exact_fit(self):
        lines = self.render('-m', '--size', 'M', columns=72)
        self.assertEqual(lines[0].split(), ['Local', 'UTC'])
        self.assertEqual(lines[20].split(), ['America/New_York', 'Europe/London'])
        self.assertTrue(all(len(line) <= 72 for line in lines))

    def test_single_clock_per_row_on_narrow_terminal(self):
        lines = self.render('-m', '--size', 'L', columns=50, TimeZone3=None, TimeZone4=None)
        self.assertEqual(lines[0].strip(), 'Local')
        self.assertEqual(lines[28].strip(), 'UTC')
        self.assertTrue(all(len(line) <= 50 for line in lines))

    def test_short_label_keeps_city(self):
        lines = self.render('--size', 'S', MainZone='America/New_York', stretch_x=False)
        self.assertEqual(lines[0].strip(), 'New_York')

    def test_live_small_clock(self):
        with patch.object(timy.time, 'sleep', side_effect=KeyboardInterrupt) as sleep:
            self.assertEqual(len(self.render('-l', '--size', 'S')), 15)
        sleep.assert_called_once_with(60)

    def test_invalid_size(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            timy.parser.parse_args(['--size', 'XL'])
        self.assertEqual(error.exception.code, 2)
