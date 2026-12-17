"""Only an explicit request can open the public Pro guide."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))


@unittest.skipUnless(sys.platform == 'win32','Windows-only Tk launcher')
class ProInfo(unittest.TestCase):
    def test_decision_is_local_and_no_test_merchant_is_published(self):
        import gui_entry as ui
        with patch.object(ui.messagebox,'askyesno',side_effect=[False,True,True]) as ask, \
                patch.object(ui.os,'startfile',side_effect=[None,OSError()]) as start, \
                patch.object(ui.messagebox,'showinfo') as info:
            ui.pro_options(None,False)
            start.assert_not_called()
            self.assertIn('Активировать Pro',ask.call_args.args[1])
            ui.pro_options(None,True)
            url='https://github.com/Allannoo/database-doctor-lite/blob/main/docs/PRO.md'
            start.assert_called_once_with(url)
            self.assertIn('Activate Pro',ask.call_args.args[1])
            ui.pro_options(None,True)
            info.assert_called_once()
            self.assertEqual(info.call_args.args[1],url)
