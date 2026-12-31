import runpy
import sys
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch


class KernelPageTest(unittest.TestCase):
    def test_version_selection_without_deprecated_lookups(self):
        script = Path(__file__).resolve().parents[1] / 'check-kernelpage.py'
        page = b"""
            <table></table><table></table>
            <table>
                <tr><td>stable</td><td><strong>6.9.2</strong></td></tr>
                <tr><td>longterm</td><td><strong>6.6.<span>12</span></strong></td></tr>
            </table>
        """
        with patch.object(sys, 'argv', [str(script), '--version', '6.6']), \
                patch('requests.get') as get, patch('shelve.open') as store, \
                warnings.catch_warnings():
            get.return_value.content = page
            # Stop after saving the version, before any source downloads.
            store.return_value.close.side_effect = SystemExit(0)
            warnings.simplefilter('error', DeprecationWarning)
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(str(script))
            self.assertEqual(result.exception.code, 0)
            store.return_value.__setitem__.assert_called_once_with('version', ['6.6.12'])
