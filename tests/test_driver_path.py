"""Check where the driver looks for tesla-control, without importing hardware modules."""
import ast
from pathlib import Path
import unittest

source = Path(__file__).resolve().parents[1] / 'dbus-teslaapi-evcharger.py'
tree = ast.parse(source.read_text())
helper = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'go_bin_dirs'), None)
namespace = {}
if helper is not None:
    exec(compile(ast.Module(body=[helper], type_ignores=[]), str(source), 'exec'), namespace)


class GoBinDirsTests(unittest.TestCase):
    def go_bin_dirs(self, gopath, home):
        self.assertIn('go_bin_dirs', namespace, 'driver has no go_bin_dirs helper')
        return namespace['go_bin_dirs'](gopath, home)

    def test_empty_gopath_still_finds_home_go_bin(self):
        # daemontools starts the driver without HOME, so `go env GOPATH` prints nothing.
        # Before the fix PATH only gained "/bin" and every home wake failed with
        # "No such file or directory: 'tesla-control'".
        self.assertEqual(self.go_bin_dirs('', '/home/root'), ['/home/root/go/bin'])

    def test_gopath_bin_comes_first(self):
        self.assertEqual(self.go_bin_dirs('/opt/go\n', '/home/root'),
                         ['/opt/go/bin', '/home/root/go/bin'])

    def test_no_duplicate_when_gopath_is_home_go(self):
        self.assertEqual(self.go_bin_dirs('/home/root/go', '/home/root'), ['/home/root/go/bin'])

    def test_every_gopath_entry_is_used(self):
        self.assertEqual(self.go_bin_dirs('/a:/b', '/home/root'),
                         ['/a/bin', '/b/bin', '/home/root/go/bin'])


if __name__ == '__main__':
    unittest.main()
