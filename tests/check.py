"""使用 NyaSU SDK 验证两个内核文件的条件替换。"""
import itertools
from pathlib import Path
import sys
import tempfile
import unittest

if len(sys.argv) != 2:
    raise SystemExit("用法：python3 tests/check.py /path/to/NyaSU/sdk")
sys.path.insert(0, str(Path(sys.argv.pop()).resolve()))
from ksuhook import patchpack

MODULE = Path(__file__).resolve().parents[1]
FILES = ("fs/erofs/decompressor.c", "include/linux/lz4.h")


def fixture(param, margin):
    if margin is None:
        return "/* 此处没有定义 */\n"
    return (f"#define LZ4_DECOMPRESS_INPLACE_MARGIN({param})\t"
            f"((({param}) >> 8) + {margin}) /* vendor */\n")


class MarginTests(unittest.TestCase):
    def check_pair(self, source, header, *, invalid=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tree = root / "common"
            expected = {}
            for name, param, margin in zip(FILES, ("srcsize", "compressedSize"), (source, header)):
                path = tree / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(fixture(param, margin), encoding="utf-8")
                expected[path] = fixture(param, None if margin is None else 65)

            def apply():
                for repo, action in patchpack.plan(MODULE, root, "android14", "6.1", print):
                    self.assertEqual(repo, "common")
                    patchpack.apply_step(tree, action, self.fail)

            if invalid:
                with self.assertRaisesRegex(ValueError, "LZ4_DECOMPRESS_INPLACE_MARGIN|>> 8"):
                    apply()
                return
            for _ in range(2):
                apply()
                for path, text in expected.items():
                    self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_layouts_and_repeat(self):
        for pair in itertools.product((None, 32, 65), repeat=2):
            with self.subTest(pair=pair):
                self.check_pair(*pair, invalid=pair == (None, None))

    def test_unknown_margin(self):
        self.check_pair(32, 48, invalid=True)
        self.check_pair(48, 65, invalid=True)


if __name__ == "__main__":
    unittest.main()
