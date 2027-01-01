import unittest

from nif_utilities.nif import NotSkyrim
from nif_utilities.tools.hair_transparency import fix_hair
from tests.sample_nif import DECAL, HAIR_TINT, make_nif


class FixHairTest(unittest.TestCase):
    def check(self, before, after, **options):
        for stream in (83, 100):  # Skyrim LE, Skyrim SE
            with self.subTest(stream=stream):
                content, changes, _ = fix_hair(make_nif(before, stream), **options)
                self.assertEqual(content, make_nif(after, stream))
                self.assertEqual(bool(changes), before != after)

    def test_blending_becomes_testing_and_only_hair_changes(self):
        self.check(
            [("Hair", HAIR_TINT, 0, (4845, 128)), ("Head", 4, 0, (4845, 128))],
            [("Hair", HAIR_TINT, 0, (4844, 128)), ("Head", 4, 0, (4845, 128))],
        )

    def test_soft_lighting_counts_as_hair(self):
        self.check([("H", 0, 1 << 18, (4845, 9))], [("H", 0, 1 << 18, (4844, 9))])

    def test_threshold(self):
        def hair(threshold):
            return [("H", HAIR_TINT, 0, (4844, threshold))]

        self.check(hair(0), hair(40))
        self.check(hair(0), hair(99), threshold=99)
        self.check(hair(50), hair(50), threshold=99)
        self.check(hair(50), hair(99), threshold=99, force=True)

    def test_left_alone(self):
        fixed = [("Hair", HAIR_TINT, 0, (4844, 128))]
        brows = [("Brows", HAIR_TINT, DECAL, (4845, 128))]
        self.check(fixed, fixed)
        self.check(brows, brows)

    def test_shared_or_missing_alpha_is_noted(self):
        for parts in (
            [("Hair", HAIR_TINT, 0, (4845, 1)), ("Head", 4, 0, "Hair")],
            [("Hair", HAIR_TINT, 0, None)],
        ):
            content, changes, notes = fix_hair(make_nif(parts))
            self.assertEqual((content, changes, len(notes)), (make_nif(parts), [], 1))

    def test_other_games_are_refused(self):
        nif = make_nif([("Hair", HAIR_TINT, 0, (4845, 128))], stream=130)
        with self.assertRaisesRegex(NotSkyrim, "stream 130"):
            fix_hair(nif)


if __name__ == "__main__":
    unittest.main()
