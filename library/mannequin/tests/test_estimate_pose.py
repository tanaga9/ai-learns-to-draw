"""Check landmark decoding without downloading weights or starting Blender."""

import unittest

import numpy as np

from library.mannequin.estimate_pose import RTMW3D, named


class LandmarkTests(unittest.TestCase):
    def setUp(self):
        self.heads = [np.zeros((1, 133, n), dtype=np.float32) for n in (576, 768, 576)]
        # Anatomical left projects to image right. The left wrist is closer.
        for i in range(133):
            x = 360 if i % 2 else 216
            y = 200 + 80 * ((i - 5) // 2) if 5 <= i <= 16 else 384
            for head, peak in zip(self.heads, (x, y, 260 if i == 9 else 288)):
                head[0, i, peak] = 0.9

    def decode(self):
        return RTMW3D.decode(self.heads, 0.5, np.array([16, 16]), 512, 704)

    def test_simcc_coordinates(self):
        points = self.decode()
        np.testing.assert_allclose(points["LeftArm"]["xy"], [328 / 512, 168 / 704])
        self.assertGreater(points["LeftArm"]["xyz"][1], 0)
        self.assertGreater(points["LeftHand"]["xyz"][2], 0)
        self.assertLess(points["RightHand"]["xyz"][0], 0)
        np.testing.assert_allclose(
            np.add(points["LeftUpLeg"]["xyz"], points["RightUpLeg"]["xyz"]), 0, atol=1e-6
        )

    def test_weak_body_despite_strong_face_and_hands(self):
        self.heads[1][:, 5:12] *= 0.1
        with self.assertRaisesRegex(ValueError, "Too few reliable"):
            self.decode()

    def test_invalid_depth(self):
        self.heads[2][0, 10, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            self.decode()

    def test_blazepose_indices_and_axes(self):
        xyz = np.zeros((33, 3))
        xyz[23] = [1, 0, 0]
        xyz[24] = [-1, 0, 0]
        xyz[15] = [1, -2, -3]
        points = named(np.zeros((33, 2)), xyz, np.ones(33), 0)
        self.assertEqual(points["LeftHand"]["xyz"], [1, 2, 3])
        self.assertEqual(points["RightUpLeg"]["xyz"], [-1, 0, 0])
